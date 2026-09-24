"""Tests for the INSAT-3D HDF5 preprocessing module.

Test design
-----------
* Lightweight synthetic HDF5 fixture — unit tests that run without the real
  90-file Amphan dataset.  The fixture closely mirrors the known real-file
  structure (channel names, coordinate arrays, time dataset, etc.).

* Optional real-data tests — marked with ``@pytest.mark.realdata`` and
  skipped automatically when the real file is absent.  These provide an
  end-to-end smoke test against the actual INSAT-3D product.

Run all tests (including synthetic fixtures):
    python -m pytest tests/test_insat3d_processor.py -v

Run only lightweight tests:
    python -m pytest tests/test_insat3d_processor.py -v -m "not realdata"

Run including real-data tests (requires data/raw/insat3d/amphan/*.h5):
    python -m pytest tests/test_insat3d_processor.py -v
"""

from __future__ import annotations

import io
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Generator

import numpy as np
import pytest

import h5py

from ml.data.insat3d_processor import (
    CHANNEL_MAP,
    INSAT3DProcessor,
    INSAT3DValidationError,
    _parse_timestamp_from_filename,
)

# ─────────────────────────────────────────────────────────────────────────────
# Paths
# ─────────────────────────────────────────────────────────────────────────────

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REAL_FILE = PROJECT_ROOT / "data" / "raw" / "insat3d" / "amphan" / "3DIMG_15MAY2020_0600_L1C_ASIA_MER_V01R00.h5"

REAL_DATA_AVAILABLE = REAL_FILE.exists()

# ─────────────────────────────────────────────────────────────────────────────
# Synthetic HDF5 fixture
# ─────────────────────────────────────────────────────────────────────────────

_SYNTH_ROWS = 64
_SYNTH_COLS = 64

def _make_synthetic_h5(path: Path, missing_channel: str | None = None) -> None:
    """Create a minimal synthetic HDF5 file mimicking 3DIMG_L1C structure."""
    rng = np.random.default_rng(42)
    with h5py.File(path, "w") as f:
        # Root-level attributes (mimicking real file)
        f.attrs["Product_Name"] = b"3DIMG_15MAY2020_0600_L1C_ASIA_MER_V01R00"
        f.attrs["Sensor_Name"] = b"Imager"

        # Coordinate arrays (1-D; real file may differ — intentionally generic)
        f.create_dataset("X", data=np.linspace(44.0, 136.0, _SYNTH_COLS), dtype=np.float64)
        f.create_dataset("Y", data=np.linspace(40.0, -40.0, _SYNTH_ROWS), dtype=np.float64)

        # Time dataset (bytes string in ISO-like format)
        f.create_dataset("time", data=b"2020-05-15T06:00:00")

        # Projection information
        f.create_dataset("Projection_Information", data=b"LATLON")

        # Six primary channels
        for ch_name, ds_name in CHANNEL_MAP.items():
            if missing_channel and ds_name == missing_channel:
                continue
            data = rng.integers(0, 4096, size=(_SYNTH_ROWS, _SYNTH_COLS), dtype=np.uint16)
            ds = f.create_dataset(ds_name, data=data)
            ds.attrs["units"] = b"count"
            ds.attrs["long_name"] = ds_name.encode()

        # Some derived products (radiance, temp) like the real file
        f.create_dataset("IMG_TIR1_RADIANCE", data=rng.random((_SYNTH_ROWS, _SYNTH_COLS)).astype(np.float32))
        f.create_dataset("IMG_TIR1_TEMP",     data=(220.0 + rng.random((_SYNTH_ROWS, _SYNTH_COLS)) * 80).astype(np.float32))

        # Ancillary angle datasets
        f.create_dataset("Sat_Azimuth",   data=rng.random((_SYNTH_ROWS, _SYNTH_COLS)).astype(np.float32))
        f.create_dataset("Sun_Elevation", data=rng.random((_SYNTH_ROWS, _SYNTH_COLS)).astype(np.float32))


@pytest.fixture(scope="module")
def synthetic_h5(tmp_path_factory: pytest.TempPathFactory) -> Generator[Path, None, None]:
    """Temporary synthetic HDF5 file available for the whole test module."""
    tmp_dir = tmp_path_factory.mktemp("insat3d")
    h5_path = tmp_dir / "3DIMG_15MAY2020_0600_L1C_ASIA_MER_V01R00.h5"
    _make_synthetic_h5(h5_path)
    yield h5_path


