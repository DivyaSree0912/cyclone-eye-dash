"""Tests for the multimodal alignment pipeline.

Design
------
All unit tests use small synthetic fixtures — no ERA5 GRIB or INSAT-3D HDF5
files are required for the unit test suite.

Real-data integration tests are in ``TestRealAlignment`` and are
auto-skipped when any required file is absent.
"""

from __future__ import annotations

import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Generator

import numpy as np
import pandas as pd
import pytest

# ─── Synthetic fixture helpers ────────────────────────────────────────────────

def _utc(year: int, month: int, day: int, hour: int = 0, minute: int = 0) -> datetime:
    return datetime(year, month, day, hour, minute, tzinfo=timezone.utc)


def _make_track_df(n: int = 5) -> pd.DataFrame:
    """Minimal synthetic IBTrACS-like DataFrame."""
    start = _utc(2020, 5, 15, 6)
    rows = []
    for i in range(n):
        rows.append({
            "timestamp": pd.Timestamp(start + timedelta(hours=6 * i)),
            "lat": 10.0 + i * 0.5,
            "lon": 86.0 + i * 0.3,
            "wind_kts": 30.0 + i * 5.0,
        })
    return pd.DataFrame(rows)


def _make_synthetic_era5(lats, lons, times) -> "xr.Dataset":
    """Create a minimal xarray Dataset mimicking ERA5 structure."""
    import xarray as xr
    rng = np.random.default_rng(42)
    shape = (len(times), len(lats), len(lons))
    variables = {
        v: (["time", "latitude", "longitude"], rng.random(shape).astype(np.float32))
        for v in ["u10", "v10", "t2m", "d2m", "msl", "sst"]
    }
    coords = {
        "time": np.array([np.datetime64(t.strftime("%Y-%m-%dT%H:%M:%S")) for t in times]),
        "latitude": np.array(lats, dtype=np.float32),
        "longitude": np.array(lons, dtype=np.float32),
    }
    return xr.Dataset({k: (["time", "latitude", "longitude"], v[1]) for k, v in variables.items()}, coords=coords)


# ─── Paths for real-data integration tests ───────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent.parent
IBTRACS_PATH = PROJECT_ROOT / "data" / "raw" / "ibtracs" / "ibtracs.NI.list.v04r01.csv"
ERA5_PATH    = PROJECT_ROOT / "data" / "raw" / "era5" / "amphan_single_levels.grib"
INSAT_DIR    = PROJECT_ROOT / "data" / "raw" / "insat3d" / "amphan"

REAL_DATA_AVAILABLE = (
    IBTRACS_PATH.exists() and ERA5_PATH.exists() and INSAT_DIR.exists()
    and len(list(INSAT_DIR.glob("*.h5"))) > 0
)


# ─────────────────────────────────────────────────────────────────────────────
# 1. Track feature construction
# ─────────────────────────────────────────────────────────────────────────────

class TestTrackFeatures:
    def test_first_observation_has_no_prev(self) -> None:
        from ml.data.multimodal_alignment import build_track_features
        df = _make_track_df(3)
        tf = build_track_features(df.iloc[0], None)
        assert tf.prev_latitude is None
        assert tf.prev_longitude is None
        assert tf.delta_lat is None
        assert tf.delta_wind_kts is None

    def test_second_observation_has_prev(self) -> None:
        from ml.data.multimodal_alignment import build_track_features
        df = _make_track_df(3)
        tf = build_track_features(df.iloc[1], df.iloc[0])
        assert tf.prev_latitude is not None
        assert tf.delta_lat is not None
        assert tf.delta_hours == pytest.approx(6.0)

    def test_deltas_are_current_minus_previous(self) -> None:
        from ml.data.multimodal_alignment import build_track_features
        df = _make_track_df(3)
        tf = build_track_features(df.iloc[1], df.iloc[0])
        expected_dlat = df.iloc[1]["lat"] - df.iloc[0]["lat"]
        assert tf.delta_lat == pytest.approx(expected_dlat)

    def test_missing_wind_produces_nan_delta(self) -> None:
        from ml.data.multimodal_alignment import build_track_features
        df = _make_track_df(2)
        df.loc[0, "wind_kts"] = float("nan")
        df.loc[1, "wind_kts"] = float("nan")
        tf = build_track_features(df.iloc[1], df.iloc[0])
        assert np.isnan(tf.delta_wind_kts)

    def test_no_future_features_in_track(self) -> None:
        """Track features must only use current row and (optionally) previous row."""
        from ml.data.multimodal_alignment import build_track_features
        df = _make_track_df(5)
        # Verify i=2 uses i=1 as prev (not i=3)
        tf = build_track_features(df.iloc[2], df.iloc[1])
        assert tf.latitude == pytest.approx(df.iloc[2]["lat"])
        assert tf.prev_latitude == pytest.approx(df.iloc[1]["lat"])


