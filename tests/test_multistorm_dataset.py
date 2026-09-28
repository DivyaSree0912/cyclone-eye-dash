"""Unit and integration tests for MultiStormDataset, disjoint splitting, and availability classification."""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

import numpy as np
import pandas as pd
import pytest
import torch

from ml.data.multistorm_dataset import (
    FeatureNormalizer,
    MultiStormDataset,
    StormSplitResult,
    split_storms_disjoint,
)
from scripts.build_storm_inventory import classify_storm_availability

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = PROJECT_ROOT / "data" / "processed" / "amphan_alignment_manifest.csv"
JSON_MANIFEST_PATH = PROJECT_ROOT / "data" / "multimodal_manifest.json"
INSAT_BASE_DIR = PROJECT_ROOT / "data" / "raw" / "insat3d" / "amphan"


# ─────────────────────────────────────────────────────────────────────────────
# Synthetic Fixtures
# ─────────────────────────────────────────────────────────────────────────────

@pytest.fixture
def synthetic_multistorm_df() -> pd.DataFrame:
    """Create a synthetic DataFrame representing 3 distinct storms."""
    rows = []
    # Storm A: 4 observations
    for i in range(4):
        rows.append({
            "storm_id": "STORM_A",
            "timestamp": f"2020-05-10T0{i}:00:00+00:00",
            "lat": 10.0 + i * 0.5,
            "lon": 85.0 + i * 0.5,
            "wind_kts_target": 35.0 + i * 5,
            "wind_source": "WMO",
            "track_lat": 10.0 + i * 0.5,
            "track_lon": 85.0 + i * 0.5,
            "track_wind_kts": 35.0 + i * 5,
            "era5_valid_time": f"2020-05-10T0{i}:00:00+00:00",
            "era5_u10": 10.0,
            "era5_v10": 15.0,
            "era5_t2m": 300.0,
            "era5_d2m": 295.0,
            "era5_msl": 100500.0,
            "era5_sst": 303.0,
            "insat_file": None,
        })
    # Storm B: 3 observations
    for i in range(3):
        rows.append({
            "storm_id": "STORM_B",
            "timestamp": f"2021-06-15T0{i}:00:00+00:00",
            "lat": 12.0 + i * 0.5,
            "lon": 70.0 + i * 0.5,
            "wind_kts_target": 45.0 + i * 10,
            "wind_source": "USA",
            "track_lat": 12.0 + i * 0.5,
            "track_lon": 70.0 + i * 0.5,
            "track_wind_kts": 45.0 + i * 10,
            "era5_valid_time": f"2021-06-15T0{i}:00:00+00:00",
            "era5_u10": 12.0,
            "era5_v10": 18.0,
            "era5_t2m": 301.0,
            "era5_d2m": 296.0,
            "era5_msl": 100000.0,
            "era5_sst": 304.0,
            "insat_file": None,
        })
    # Storm C: 5 observations
    for i in range(5):
        rows.append({
            "storm_id": "STORM_C",
            "timestamp": f"2022-10-20T0{i}:00:00+00:00",
            "lat": 15.0 + i * 0.5,
            "lon": 90.0 + i * 0.5,
            "wind_kts_target": 55.0 + i * 5,
            "wind_source": "WMO",
            "track_lat": 15.0 + i * 0.5,
            "track_lon": 90.0 + i * 0.5,
            "track_wind_kts": 55.0 + i * 5,
            "era5_valid_time": None,  # Track only
            "era5_u10": np.nan,
            "era5_v10": np.nan,
            "era5_t2m": np.nan,
            "era5_d2m": np.nan,
            "era5_msl": np.nan,
            "era5_sst": np.nan,
            "insat_file": None,
        })
    return pd.DataFrame(rows)


# ─────────────────────────────────────────────────────────────────────────────
# MultiStormDataset Tests
# ─────────────────────────────────────────────────────────────────────────────