@pytest.fixture(scope="module")
def synthetic_h5_missing_channel(tmp_path_factory: pytest.TempPathFactory) -> Generator[Path, None, None]:
    """Synthetic HDF5 with IMG_VIS deliberately absent (tests missing-channel handling)."""
    tmp_dir = tmp_path_factory.mktemp("insat3d_mc")
    h5_path = tmp_dir / "3DIMG_15MAY2020_0600_L1C_ASIA_MER_V01R00_no_vis.h5"
    _make_synthetic_h5(h5_path, missing_channel="IMG_VIS")
    yield h5_path


@pytest.fixture(scope="module")
def synthetic_h5_missing_coord(tmp_path_factory: pytest.TempPathFactory) -> Generator[Path, None, None]:
    """Synthetic HDF5 with the 'X' coordinate missing — should raise at construction."""
    tmp_dir = tmp_path_factory.mktemp("insat3d_nc")
    h5_path = tmp_dir / "3DIMG_bad_no_x.h5"
    with h5py.File(h5_path, "w") as f:
        f.create_dataset("Y", data=np.linspace(40.0, -40.0, 16))
        f.create_dataset("IMG_TIR1", data=np.zeros((16, 16), dtype=np.uint16))
    yield h5_path


# ─────────────────────────────────────────────────────────────────────────────
# 1. File opening and construction
# ─────────────────────────────────────────────────────────────────────────────