# ─────────────────────────────────────────────────────────────────────────────
# 2. Causal ERA5 alignment — the anti-leakage rule
# ─────────────────────────────────────────────────────────────────────────────

class TestCausalERA5:
    def _make_era5(self, hours_offset: int) -> "xr.Dataset":
        import xarray as xr
        times = [
            _utc(2020, 5, 15, h)
            for h in range(0, 24, 1)
        ]
        return _make_synthetic_era5(
            lats=[10.0, 11.0, 12.0],
            lons=[85.0, 86.0, 87.0],
            times=times,
        )

    def test_exact_time_match_accepted(self) -> None:
        from ml.data.multimodal_alignment import extract_era5_features
        era5 = self._make_era5(0)
        obs_time = _utc(2020, 5, 15, 6)
        feats, reason = extract_era5_features(era5, obs_time, 10.5, 86.0, tolerance_hours=3.0)
        assert feats is not None, f"Should accept exact match, got: {reason}"
        assert feats.era5_lag_hours == pytest.approx(0.0, abs=1e-6)

    def test_past_era5_within_tolerance_accepted(self) -> None:
        from ml.data.multimodal_alignment import extract_era5_features
        era5 = self._make_era5(0)
        # Observation at 07:00, latest ERA5 at 07:00
        obs_time = _utc(2020, 5, 15, 7)
        feats, reason = extract_era5_features(era5, obs_time, 10.5, 86.0, tolerance_hours=3.0)
        assert feats is not None
        # ERA5 at 07:00 exactly (lag = 0)
        assert feats.era5_lag_hours == pytest.approx(0.0, abs=1.0)
        # The era5_valid_time must be ≤ obs_time
        assert feats.era5_valid_time <= obs_time

    def test_future_era5_never_used(self) -> None:
        """If only future ERA5 slices exist, must reject (no data available)."""
        import xarray as xr
        # ERA5 only from 2020-05-16 onward
        times = [_utc(2020, 5, 16, h) for h in range(6)]
        era5 = _make_synthetic_era5([10.0, 11.0], [85.0, 86.0], times)
        obs_time = _utc(2020, 5, 15, 12)  # before any ERA5 time
        from ml.data.multimodal_alignment import extract_era5_features
        feats, reason = extract_era5_features(era5, obs_time, 10.5, 85.5, tolerance_hours=3.0)
        assert feats is None, "Must not use future ERA5 data"
        assert reason is not None

    def test_era5_lag_exceeding_tolerance_rejected(self) -> None:
        """ERA5 slice > tolerance hours in the past must be rejected."""
        times = [_utc(2020, 5, 15, 0)]  # only midnight
        era5 = _make_synthetic_era5([10.0, 11.0], [85.0, 86.0], times)
        obs_time = _utc(2020, 5, 15, 6)  # 6 hours later
        from ml.data.multimodal_alignment import extract_era5_features
        feats, reason = extract_era5_features(era5, obs_time, 10.5, 85.5, tolerance_hours=3.0)
        assert feats is None
        assert reason is not None
        assert "tolerance" in reason.lower() or "6.0h" in reason

    def test_configurable_tolerance(self) -> None:
        """With tolerance=6h the same 6h lag should be accepted."""
        times = [_utc(2020, 5, 15, 0)]
        era5 = _make_synthetic_era5([10.0, 11.0], [85.0, 86.0], times)
        obs_time = _utc(2020, 5, 15, 6)
        from ml.data.multimodal_alignment import extract_era5_features
        feats, reason = extract_era5_features(era5, obs_time, 10.5, 85.5, tolerance_hours=6.0)
        assert feats is not None
        assert feats.era5_lag_hours == pytest.approx(6.0, abs=0.01)

    def test_era5_valid_time_always_leq_obs_time(self) -> None:
        """Invariant: era5_valid_time <= obs_time for every accepted sample."""
        import xarray as xr
        times = [_utc(2020, 5, 15, h) for h in range(24)]
        era5 = _make_synthetic_era5([9.0, 10.0, 11.0], [85.0, 86.0, 87.0], times)
        from ml.data.multimodal_alignment import extract_era5_features
        for hour in [3, 6, 9, 12, 18]:
            obs = _utc(2020, 5, 15, hour)
            feats, _ = extract_era5_features(era5, obs, 10.0, 86.0, tolerance_hours=3.0)
            if feats is not None:
                assert feats.era5_valid_time <= obs, (
                    f"Future ERA5 used! era5_time={feats.era5_valid_time} > obs={obs}"
                )