def test_multistorm_dataset_creation_empty():
    ds = MultiStormDataset()
    assert len(ds) == 0
    assert ds.storm_ids == []
    assert ds.num_storms == 0


def test_multistorm_dataset_synthetic(synthetic_multistorm_df: pd.DataFrame):
    ds = MultiStormDataset(df=synthetic_multistorm_df)
    assert len(ds) == 12  # 4 + 3 + 5
    assert ds.num_storms == 3
    assert ds.storm_ids == ["STORM_A", "STORM_B", "STORM_C"]

    # Check sample 0 (Storm A)
    s0 = ds[0]
    assert s0["storm_id"] == "STORM_A"
    assert isinstance(s0["track"], torch.Tensor)
    assert s0["track"].shape == (10,)
    assert s0["has_environment"] is True
    assert s0["environment"].shape == (6,)
    assert s0["has_satellite"] is False
    assert s0["satellite"] is None
    assert s0["target"].item() == 35.0

    # Check sample 7 (Storm C, index 4+3=7)
    s7 = ds[7]
    assert s7["storm_id"] == "STORM_C"
    assert s7["has_environment"] is False
    assert s7["environment"] is None


def test_multistorm_dataset_filter_by_storm(synthetic_multistorm_df: pd.DataFrame):
    ds_filtered = MultiStormDataset(df=synthetic_multistorm_df, storm_ids=["STORM_B"])
    assert len(ds_filtered) == 3
    assert ds_filtered.storm_ids == ["STORM_B"]
    for i in range(len(ds_filtered)):
        assert ds_filtered[i]["storm_id"] == "STORM_B"


def test_multistorm_dataset_get_storm_subset(synthetic_multistorm_df: pd.DataFrame):
    ds = MultiStormDataset(df=synthetic_multistorm_df)
    ds_c = ds.get_storm_dataset("STORM_C")
    assert len(ds_c) == 5
    assert ds_c.storm_ids == ["STORM_C"]


# ─────────────────────────────────────────────────────────────────────────────
# Normalizer Tests
# ─────────────────────────────────────────────────────────────────────────────

def test_feature_normalizer_strictly_on_train(synthetic_multistorm_df: pd.DataFrame):
    train_df = synthetic_multistorm_df[synthetic_multistorm_df["storm_id"] == "STORM_A"]
    test_df = synthetic_multistorm_df[synthetic_multistorm_df["storm_id"] == "STORM_B"]

    cols = ["track_lat", "track_wind_kts"]
    normalizer = FeatureNormalizer()
    normalizer.fit(train_df, cols)

    assert normalizer.fitted is True
    assert "track_lat" in normalizer.means
    assert normalizer.means["track_lat"] == pytest.approx(10.75, rel=1e-2)

    # Transform test without updating normalizer statistics
    test_arr = test_df[cols].to_numpy()
    transformed_test = normalizer.transform(test_arr, cols)

    assert transformed_test.shape == test_arr.shape
    # Ensure normalizer mean did not change to test data mean
    assert normalizer.means["track_lat"] == pytest.approx(10.75, rel=1e-2)


# ─────────────────────────────────────────────────────────────────────────────
# Disjoint Splitting Tests
# ─────────────────────────────────────────────────────────────────────────────

def test_split_storms_disjoint_strict_leakage_assertion():
    """Verify that train, validation, and test storm sets are strictly disjoint."""
    storms = [f"STORM_{chr(65+i)}" for i in range(10)]  # STORM_A through STORM_J
    result = split_storms_disjoint(storms, train_ratio=0.7, val_ratio=0.15, test_ratio=0.15, seed=42)

    assert result.is_disjoint is True
    tr = set(result.train_storms)
    va = set(result.val_storms)
    te = set(result.test_storms)

    # Mathematical disjointness check
    assert tr.isdisjoint(va)
    assert tr.isdisjoint(te)
    assert va.isdisjoint(te)

    # Every storm assigned to exactly one partition
    all_assigned = tr | va | te
    assert all_assigned == set(storms)
    assert len(all_assigned) == 10


