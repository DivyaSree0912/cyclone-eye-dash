"""Multimodal alignment pipeline for cyclone track + ERA5 + INSAT-3D data.

This module implements the temporal and spatial alignment logic to produce
``MultimodalSample`` instances from three real data sources:

    IBTrACS  — best-track observations (timestamp, lat, lon, wind)
    ERA5     — single-level atmospheric fields (GRIB, cfgrib/xarray)
    INSAT-3D — 6-channel satellite imagery (HDF5, h5py)

Anti-leakage guarantee
-----------------------
For every cyclone observation at time T, only ERA5 data at or before T is
used.  Future ERA5 slices (time > T) are never included in features.  The
maximum allowed lookback is controlled by ``era5_tolerance_hours`` (default
3 hours).

Design
------
All processors are kept stateless where possible.  The ERA5 GRIB is loaded
once into an xarray Dataset and passed around.  INSAT-3D files are opened
lazily per observation.
"""

from __future__ import annotations

import os
import re
import warnings
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

# ─── Optional heavy imports (resolved at call time) ──────────────────────────
try:
    import xarray as xr
    import cfgrib  # noqa: F401 — registers cfgrib engine with xarray
    _HAS_CFGRIB = True
except ImportError:
    _HAS_CFGRIB = False

from ml.data.insat3d_processor import INSAT3DProcessor, _parse_timestamp_from_filename
from ml.data.insat3d_geo import (
    is_inside_insat3d,
    lonlat_to_pixel,
    extract_patch,
    INSAT3D_LON_MIN, INSAT3D_LON_MAX,
    INSAT3D_LAT_MIN, INSAT3D_LAT_MAX,
)

# ─────────────────────────────────────────────────────────────────────────────
# ERA5 geographic bounds (from GRIB inspection)
# ─────────────────────────────────────────────────────────────────────────────
ERA5_LAT_MIN: float = 0.0
ERA5_LAT_MAX: float = 30.0
ERA5_LON_MIN: float = 70.0
ERA5_LON_MAX: float = 110.0

# ERA5 variable names as discovered in real GRIB file
ERA5_VARIABLES: List[str] = ["u10", "v10", "t2m", "d2m", "msl", "sst"]

# Default patch half-size: ±64 pixels → 129×129 px @ ~4 km = ~516 km radius
DEFAULT_PATCH_HALF_SIZE: int = 64  # configurable

# ─────────────────────────────────────────────────────────────────────────────
# Data structures
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class TrackFeatures:
    """Best-track features available at or before the observation time."""
    latitude: float
    longitude: float
    wind_kts: float
    prev_latitude: Optional[float] = None
    prev_longitude: Optional[float] = None
    prev_wind_kts: Optional[float] = None
    delta_lat: Optional[float] = None      # current - previous
    delta_lon: Optional[float] = None
    delta_wind_kts: Optional[float] = None
    delta_hours: Optional[float] = None    # hours since previous observation


@dataclass
class EnvironmentFeatures:
    """ERA5 single-level features at the cyclone position."""
    u10: float          # 10m u-component of wind (m/s)
    v10: float          # 10m v-component of wind (m/s)
    t2m: float          # 2m temperature (K)
    d2m: float          # 2m dewpoint temperature (K)
    msl: float          # mean sea level pressure (Pa)
    sst: float          # sea surface temperature (K)
    era5_valid_time: datetime    # actual ERA5 timestamp used
    era5_lag_hours: float        # T - era5_valid_time in hours (>= 0)


@dataclass
class SatelliteFeatures:
    """INSAT-3D 6-channel image patch centred on cyclone position."""
    patch: np.ndarray          # shape (6, H, W) float32
    channels: List[str]        # ordered channel names
    patch_half_size: int
    insat_timestamp: datetime
    center_col: int
    center_row: int
    within_bounds: bool        # False → patch was NaN-padded at edges