class TestFileOpening:
    def test_open_synthetic_file(self, synthetic_h5: Path) -> None:
        proc = INSAT3DProcessor(synthetic_h5)
        assert proc.filepath == synthetic_h5
        proc.close()

    def test_context_manager_closes_file(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            assert proc.available_channels  # non-empty
        # After context exit the file handle should be closed
        assert not proc._f.id.valid

    def test_missing_file_raises(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            INSAT3DProcessor(tmp_path / "nonexistent.h5")

    def test_missing_coordinate_raises(self, synthetic_h5_missing_coord: Path) -> None:
        """File without X dataset must raise INSAT3DValidationError at construction."""
        with pytest.raises(INSAT3DValidationError, match="X"):
            INSAT3DProcessor(synthetic_h5_missing_coord)


# ─────────────────────────────────────────────────────────────────────────────
# 2. Dataset discovery
# ─────────────────────────────────────────────────────────────────────────────

class TestDatasetDiscovery:
    def test_available_datasets_not_empty(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            assert len(proc.available_datasets) > 0

    def test_available_datasets_includes_channels(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            ds_names = proc.available_datasets
            for ds_name in CHANNEL_MAP.values():
                assert ds_name in ds_names, f"{ds_name} not found in available_datasets"

    def test_available_datasets_includes_coordinates(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            assert "X" in proc.available_datasets
            assert "Y" in proc.available_datasets


# ─────────────────────────────────────────────────────────────────────────────
# 3. Six primary channels
# ─────────────────────────────────────────────────────────────────────────────

class TestChannels:
    def test_all_six_channels_identified(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            available = proc.available_channels
        for ch in CHANNEL_MAP.keys():
            assert ch in available, f"Channel {ch} not identified"

    def test_channel_map_has_six_entries(self) -> None:
        assert len(CHANNEL_MAP) == 6
        expected = {"VIS", "SWIR", "MIR", "TIR1", "TIR2", "WV"}
        assert set(CHANNEL_MAP.keys()) == expected

    def test_load_channel_returns_float32(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            arr = proc.load_channel("TIR1")
        assert arr.dtype == np.float32

    def test_load_channel_shape_is_2d(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            arr = proc.load_channel("VIS")
        assert arr.ndim == 2, f"Expected 2D array, got shape {arr.shape}"

    def test_load_channel_unknown_name_raises(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            with pytest.raises(ValueError, match="Unknown channel"):
                proc.load_channel("UNKNOWN")

    def test_load_channel_missing_dataset_raises(self, synthetic_h5_missing_channel: Path) -> None:
        with INSAT3DProcessor(synthetic_h5_missing_channel) as proc:
            with pytest.raises(INSAT3DValidationError, match="VIS"):
                proc.load_channel("VIS")

    def test_load_all_channels_returns_dict(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            channels = proc.load_channels()
        assert isinstance(channels, dict)
        assert len(channels) == 6
        for k, v in channels.items():
            assert isinstance(v, np.ndarray), f"Channel {k} is not ndarray"

    def test_load_subset_channels(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            subset = proc.load_channels(["TIR1", "TIR2"])
        assert set(subset.keys()) == {"TIR1", "TIR2"}

    def test_missing_channel_reported_in_available(self, synthetic_h5_missing_channel: Path) -> None:
        with INSAT3DProcessor(synthetic_h5_missing_channel) as proc:
            available = proc.available_channels
        assert "VIS" not in available
        # The other five should still be there
        for ch in ("SWIR", "MIR", "TIR1", "TIR2", "WV"):
            assert ch in available


# ─────────────────────────────────────────────────────────────────────────────
# 4. Coordinates
# ─────────────────────────────────────────────────────────────────────────────

class TestCoordinates:
    def test_load_coordinates_returns_two_arrays(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            x, y = proc.load_coordinates()
        assert isinstance(x, np.ndarray)
        assert isinstance(y, np.ndarray)

    def test_coordinates_are_float64(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            x, y = proc.load_coordinates()
        assert x.dtype == np.float64
        assert y.dtype == np.float64

    def test_coordinate_length_positive(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            x, y = proc.load_coordinates()
        assert x.size > 0
        assert y.size > 0


# ─────────────────────────────────────────────────────────────────────────────
# 5. Timestamp parsing
# ─────────────────────────────────────────────────────────────────────────────

class TestTimestamp:
    def test_load_timestamp_from_dataset(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            ts = proc.load_timestamp()
        assert ts is not None
        assert isinstance(ts, datetime)
        assert ts.tzinfo == timezone.utc

    def test_timestamp_values(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            ts = proc.load_timestamp()
        assert ts.year == 2020
        assert ts.month == 5
        assert ts.day == 15
        assert ts.hour == 6
        assert ts.minute == 0

    def test_filename_parsing_standard_format(self) -> None:
        ts = _parse_timestamp_from_filename("3DIMG_15MAY2020_0600_L1C_ASIA_MER_V01R00.h5")
        assert ts is not None
        assert ts == datetime(2020, 5, 15, 6, 0, tzinfo=timezone.utc)

    def test_filename_parsing_different_date(self) -> None:
        ts = _parse_timestamp_from_filename("3DIMG_20MAY2020_1200_L1C_ASIA_MER_V01R00.h5")
        assert ts is not None
        assert ts.day == 20
        assert ts.month == 5
        assert ts.hour == 12
        assert ts.minute == 0

    def test_filename_parsing_invalid_returns_none(self) -> None:
        assert _parse_timestamp_from_filename("random_file.h5") is None


# ─────────────────────────────────────────────────────────────────────────────
# 6. Fill value handling
# ─────────────────────────────────────────────────────────────────────────────

class TestFillValues:
    def test_apply_fill_replaces_with_nan(self, tmp_path: Path) -> None:
        """Verify that fill values are replaced with NaN when apply_fill=True."""
        h5_path = tmp_path / "fill_test.h5"
        fill_value = 65535
        data = np.full((10, 10), fill_value, dtype=np.uint16)
        data[5, 5] = 100  # one non-fill pixel

        with h5py.File(h5_path, "w") as f:
            f.create_dataset("X", data=np.arange(10, dtype=np.float64))
            f.create_dataset("Y", data=np.arange(10, dtype=np.float64))
            ds = f.create_dataset("IMG_TIR1", data=data, fillvalue=fill_value)

        with INSAT3DProcessor(h5_path) as proc:
            arr = proc.load_channel("TIR1", apply_fill=True)
        # All fill pixels should be NaN
        assert np.isnan(arr[0, 0])
        # The one valid pixel should remain
        assert arr[5, 5] == pytest.approx(100.0)

    def test_no_fill_application_preserves_values(self, tmp_path: Path) -> None:
        fill_value = 65535
        data = np.full((10, 10), fill_value, dtype=np.uint16)
        h5_path = tmp_path / "fill_test2.h5"
        with h5py.File(h5_path, "w") as f:
            f.create_dataset("X", data=np.arange(10, dtype=np.float64))
            f.create_dataset("Y", data=np.arange(10, dtype=np.float64))
            f.create_dataset("IMG_TIR1", data=data, fillvalue=fill_value)

        with INSAT3DProcessor(h5_path) as proc:
            arr = proc.load_channel("TIR1", apply_fill=False)
        # Fill value should NOT be replaced with NaN
        assert arr[0, 0] == pytest.approx(float(fill_value))


# ─────────────────────────────────────────────────────────────────────────────
# 7. Validation report
# ─────────────────────────────────────────────────────────────────────────────

class TestValidation:
    def test_validate_returns_dict(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            report = proc.validate()
        assert isinstance(report, dict)
        assert "valid" in report
        assert "errors" in report
        assert "warnings" in report

    def test_complete_file_is_valid(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            report = proc.validate()
        assert report["valid"] is True
        assert len(report["errors"]) == 0

    def test_missing_channel_produces_warning(self, synthetic_h5_missing_channel: Path) -> None:
        with INSAT3DProcessor(synthetic_h5_missing_channel) as proc:
            report = proc.validate()
        # Missing channel is a warning (not a fatal error)
        assert any("VIS" in w for w in report["warnings"])


# ─────────────────────────────────────────────────────────────────────────────
# 8. Inspection API
# ─────────────────────────────────────────────────────────────────────────────

class TestInspection:
    def test_inspect_returns_dict(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            summary = proc.inspect()
        assert isinstance(summary, dict)
        assert "datasets" in summary
        assert "available_channels" in summary

    def test_inspect_lists_datasets(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            summary = proc.inspect()
        assert len(summary["datasets"]) > 0

    def test_inspect_channel_has_shape(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            summary = proc.inspect()
        assert "IMG_TIR1" in summary["datasets"]
        info = summary["datasets"]["IMG_TIR1"]
        assert "shape" in info
        assert len(info["shape"]) == 2


# ─────────────────────────────────────────────────────────────────────────────
# 9. Projection information
# ─────────────────────────────────────────────────────────────────────────────

class TestProjectionInfo:
    def test_load_projection_info_returns_dict(self, synthetic_h5: Path) -> None:
        with INSAT3DProcessor(synthetic_h5) as proc:
            proj = proc.load_projection_info()
        assert isinstance(proj, dict)
        assert "value" in proj
        assert "attributes" in proj

    def test_missing_projection_returns_none_value(self, tmp_path: Path) -> None:
        h5_path = tmp_path / "no_proj.h5"
        with h5py.File(h5_path, "w") as f:
            f.create_dataset("X", data=np.arange(4, dtype=np.float64))
            f.create_dataset("Y", data=np.arange(4, dtype=np.float64))
        with INSAT3DProcessor(h5_path) as proc:
            proj = proc.load_projection_info()
        assert proj["value"] is None


# ─────────────────────────────────────────────────────────────────────────────
# 10. Real-data smoke tests (skipped when data absent)
# ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.skipif(not REAL_DATA_AVAILABLE, reason="Real INSAT-3D file not available")
class TestRealFile:
    def test_opens_real_file(self) -> None:
        with INSAT3DProcessor(REAL_FILE) as proc:
            assert proc.filepath == REAL_FILE

    def test_real_file_has_six_channels(self) -> None:
        with INSAT3DProcessor(REAL_FILE) as proc:
            available = proc.available_channels
        assert len(available) == 6, f"Expected 6 channels, got {available}"

    def test_real_file_has_coordinates(self) -> None:
        with INSAT3DProcessor(REAL_FILE) as proc:
            x, y = proc.load_coordinates()
        assert x.ndim >= 1
        assert y.ndim >= 1
        assert x.size > 0
        assert y.size > 0

    def test_real_file_timestamp(self) -> None:
        with INSAT3DProcessor(REAL_FILE) as proc:
            ts = proc.load_timestamp()
        # time = 10_713_960 minutes since 2000-01-01 00:00 UTC → 2020-05-15 06:00 UTC
        assert ts is not None
        assert ts.year == 2020
        assert ts.month == 5
        assert ts.day == 15
        assert ts.hour == 6
        assert ts.minute == 0
        assert ts.tzinfo == timezone.utc

    def test_real_file_tir1_channel(self) -> None:
        with INSAT3DProcessor(REAL_FILE) as proc:
            arr = proc.load_channel("TIR1", apply_fill=True)
        assert arr.ndim == 2
        assert arr.dtype == np.float32

    def test_real_file_validates_without_errors(self) -> None:
        with INSAT3DProcessor(REAL_FILE) as proc:
            report = proc.validate()
        assert report["valid"] is True, f"Validation errors: {report['errors']}"

    def test_real_file_projection_info(self) -> None:
        with INSAT3DProcessor(REAL_FILE) as proc:
            proj = proc.load_projection_info()
        # We do not assert specific projection details — those are discovered at runtime
        assert isinstance(proj, dict)