def test_split_storms_disjoint_on_dataframe(synthetic_multistorm_df: pd.DataFrame):
    result = split_storms_disjoint(
        synthetic_multistorm_df,
        train_ratio=0.34,
        val_ratio=0.33,
        test_ratio=0.33,
        seed=1,
    )
    assert result.is_disjoint is True
    assert result.num_train_storms == 1
    assert result.num_val_storms == 1
    assert result.num_test_storms == 1

    # Indices must cover all rows without overlap
    tr_idx = set(result.train_indices)
    va_idx = set(result.val_indices)
    te_idx = set(result.test_indices)

    assert tr_idx.isdisjoint(va_idx)
    assert tr_idx.isdisjoint(te_idx)
    assert va_idx.isdisjoint(te_idx)
    assert len(tr_idx | va_idx | te_idx) == len(synthetic_multistorm_df)


def test_split_storms_disjoint_single_storm_warning():
    """Single-storm input triggers user warning and assigns all to train."""
    with pytest.warns(UserWarning, match="Only 1 unique storm"):
        result = split_storms_disjoint(["2020136N10088"])
    assert result.train_storms == ["2020136N10088"]
    assert result.val_storms == []
    assert result.test_storms == []
    assert result.is_disjoint is True


# ─────────────────────────────────────────────────────────────────────────────
# Availability Classification Tests
# ─────────────────────────────────────────────────────────────────────────────

def test_classify_storm_availability_tiers():
    assert classify_storm_availability(True, True, True, True) == "FULL_MULTIMODAL"
    assert classify_storm_availability(True, True, False, False) == "IBTRACS_ERA5_ONLY"
    assert classify_storm_availability(True, False, False, False) == "IBTRACS_ONLY"
    assert classify_storm_availability(True, False, True, False) == "INSAT_AVAILABLE_BUT_ALIGNMENT_INCOMPLETE"
    assert classify_storm_availability(False, True, True, False) == "UNAVAILABLE"


# ─────────────────────────────────────────────────────────────────────────────
# Real Amphan Integration Tests
# ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.skipif(not MANIFEST_PATH.exists(), reason="Amphan manifest CSV not found")
def test_real_amphan_multistorm_dataset_loading():
    ds = MultiStormDataset(
        manifest_paths=MANIFEST_PATH,
        insat_base_dir=INSAT_BASE_DIR,
    )
    assert len(ds) == 51
    assert ds.storm_ids == ["2020136N10088"]

    s0 = ds[0]
    assert s0["storm_id"] == "2020136N10088"
    assert s0["track"].shape == (10,)
    assert s0["environment"].shape == (6,)
    assert s0["has_environment"] is True
    assert s0["target"].item() == 20.0
    assert s0["metadata"]["wind_source"] in ("WMO", "USA")


@pytest.mark.skipif(not JSON_MANIFEST_PATH.exists(), reason="multimodal_manifest.json not found")
def test_real_json_manifest_contents():
    with open(JSON_MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest_list = json.load(f)

    assert isinstance(manifest_list, list)
    assert len(manifest_list) == 1858

    amphan_entries = [m for m in manifest_list if m["storm_id"] == "2020136N10088"]
    assert len(amphan_entries) == 1
    amphan = amphan_entries[0]

    assert amphan["storm_name"] == "AMPHAN"
    assert amphan["classification"] == "FULL_MULTIMODAL"
    assert amphan["ibtracs_available"] is True
    assert amphan["era5_available"] is True
    assert amphan["insat3d_available"] is True
    assert amphan["multimodal_ready"] is True

    # Count how many are classified FULL_MULTIMODAL (strictly 1: Amphan)
    full_multi = [m for m in manifest_list if m["classification"] == "FULL_MULTIMODAL"]
    assert len(full_multi) == 1