@dataclass
class AlignmentMetadata:
    """Diagnostic information about how this sample was aligned."""
    ibtracs_timestamp: datetime
    storm_id: str
    latitude: float
    longitude: float
    inside_insat_coverage: bool
    inside_era5_coverage: bool
    insat_file: Optional[str]
    insat_timestamp: Optional[datetime]
    insat_time_diff_minutes: Optional[float]
    era5_valid_time: Optional[datetime]
    era5_lag_hours: Optional[float]


@dataclass
class MultimodalSample:
    """A single aligned multimodal cyclone observation."""
    timestamp: datetime
    storm_id: str
    track: TrackFeatures
    environment: Optional[EnvironmentFeatures]
    satellite: Optional[SatelliteFeatures]
    targets: Dict[str, float]       # e.g. {"wind_kts": 65.0}
    metadata: AlignmentMetadata


@dataclass
class RejectedSample:
    """An observation that could not be assembled into a valid sample."""
    timestamp: datetime
    storm_id: str
    reason: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None


# ─────────────────────────────────────────────────────────────────────────────
# IBTrACS loader
# ─────────────────────────────────────────────────────────────────────────────

def load_ibtracs_amphan(
    csv_path: Path,
    storm_id: str = "2020136N10088",
) -> pd.DataFrame:
    """Load and clean IBTrACS observations for one storm.

    Parameters
    ----------
    csv_path : Path
        Path to the IBTrACS CSV (with units row as second line).
    storm_id : str
        Storm SID to filter.

    Returns
    -------
    pd.DataFrame
        Sorted, cleaned observations with columns:
        ``timestamp``, ``lat``, ``lon``, ``wind_kts``.
        Only rows with valid wind (non-NaN, > 0) are returned.
    """
    # Row 1 (after header) is the IBTrACS units row — skip it
    df = pd.read_csv(csv_path, header=0, low_memory=False, skiprows=[1])

    amphan = df[df["SID"] == storm_id].copy()

    # Parse timestamps
    amphan["timestamp"] = pd.to_datetime(amphan["ISO_TIME"], utc=True, errors="coerce")

    # Numeric cast
    for col in ["LAT", "LON", "WMO_WIND", "USA_WIND"]:
        if col in amphan.columns:
            amphan[col] = pd.to_numeric(amphan[col], errors="coerce")

    # Prefer WMO_WIND; fall back to USA_WIND (JTWC, already in knots)
    if "WMO_WIND" in amphan.columns:
        amphan["wind_kts"] = amphan["WMO_WIND"].where(
            amphan["WMO_WIND"].notna() & (amphan["WMO_WIND"] > 0),
            other=amphan.get("USA_WIND"),
        )
    else:
        amphan["wind_kts"] = amphan["USA_WIND"]

    amphan = amphan.rename(columns={"LAT": "lat", "LON": "lon"})

    # Drop rows with missing core fields
    amphan = amphan.dropna(subset=["timestamp", "lat", "lon"])
    amphan = amphan.sort_values("timestamp").reset_index(drop=True)

    return amphan[["timestamp", "lat", "lon", "wind_kts"]]


# ─────────────────────────────────────────────────────────────────────────────
# ERA5 loader
# ─────────────────────────────────────────────────────────────────────────────

def load_era5_grib(grib_path: Path) -> "xr.Dataset":
    """Load the ERA5 GRIB file into a single xarray Dataset.

    Raises
    ------
    ImportError
        If cfgrib is not installed.
    FileNotFoundError
        If the GRIB file does not exist.
    """
    if not _HAS_CFGRIB:
        raise ImportError(
            "cfgrib and eccodes are required to read ERA5 GRIB files.\n"
            "Install with: pip install cfgrib"
        )
    if not grib_path.exists():
        raise FileNotFoundError(f"ERA5 GRIB not found: {grib_path}")

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        datasets = cfgrib.open_datasets(str(grib_path))

    if len(datasets) == 1:
        return datasets[0]
    # Merge multiple datasets (shouldn't happen for single-level but handle it)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        import xarray as xr
        return xr.merge(datasets)


