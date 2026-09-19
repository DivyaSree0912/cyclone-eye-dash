"""Unit tests for Phase 2: IBTrACS and ERA5 preprocessing and alignment.

These tests use synthetic in-memory fixtures so they can be run without requiring
large real datasets to be downloaded or present.
"""

import io
import pytest
import numpy as np
import pandas as pd
import xarray as xr

from ml.data.ibtracs_processor import IBTrACSProcessor, IBTrACSValidationError
from ml.data.era5_processor import ERA5Processor, ERA5ValidationError
from ml.data.alignment import (
    DataAlignmentPipeline,
    TemporalMatchStrategy,
    SpatialInterpolationStrategy,
    AlignedCycloneSample,
)


@pytest.fixture
def sample_ibtracs_csv() -> io.StringIO:
    """Fixture with synthetic track data including duplicates and unordered times."""
    csv_data = (
        "ISO_TIME,LAT,LON,WMO_WIND,NAME\n"
        "2020-05-16 06:00:00,10.5,86.5,35,AMPHAN\n"
        "2020-05-16 00:00:00,10.0,86.0,30,AMPHAN\n"  # out of chronological order
        "2020-05-16 06:00:00,10.5,86.5,35,AMPHAN\n"  # duplicate timestamp
        "2020-05-16 12:00:00,11.2,86.8,45,AMPHAN\n"
        "2020-05-16 18:00:00,12.0,87.0,55,AMPHAN\n"
    )
    return io.StringIO(csv_data)


@pytest.fixture
def synthetic_era5_dataset() -> xr.Dataset:
    """Fixture providing a mock ERA5 NetCDF-like Dataset with hourly times and Bay of Bengal grid."""
    times = pd.date_range("2020-05-16 00:00:00", "2020-05-16 23:00:00", freq="1h")
    lats = np.arange(25.0, 5.0, -0.25)  # North to South 25 down to 5.25
    lons = np.arange(80.0, 95.0, 0.25)  # West to East 80 to 94.75

    shape = (len(times), len(lats), len(lons))
    np.random.seed(42)
    sst = 300.0 + np.random.randn(*shape) * 0.5  # Sea surface temp in Kelvin
    u10 = 10.0 + np.random.randn(*shape) * 2.0   # 10m U wind

    ds = xr.Dataset(
        data_vars={
            "sst": (["time", "latitude", "longitude"], sst),
            "u10": (["time", "latitude", "longitude"], u10),
        },
        coords={
            "time": times,
            "latitude": lats,
            "longitude": lons,
        },
        attrs={"title": "Synthetic ERA5 Test Dataset"},
    )
    return ds


# ─────────────────────────────────────────────────────────────
# IBTrACS Processor Tests
# ─────────────────────────────────────────────────────────────

def test_ibtracs_standardization_and_sorting(sample_ibtracs_csv):
    df_raw = pd.read_csv(sample_ibtracs_csv)
    processor = IBTrACSProcessor()
    clean_df = processor.standardize(df_raw)

    # Check columns
    assert "timestamp" in clean_df.columns
    assert "latitude" in clean_df.columns
    assert "longitude" in clean_df.columns
    assert "wind" in clean_df.columns

    # Verify duplicate at 06:00:00 was dropped (5 rows -> 4 unique)
    assert len(clean_df) == 4

    # Verify chronological ordering
    assert clean_df["timestamp"].is_monotonic_increasing

    # Verify UTC timezone
    assert clean_df["timestamp"].dt.tz is not None
    assert str(clean_df["timestamp"].dt.tz) == "UTC"


def test_ibtracs_validation_invalid_bounds():
    invalid_data = pd.DataFrame({
        "time": ["2020-05-16 00:00:00", "2020-05-16 06:00:00"],
        "lat": [10.0, 95.0],  # 95.0 is out of valid latitude bounds
        "lon": [86.0, 87.0],
        "wind": [30, 45],
    })
    processor = IBTrACSProcessor()
    clean_df = processor.standardize(invalid_data)
    # The invalid latitude row should have been filtered out
    assert len(clean_df) == 1
    assert clean_df.iloc[0]["latitude"] == 10.0


def test_ibtracs_missing_columns():
    bad_df = pd.DataFrame({"some_other_col": [1, 2, 3]})
    processor = IBTrACSProcessor()
    with pytest.raises(IBTrACSValidationError):
        processor.standardize(bad_df)


# ─────────────────────────────────────────────────────────────
# ERA5 Processor Tests
# ─────────────────────────────────────────────────────────────