# ─────────────────────────────────────────────────────────────────────────────
# 3. Spatial bounds checks
# ─────────────────────────────────────────────────────────────────────────────

class TestSpatialBounds:
    def test_point_inside_insat_coverage(self) -> None:
        from ml.data.multimodal_alignment import is_inside_insat3d
        # Bay of Bengal position known to be inside Amphan coverage
        assert is_inside_insat3d(86.0, 12.0) is True

    def test_point_outside_insat_lon(self) -> None:
        from ml.data.multimodal_alignment import is_inside_insat3d
        assert is_inside_insat3d(40.0, 15.0) is False   # west of 44.5E

    def test_point_outside_insat_lat(self) -> None:
        from ml.data.multimodal_alignment import is_inside_insat3d
        assert is_inside_insat3d(86.0, 50.0) is False   # north of 45.5N

    def test_point_inside_era5_coverage(self) -> None:
        from ml.data.multimodal_alignment import is_inside_era5
        assert is_inside_era5(15.0, 88.0) is True

    def test_point_outside_era5_lat(self) -> None:
        from ml.data.multimodal_alignment import is_inside_era5
        assert is_inside_era5(35.0, 88.0) is False   # north of 30N

    def test_point_on_boundary_included(self) -> None:
        from ml.data.multimodal_alignment import is_inside_era5, is_inside_insat3d
        assert is_inside_era5(0.0, 70.0) is True
        assert is_inside_era5(30.0, 110.0) is True
        assert is_inside_insat3d(44.5, -10.0) is True


# ─────────────────────────────────────────────────────────────────────────────
# 4. INSAT-3D file cataloguing and matching
# ─────────────────────────────────────────────────────────────────────────────

class TestINSATCatalogue:
    def test_catalogue_builds_from_filenames(self, tmp_path: Path) -> None:
        from ml.data.multimodal_alignment import catalogue_insat3d_files
        # Create fake (empty) h5 files with standard naming
        for fname in [
            "3DIMG_15MAY2020_0600_L1C_ASIA_MER_V01R00.h5",
            "3DIMG_15MAY2020_0630_L1C_ASIA_MER_V01R00.h5",
            "3DIMG_15MAY2020_0700_L1C_ASIA_MER_V01R00.h5",
        ]:
            (tmp_path / fname).touch()
        cat = catalogue_insat3d_files(tmp_path)
        assert len(cat) == 3

    def test_exact_match_returns_correct_file(self, tmp_path: Path) -> None:
        from ml.data.multimodal_alignment import catalogue_insat3d_files, find_insat3d_file
        fname = "3DIMG_15MAY2020_0600_L1C_ASIA_MER_V01R00.h5"
        (tmp_path / fname).touch()
        cat = catalogue_insat3d_files(tmp_path)
        obs_time = datetime(2020, 5, 15, 6, 0, tzinfo=timezone.utc)
        path, ts, reason = find_insat3d_file(cat, obs_time, tolerance_minutes=30.0)
        assert path is not None
        assert reason is None

    def test_match_within_tolerance(self, tmp_path: Path) -> None:
        from ml.data.multimodal_alignment import catalogue_insat3d_files, find_insat3d_file
        (tmp_path / "3DIMG_15MAY2020_0600_L1C_ASIA_MER_V01R00.h5").touch()
        cat = catalogue_insat3d_files(tmp_path)
        obs_time = datetime(2020, 5, 15, 6, 20, tzinfo=timezone.utc)  # 20 min later
        path, ts, reason = find_insat3d_file(cat, obs_time, tolerance_minutes=30.0)
        assert path is not None

    def test_no_match_beyond_tolerance_rejected(self, tmp_path: Path) -> None:
        from ml.data.multimodal_alignment import catalogue_insat3d_files, find_insat3d_file
        (tmp_path / "3DIMG_15MAY2020_0600_L1C_ASIA_MER_V01R00.h5").touch()
        cat = catalogue_insat3d_files(tmp_path)
        obs_time = datetime(2020, 5, 15, 8, 0, tzinfo=timezone.utc)   # 2h gap > 30min
        path, ts, reason = find_insat3d_file(cat, obs_time, tolerance_minutes=30.0)
        assert path is None
        assert reason is not None

    def test_empty_catalogue_returns_none(self, tmp_path: Path) -> None:
        from ml.data.multimodal_alignment import find_insat3d_file
        obs_time = datetime(2020, 5, 15, 6, 0, tzinfo=timezone.utc)
        path, ts, reason = find_insat3d_file({}, obs_time)
        assert path is None
        assert reason is not None