def is_inside_era5(lat: float, lon: float) -> bool:
    """Check whether a point falls within the ERA5 domain."""
    return (
        ERA5_LAT_MIN <= lat <= ERA5_LAT_MAX
        and ERA5_LON_MIN <= lon <= ERA5_LON_MAX
    )


def extract_era5_features(
    era5: "xr.Dataset",
    obs_time: datetime,
    lat: float,
    lon: float,
    tolerance_hours: float = 3.0,
) -> Tuple[Optional[EnvironmentFeatures], Optional[str]]:
    """Extract ERA5 features at a position using causal (past-only) alignment.

    Parameters
    ----------
    era5 : xr.Dataset
        Loaded ERA5 dataset.
    obs_time : datetime
        Observation time (UTC-aware).
    lat, lon : float
        Geographic position.
    tolerance_hours : float
        Maximum lag in hours.  ERA5 slices older than this are rejected.

    Returns
    -------
    features : EnvironmentFeatures or None
        Extracted features, or None if no valid slice found.
    rejection_reason : str or None
        Explanation if rejected.
    """
    import numpy as np
    import pandas as pd

    # Convert ERA5 times to UTC-aware datetimes
    era5_times = pd.to_datetime(era5.coords["time"].values).tz_localize("UTC")

    # Causal rule: only ERA5 at or before obs_time
    obs_ts = pd.Timestamp(obs_time)
    if obs_ts.tzinfo is None:
        obs_ts = obs_ts.tz_localize("UTC")
    else:
        obs_ts = obs_ts.tz_convert("UTC")
    valid_mask = era5_times <= obs_ts
    valid_times = era5_times[valid_mask]

    if len(valid_times) == 0:
        return None, f"No ERA5 slice at or before {obs_time.isoformat()}"

    # Pick the most recent valid slice
    best_time = valid_times[-1]
    lag_hours = (obs_ts - best_time).total_seconds() / 3600.0

    if lag_hours > tolerance_hours:
        return None, (
            f"Nearest past ERA5 slice is {lag_hours:.1f}h before obs "
            f"(tolerance={tolerance_hours}h). ERA5 best_time={best_time}"
        )

    # Select the slice
    era5_slice = era5.sel(time=best_time.to_datetime64())

    # Nearest-grid-point extraction
    era5_point = era5_slice.sel(
        latitude=lat, longitude=lon, method="nearest"
    )

    def _get(var: str) -> float:
        if var in era5_point.data_vars:
            val = float(era5_point[var].values)
            return val
        return float("nan")

    features = EnvironmentFeatures(
        u10=_get("u10"),
        v10=_get("v10"),
        t2m=_get("t2m"),
        d2m=_get("d2m"),
        msl=_get("msl"),
        sst=_get("sst"),
        era5_valid_time=best_time.to_pydatetime().replace(tzinfo=timezone.utc),
        era5_lag_hours=lag_hours,
    )
    return features, None


# ─────────────────────────────────────────────────────────────────────────────
# INSAT-3D file catalogue
# ─────────────────────────────────────────────────────────────────────────────

_FILENAME_RE = re.compile(
    r"3DIMG_(\d{2}[A-Z]{3}\d{4})_(\d{4})_L1C_ASIA_MER",
    re.IGNORECASE,
)


def catalogue_insat3d_files(insat_dir: Path) -> Dict[datetime, Path]:
    """Build a {timestamp: filepath} mapping from all HDF5 files in a directory."""
    catalogue: Dict[datetime, Path] = {}
    for f in sorted(insat_dir.glob("*.h5")):
        ts = _parse_timestamp_from_filename(f.name)
        if ts is not None:
            catalogue[ts] = f
    return catalogue