def test_era5_processor_grid_and_variables(synthetic_era5_dataset):
    proc = ERA5Processor(synthetic_era5_dataset)

    assert "sst" in proc.available_variables
    assert "u10" in proc.available_variables

    grid = proc.grid_info
    assert grid["latitude_bounds"][0] <= 5.25
    assert grid["latitude_bounds"][1] >= 25.0
    assert grid["num_timesteps"] == 24


def test_era5_extract_point(synthetic_era5_dataset):
    proc = ERA5Processor(synthetic_era5_dataset)
    target_time = pd.Timestamp("2020-05-16 06:00:00", tz="UTC")

    # Extract nearest
    val_nearest = proc.extract_point(
        timestamp=target_time,
        latitude=12.0,
        longitude=87.0,
        variables=["sst", "u10"],
        method="nearest",
    )
    assert "sst" in val_nearest
    assert "u10" in val_nearest
    assert 295.0 < val_nearest["sst"] < 305.0

    # Extract linear interpolation
    val_linear = proc.extract_point(
        timestamp=target_time,
        latitude=12.1,
        longitude=87.1,
        variables=["sst"],
        method="linear",
    )
    assert "sst" in val_linear
    assert 295.0 < val_linear["sst"] < 305.0


def test_era5_out_of_bounds(synthetic_era5_dataset):
    proc = ERA5Processor(synthetic_era5_dataset)
    target_time = pd.Timestamp("2020-05-16 06:00:00", tz="UTC")
    # Coordinates in Atlantic Ocean (outside 80E-95E grid)
    with pytest.raises(ERA5ValidationError):
        proc.extract_point(target_time, latitude=12.0, longitude=-40.0)


# ─────────────────────────────────────────────────────────────
# Multimodal Alignment Pipeline Tests
# ─────────────────────────────────────────────────────────────

def test_data_alignment_pipeline(sample_ibtracs_csv, synthetic_era5_dataset):
    ibtracs_proc = IBTrACSProcessor()
    clean_tracks = ibtracs_proc.standardize(pd.read_csv(sample_ibtracs_csv))

    era5_proc = ERA5Processor(synthetic_era5_dataset)
    pipeline = DataAlignmentPipeline(
        era5_processor=era5_proc,
        temporal_strategy=TemporalMatchStrategy.NEAREST_WITHIN_THRESHOLD,
        max_time_diff_hours=1.0,
        spatial_strategy=SpatialInterpolationStrategy.NEAREST,
    )

    samples, summary = pipeline.align(clean_tracks)

    assert summary["successfully_aligned"] == 4
    assert summary["dropped_points"] == 0
    assert len(samples) == 4

    first_sample = samples[0]
    assert isinstance(first_sample, AlignedCycloneSample)
    assert first_sample.latitude == 10.0
    assert first_sample.longitude == 86.0
    assert first_sample.wind == 30.0
    assert "sst" in first_sample.era5_features
    assert "u10" in first_sample.era5_features

    # Test dictionary export
    d = first_sample.to_dict()
    assert d["latitude"] == 10.0
    assert "era5_sst" in d


def test_alignment_drops_unmatched_times(synthetic_era5_dataset):
    # Observation time outside ERA5 date range (May 18 vs May 16)
    out_of_range_track = pd.DataFrame({
        "timestamp": pd.to_datetime(["2020-05-18 12:00:00"], utc=True),
        "latitude": [15.0],
        "longitude": [88.0],
        "wind": [90.0],
    })
    era5_proc = ERA5Processor(synthetic_era5_dataset)
    pipeline = DataAlignmentPipeline(
        era5_processor=era5_proc,
        max_time_diff_hours=3.0,
    )
    samples, summary = pipeline.align(out_of_range_track)

    assert summary["successfully_aligned"] == 0
    assert summary["dropped_points"] == 1
    assert "Temporal alignment failed" in summary["drop_details"][0]["reason"]


def test_satellite_extensibility_hook(sample_ibtracs_csv, synthetic_era5_dataset):
    ibtracs_proc = IBTrACSProcessor()
    clean_tracks = ibtracs_proc.standardize(pd.read_csv(sample_ibtracs_csv))
    era5_proc = ERA5Processor(synthetic_era5_dataset)

    pipeline = DataAlignmentPipeline(era5_processor=era5_proc)
    samples, _ = pipeline.align(clean_tracks)

    # Mock satellite loader function representing future INSAT-3D hook
    def mock_satellite_loader(t, lat, lon):
        return {"channel_tir1": np.zeros((64, 64)), "center": (lat, lon)}

    samples_with_sat = pipeline.attach_satellite_data(samples, mock_satellite_loader)
    assert samples_with_sat[0].satellite_features is not None
    assert "channel_tir1" in samples_with_sat[0].satellite_features