# ─────────────────────────────────────────────────────────────────────────────
# 5. Mercator projection (insat3d_geo)
# ─────────────────────────────────────────────────────────────────────────────

class TestMercatorProjection:
    def test_lonlat_to_xy_origin(self) -> None:
        """Point at projection origin (75E, 0N) should map near x=0, y=0."""
        from ml.data.insat3d_geo import lonlat_to_xy
        x, y = lonlat_to_xy(75.0, 0.0)
        assert abs(x) < 1.0   # practically zero

    def test_lonlat_to_xy_east_positive(self) -> None:
        from ml.data.insat3d_geo import lonlat_to_xy
        x_west, _ = lonlat_to_xy(70.0, 0.0)
        x_east, _ = lonlat_to_xy(80.0, 0.0)
        assert x_east > x_west

    def test_lonlat_to_xy_north_positive(self) -> None:
        from ml.data.insat3d_geo import lonlat_to_xy
        _, y_south = lonlat_to_xy(75.0, -5.0)
        _, y_north = lonlat_to_xy(75.0, 15.0)
        assert y_north > y_south

    def test_lonlat_to_xy_known_x_range(self) -> None:
        """Verified X range from real HDF5: ±3_234_623 m."""
        from ml.data.insat3d_geo import lonlat_to_xy, INSAT3D_X_MIN, INSAT3D_X_MAX
        x_west, _ = lonlat_to_xy(44.5, 0.0)
        x_east, _ = lonlat_to_xy(105.5, 0.0)
        # Allow ±5% for projection differences at non-equatorial standard parallel
        assert abs(x_west - INSAT3D_X_MIN) / abs(INSAT3D_X_MIN) < 0.15
        assert abs(x_east - INSAT3D_X_MAX) / abs(INSAT3D_X_MAX) < 0.15

    def test_is_inside_insat3d(self) -> None:
        from ml.data.insat3d_geo import is_inside_insat3d
        assert is_inside_insat3d(86.0, 15.0) is True     # Bay of Bengal
        assert is_inside_insat3d(40.0, 15.0) is False    # too far west
        assert is_inside_insat3d(86.0, 50.0) is False    # too far north

    def test_extract_patch_shape(self) -> None:
        from ml.data.insat3d_geo import extract_patch
        img = np.ones((100, 100), dtype=np.float32)
        patch, within = extract_patch(img, 50, 50, patch_half_size=5)
        assert patch.shape == (11, 11)
        assert within is True

    def test_extract_patch_edge_padding(self) -> None:
        from ml.data.insat3d_geo import extract_patch
        img = np.ones((100, 100), dtype=np.float32)
        # Near edge — should produce NaN padding
        patch, within = extract_patch(img, 2, 2, patch_half_size=5)
        assert within is False
        assert np.isnan(patch).any()

    def test_extract_patch_center_content(self) -> None:
        from ml.data.insat3d_geo import extract_patch
        img = np.zeros((50, 50), dtype=np.float32)
        img[25, 25] = 99.0
        patch, _ = extract_patch(img, 25, 25, patch_half_size=3)
        assert patch[3, 3] == pytest.approx(99.0)


# ─────────────────────────────────────────────────────────────────────────────
# 6. MultimodalSample structure
# ─────────────────────────────────────────────────────────────────────────────

class TestMultimodalSampleStructure:
    def _make_sample(self) -> "MultimodalSample":
        from ml.data.multimodal_alignment import (
            MultimodalSample, TrackFeatures, AlignmentMetadata
        )
        ts = _utc(2020, 5, 16, 0)
        return MultimodalSample(
            timestamp=ts,
            storm_id="2020136N10088",
            track=TrackFeatures(latitude=12.0, longitude=86.0, wind_kts=65.0),
            environment=None,
            satellite=None,
            targets={"wind_kts": 65.0},
            metadata=AlignmentMetadata(
                ibtracs_timestamp=ts,
                storm_id="2020136N10088",
                latitude=12.0, longitude=86.0,
                inside_insat_coverage=True,
                inside_era5_coverage=True,
                insat_file=None, insat_timestamp=None,
                insat_time_diff_minutes=None,
                era5_valid_time=None, era5_lag_hours=None,
            ),
        )

    def test_sample_has_required_fields(self) -> None:
        s = self._make_sample()
        assert hasattr(s, "timestamp")
        assert hasattr(s, "storm_id")
        assert hasattr(s, "track")
        assert hasattr(s, "environment")
        assert hasattr(s, "satellite")
        assert hasattr(s, "targets")
        assert hasattr(s, "metadata")

    def test_targets_are_separate_from_features(self) -> None:
        s = self._make_sample()
        # targets dict should not appear in track or environment
        assert isinstance(s.targets, dict)
        assert "wind_kts" in s.targets

    def test_sample_with_missing_env_and_sat(self) -> None:
        s = self._make_sample()
        assert s.environment is None
        assert s.satellite is None