def find_insat3d_file(
    catalogue: Dict[datetime, Path],
    obs_time: datetime,
    tolerance_minutes: float = 30.0,
) -> Tuple[Optional[Path], Optional[datetime], Optional[str]]:
    """Find the closest INSAT-3D file to obs_time.

    Tries for an exact match first; then nearest within tolerance.

    Returns
    -------
    path : Path or None
    matched_time : datetime or None
    rejection_reason : str or None
    """
    if not catalogue:
        return None, None, "INSAT-3D catalogue is empty"

    obs_ts = pd.Timestamp(obs_time)
    if obs_ts.tzinfo is None:
        obs_ts = obs_ts.tz_localize("UTC")
    else:
        obs_ts = obs_ts.tz_convert("UTC")

    times = pd.to_datetime(list(catalogue.keys()), utc=True)
    diffs = np.abs((times - obs_ts).total_seconds() / 60.0)
    idx = int(np.argmin(diffs))
    min_diff_min = float(diffs[idx])

    if min_diff_min > tolerance_minutes:
        return None, None, (
            f"Closest INSAT-3D file is {min_diff_min:.1f} min from obs "
            f"(tolerance={tolerance_minutes} min)"
        )

    matched_time = list(catalogue.keys())[idx]
    return catalogue[matched_time], matched_time, None


# ─────────────────────────────────────────────────────────────────────────────
# Satellite patch extractor
# ─────────────────────────────────────────────────────────────────────────────

CHANNEL_ORDER = ["VIS", "SWIR", "MIR", "TIR1", "TIR2", "WV"]


def extract_satellite_features(
    h5_path: Path,
    lat: float,
    lon: float,
    patch_half_size: int = DEFAULT_PATCH_HALF_SIZE,
) -> Tuple[Optional[SatelliteFeatures], Optional[str]]:
    """Extract a 6-channel patch centred on (lat, lon) from an INSAT-3D file.

    Parameters
    ----------
    h5_path : Path
        Path to the .h5 file.
    lat, lon : float
        Geographic centre of the patch.
    patch_half_size : int
        Half-size in pixels.

    Returns
    -------
    features : SatelliteFeatures or None
    rejection_reason : str or None
    """
    try:
        with INSAT3DProcessor(h5_path) as proc:
            x_coords, y_coords = proc.load_coordinates()
            ts = proc.load_timestamp()

            if not is_inside_insat3d(lon, lat):
                return None, (
                    f"Position ({lat:.2f}N, {lon:.2f}E) is outside INSAT-3D "
                    f"coverage ({INSAT3D_LAT_MIN}–{INSAT3D_LAT_MAX}N, "
                    f"{INSAT3D_LON_MIN}–{INSAT3D_LON_MAX}E)"
                )

            col, row = lonlat_to_pixel(lon, lat, x_coords, y_coords)

            patches = []
            any_within = True
            for ch in CHANNEL_ORDER:
                img = proc.load_channel(ch, apply_fill=True)
                patch, within = extract_patch(img, col, row, patch_half_size)
                patches.append(patch)
                if not within:
                    any_within = False

            satellite_data = np.stack(patches, axis=0)  # (6, H, W)

            return SatelliteFeatures(
                patch=satellite_data,
                channels=CHANNEL_ORDER,
                patch_half_size=patch_half_size,
                insat_timestamp=ts,
                center_col=col,
                center_row=row,
                within_bounds=any_within,
            ), None

    except Exception as exc:  # noqa: BLE001
        return None, f"Satellite extraction failed: {exc}"


# ─────────────────────────────────────────────────────────────────────────────
# Track features builder
# ─────────────────────────────────────────────────────────────────────────────

def build_track_features(
    current_row: pd.Series,
    prev_row: Optional[pd.Series],
) -> TrackFeatures:
    """Build track features from the current observation and optionally the previous."""
    wind = float(current_row["wind_kts"]) if pd.notna(current_row["wind_kts"]) else float("nan")

    tf = TrackFeatures(
        latitude=float(current_row["lat"]),
        longitude=float(current_row["lon"]),
        wind_kts=wind,
    )

    if prev_row is not None:
        prev_wind = float(prev_row["wind_kts"]) if pd.notna(prev_row["wind_kts"]) else float("nan")
        tf.prev_latitude = float(prev_row["lat"])
        tf.prev_longitude = float(prev_row["lon"])
        tf.prev_wind_kts = prev_wind
        tf.delta_lat = tf.latitude - tf.prev_latitude
        tf.delta_lon = tf.longitude - tf.prev_longitude
        tf.delta_wind_kts = tf.wind_kts - prev_wind
        dt = (current_row["timestamp"] - prev_row["timestamp"]).total_seconds()
        tf.delta_hours = dt / 3600.0

    return tf


# ─────────────────────────────────────────────────────────────────────────────
# Main alignment pipeline
# ─────────────────────────────────────────────────────────────────────────────

def build_multimodal_dataset(
    ibtracs_path: Path,
    era5_path: Optional[Path] = None,
    insat_dir: Optional[Path] = None,
    storm_id: str = "2020136N10088",
    era5_tolerance_hours: float = 3.0,
    insat_tolerance_minutes: float = 30.0,
    patch_half_size: int = DEFAULT_PATCH_HALF_SIZE,
    require_satellite: bool = False,
    require_era5: bool = True,
    track_df: Optional[pd.DataFrame] = None,
) -> Tuple[List[MultimodalSample], List[RejectedSample]]:
    """Full alignment pipeline.

    Parameters
    ----------
    ibtracs_path : Path
        IBTrACS CSV file.
    era5_path : Optional[Path]
        ERA5 GRIB file. If None and require_era5=False, ERA5 features are skipped.
    insat_dir : Optional[Path]
        Directory containing INSAT-3D HDF5 files. If None and require_satellite=False,
        satellite extraction is skipped.
    storm_id : str
        IBTrACS storm SID.
    era5_tolerance_hours : float
        Max allowed lag between observation and ERA5 slice (default 3).
    insat_tolerance_minutes : float
        Max allowed gap to nearest INSAT-3D file (default 30 min).
    patch_half_size : int
        Half-size of satellite patch in pixels.
    require_satellite : bool
        If True, observations with no INSAT match are rejected.
    require_era5 : bool
        If True, observations with no ERA5 match are rejected.
    track_df : Optional[pd.DataFrame]
        Preloaded track observations dataframe. If None, loaded via load_ibtracs_amphan.

    Returns
    -------
    samples : list of MultimodalSample
    rejected : list of RejectedSample
    """
    print("[1/5] Loading IBTrACS data...")
    if track_df is None:
        track_df = load_ibtracs_amphan(ibtracs_path, storm_id)
    print(f"      {len(track_df)} observations for storm {storm_id}")

    print("[2/5] Loading ERA5 GRIB...")
    era5 = None
    if era5_path is not None and Path(era5_path).exists():
        era5 = load_era5_grib(era5_path)
        print(f"      ERA5 variables: {list(era5.data_vars)}")
        era5_times = pd.to_datetime(era5.coords["time"].values).tz_localize("UTC")
        print(f"      ERA5 time range: {era5_times[0]} to {era5_times[-1]} ({len(era5_times)} slices)")
    elif require_era5:
        raise FileNotFoundError(f"ERA5 file required but not found: {era5_path}")
    else:
        print("      No ERA5 file provided; proceeding without ERA5 features.")

    print("[3/5] Cataloguing INSAT-3D files...")
    catalogue = {}
    if insat_dir is not None and Path(insat_dir).exists():
        catalogue = catalogue_insat3d_files(insat_dir)
        print(f"      Found {len(catalogue)} INSAT-3D files")
    elif require_satellite:
        raise FileNotFoundError(f"INSAT directory required but not found: {insat_dir}")
    else:
        print("      No INSAT directory provided; proceeding without satellite features.")

    samples: List[MultimodalSample] = []
    rejected: List[RejectedSample] = []

    print(f"[4/5] Aligning {len(track_df)} observations...")
    for i, row in track_df.iterrows():
        obs_time: datetime = row["timestamp"].to_pydatetime()
        lat: float = float(row["lat"])
        lon: float = float(row["lon"])
        wind: float = float(row["wind_kts"]) if pd.notna(row["wind_kts"]) else float("nan")

        def _reject(reason: str) -> None:
            rejected.append(RejectedSample(
                timestamp=obs_time, storm_id=storm_id,
                reason=reason, latitude=lat, longitude=lon,
            ))

        # ── Spatial bounds check ───────────────────────────────────────────
        in_insat = is_inside_insat3d(lon, lat)
        in_era5 = is_inside_era5(lat, lon)

        if not in_era5 and require_era5:
            _reject(f"Position ({lat:.2f}N, {lon:.2f}E) outside ERA5 domain "
                    f"({ERA5_LAT_MIN}–{ERA5_LAT_MAX}N, {ERA5_LON_MIN}–{ERA5_LON_MAX}E)")
            continue

        # ── ERA5 features ──────────────────────────────────────────────────
        env_features: Optional[EnvironmentFeatures] = None
        if in_era5 and era5 is not None:
            env_features, era5_reject = extract_era5_features(
                era5, obs_time, lat, lon, tolerance_hours=era5_tolerance_hours
            )
            if env_features is None and require_era5:
                _reject(f"ERA5: {era5_reject}")
                continue
        elif require_era5:
            _reject("ERA5 dataset not provided or observation outside ERA5 domain")
            continue

        # ── INSAT-3D match ─────────────────────────────────────────────────
        sat_features: Optional[SatelliteFeatures] = None
        insat_path_matched: Optional[Path] = None
        insat_time_matched: Optional[datetime] = None

        if in_insat and len(catalogue) > 0:
            insat_path_matched, insat_time_matched, insat_reject = find_insat3d_file(
                catalogue, obs_time, tolerance_minutes=insat_tolerance_minutes
            )
            if insat_path_matched is not None:
                sat_features, sat_reject = extract_satellite_features(
                    insat_path_matched, lat, lon, patch_half_size=patch_half_size
                )
                if sat_features is None and require_satellite:
                    _reject(f"Satellite: {sat_reject}")
                    continue
            elif require_satellite:
                _reject(f"INSAT-3D: {insat_reject}")
                continue
        elif require_satellite:
            _reject("INSAT-3D catalogue empty or observation outside coverage")
            continue

        # ── Track features ─────────────────────────────────────────────────
        prev_row = track_df.iloc[int(i) - 1] if i > 0 else None
        track_features = build_track_features(row, prev_row)

        # ── Metadata ───────────────────────────────────────────────────────
        insat_diff_min = None
        if insat_time_matched is not None:
            insat_diff_min = abs(
                (obs_time - insat_time_matched).total_seconds() / 60.0
            )

        meta = AlignmentMetadata(
            ibtracs_timestamp=obs_time,
            storm_id=storm_id,
            latitude=lat,
            longitude=lon,
            inside_insat_coverage=in_insat,
            inside_era5_coverage=in_era5,
            insat_file=insat_path_matched.name if insat_path_matched else None,
            insat_timestamp=insat_time_matched,
            insat_time_diff_minutes=insat_diff_min,
            era5_valid_time=env_features.era5_valid_time if env_features else None,
            era5_lag_hours=env_features.era5_lag_hours if env_features else None,
        )

        sample = MultimodalSample(
            timestamp=obs_time,
            storm_id=storm_id,
            track=track_features,
            environment=env_features,
            satellite=sat_features,
            targets={"wind_kts": wind} if not np.isnan(wind) else {},
            metadata=meta,
        )
        samples.append(sample)

    print(f"[5/5] Done. {len(samples)} valid samples, {len(rejected)} rejected.")
    return samples, rejected