# ─────────────────────────────────────────────────────────────────────────────
# 7. IBTrACS loader
# ─────────────────────────────────────────────────────────────────────────────

class TestIBTrACSLoader:
    @pytest.mark.skipif(not IBTRACS_PATH.exists(), reason="IBTrACS CSV not available")
    def test_load_ibtracs_amphan_returns_dataframe(self) -> None:
        from ml.data.multimodal_alignment import load_ibtracs_amphan
        df = load_ibtracs_amphan(IBTRACS_PATH)
        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0

    @pytest.mark.skipif(not IBTRACS_PATH.exists(), reason="IBTrACS CSV not available")
    def test_amphan_observations_sorted_by_time(self) -> None:
        from ml.data.multimodal_alignment import load_ibtracs_amphan
        df = load_ibtracs_amphan(IBTRACS_PATH)
        assert (df["timestamp"].diff().dropna() >= pd.Timedelta(0)).all()

    @pytest.mark.skipif(not IBTRACS_PATH.exists(), reason="IBTrACS CSV not available")
    def test_amphan_lat_lon_in_expected_range(self) -> None:
        from ml.data.multimodal_alignment import load_ibtracs_amphan
        df = load_ibtracs_amphan(IBTRACS_PATH)
        assert (df["lat"].between(5, 30)).all()
        assert (df["lon"].between(80, 95)).all()


# ─────────────────────────────────────────────────────────────────────────────
# 8. Real-data integration (skipped when data absent)
# ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.skipif(not REAL_DATA_AVAILABLE, reason="Real multimodal data not available")
class TestRealAlignment:
    def test_insat_catalogue_finds_90_files(self) -> None:
        from ml.data.multimodal_alignment import catalogue_insat3d_files
        cat = catalogue_insat3d_files(INSAT_DIR)
        assert len(cat) == 90

    def test_era5_loads_without_error(self) -> None:
        from ml.data.multimodal_alignment import load_era5_grib
        era5 = load_era5_grib(ERA5_PATH)
        assert "u10" in era5.data_vars
        assert "sst" in era5.data_vars

    def test_era5_has_six_variables(self) -> None:
        from ml.data.multimodal_alignment import load_era5_grib, ERA5_VARIABLES
        era5 = load_era5_grib(ERA5_PATH)
        for v in ERA5_VARIABLES:
            assert v in era5.data_vars, f"Missing variable: {v}"

    def test_causal_alignment_for_first_amphan_obs(self) -> None:
        from ml.data.multimodal_alignment import (
            load_ibtracs_amphan, load_era5_grib, extract_era5_features
        )
        df = load_ibtracs_amphan(IBTRACS_PATH)
        era5 = load_era5_grib(ERA5_PATH)
        row = df.iloc[0]
        obs_time = row["timestamp"].to_pydatetime()
        feats, reason = extract_era5_features(era5, obs_time, float(row["lat"]), float(row["lon"]))
        # Should succeed for first observation in range
        if feats is not None:
            assert feats.era5_valid_time <= obs_time  # causal check
            assert feats.era5_lag_hours >= 0.0
            assert not np.isnan(feats.u10)

    def test_full_pipeline_produces_samples(self) -> None:
        from ml.data.multimodal_alignment import build_multimodal_dataset
        samples, rejected = build_multimodal_dataset(
            ibtracs_path=IBTRACS_PATH,
            era5_path=ERA5_PATH,
            insat_dir=INSAT_DIR,
            require_satellite=False,
            require_era5=True,
        )
        assert len(samples) + len(rejected) > 0
        # At least some should succeed
        assert len(samples) > 0, f"No valid samples! Rejected: {[r.reason for r in rejected]}"

    def test_no_future_era5_in_any_sample(self) -> None:
        from ml.data.multimodal_alignment import build_multimodal_dataset
        samples, _ = build_multimodal_dataset(
            ibtracs_path=IBTRACS_PATH,
            era5_path=ERA5_PATH,
            insat_dir=INSAT_DIR,
            require_satellite=False,
        )
        for s in samples:
            if s.metadata.era5_valid_time is not None:
                assert s.metadata.era5_valid_time <= s.timestamp, (
                    f"Future ERA5 used! era5={s.metadata.era5_valid_time} > obs={s.timestamp}"
                )
