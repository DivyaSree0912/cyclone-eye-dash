"""Unit tests for Phase 7: Baseline training and evaluation pipeline."""

import math
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
import torch

from ml.data.datasets import (
    CycloneTrackDataset,
    split_single_cyclone_contiguous,
    split_multi_cyclone_by_storm,
    build_dataloaders,
)
from ml.evaluation.metrics import calculate_regression_metrics, evaluate_model
from ml.models.baseline_ffn import BaselineFFN
from ml.training.trainer import train, set_seed


@pytest.fixture
def synthetic_track_df() -> pd.DataFrame:
    """Fixture providing 20 synthetic track rows."""
    return pd.DataFrame({
        "lat": np.linspace(10.0, 20.0, 20),
        "lon": np.linspace(85.0, 90.0, 20),
        "wind": np.linspace(30.0, 120.0, 20),
    })


@pytest.fixture
def multi_cyclone_df() -> pd.DataFrame:
    """Fixture with 4 different storm tracks."""
    storms = []
    for sid in ["STORM_A", "STORM_B", "STORM_C", "STORM_D"]:
        for i in range(5):
            storms.append({
                "storm_id": sid,
                "lat": 10.0 + i,
                "lon": 85.0 + i,
                "wind": 30.0 + i * 10,
            })
    return pd.DataFrame(storms)


# ─────────────────────────────────────────────────────────────
# Splitting Strategy Tests
# ─────────────────────────────────────────────────────────────

def test_contiguous_temporal_split(synthetic_track_df):
    train_df, val_df, test_df = split_single_cyclone_contiguous(
        synthetic_track_df, train_ratio=0.70, val_ratio=0.15, test_ratio=0.15
    )
    assert len(train_df) == 14
    assert len(val_df) == 3
    assert len(test_df) == 3
    assert len(train_df) + len(val_df) + len(test_df) == 20

    # Ensure contiguous chronological indexing
    assert train_df.index[-1] < val_df.index[0]
    assert val_df.index[-1] < test_df.index[0]


def test_storm_level_split_no_leakage(multi_cyclone_df):
    train_df, val_df, test_df = split_multi_cyclone_by_storm(
        multi_cyclone_df, storm_col="storm_id", train_ratio=0.50, val_ratio=0.25, test_ratio=0.25, seed=42
    )

    train_storms = set(train_df["storm_id"].unique())
    val_storms = set(val_df["storm_id"].unique())
    test_storms = set(test_df["storm_id"].unique())

    # Zero storm leakage across splits
    assert train_storms.isdisjoint(val_storms)
    assert train_storms.isdisjoint(test_storms)
    assert val_storms.isdisjoint(test_storms)


# ─────────────────────────────────────────────────────────────
# Normalization Leakage Tests
# ─────────────────────────────────────────────────────────────

def test_train_only_normalization(synthetic_track_df):
    _, _, _, norm_stats, split_info = build_dataloaders(
        csv_path=synthetic_track_df,
        train_ratio=0.70,
        val_ratio=0.15,
        test_ratio=0.15,
        normalize=True,
    )

    train_samples = split_info["train_samples"]
    expected_train_lat_mean = float(synthetic_track_df.iloc[:train_samples]["lat"].mean())

    computed_lat_mean = float(norm_stats["feature_mean"][0])

    # Computed normalization mean must match train split exactly, not the full dataset
    assert math.isclose(computed_lat_mean, expected_train_lat_mean, rel_tol=1e-5)
    full_dataset_lat_mean = float(synthetic_track_df["lat"].mean())
    assert not math.isclose(computed_lat_mean, full_dataset_lat_mean, rel_tol=1e-3)


# ─────────────────────────────────────────────────────────────
# Metrics Calculation Tests
# ─────────────────────────────────────────────────────────────

def test_calculate_regression_metrics_exact():
    y_true = np.array([10.0, 20.0, 30.0])
    y_pred = np.array([12.0, 18.0, 33.0])  # diffs: +2, -2, +3 -> squared: 4, 4, 9 -> sum 17, mean 5.6667

    metrics = calculate_regression_metrics(y_true, y_pred, target_unit="knots")

    expected_mse = (4 + 4 + 9) / 3.0
    expected_mae = (2 + 2 + 3) / 3.0
    expected_rmse = math.sqrt(expected_mse)

    assert math.isclose(metrics["mse_knots"], expected_mse, rel_tol=1e-3)
    assert math.isclose(metrics["mae_knots"], expected_mae, rel_tol=1e-3)
    assert math.isclose(metrics["rmse_knots"], expected_rmse, rel_tol=1e-3)


def test_r2_score_perfect_prediction():
    y_true = np.array([30.0, 45.0, 60.0, 90.0])
    metrics = calculate_regression_metrics(y_true, y_true, target_unit="knots")
    assert metrics["r2_score"] == 1.0


# ─────────────────────────────────────────────────────────────
# Pipeline Checkpoint Packaging Tests
# ─────────────────────────────────────────────────────────────

def test_training_and_checkpoint_packaging(synthetic_track_df, tmp_path: Path):
    set_seed(42)
    train_loader, val_loader, test_loader, norm_stats, _ = build_dataloaders(
        csv_path=synthetic_track_df,
        batch_size=4,
        train_ratio=0.70,
        val_ratio=0.15,
        test_ratio=0.15,
        normalize=True,
    )

    model = BaselineFFN(input_dim=2, hidden_dims=[16, 8], output_dim=1)
    ckpt_dir = tmp_path / "baseline_ckpt"

    history = train(
        model=model,
        train_loader=train_loader,
        val_loader=val_loader,
        epochs=5,
        lr=0.01,
        checkpoint_dir=ckpt_dir,
        norm_stats=norm_stats,
        config={"model": {"input_dim": 2}},
        seed=42,
        verbose=False,
    )

    assert (ckpt_dir / "best.pt").exists()
    ckpt = torch.load(ckpt_dir / "best.pt", map_location="cpu")

    # Verify all metadata packaged
    assert "model_state_dict" in ckpt
    assert "norm_stats" in ckpt
    assert ckpt["norm_stats"]["feature_mean"] is not None
    assert ckpt["model_type"] == "baseline_ffn"
    assert "architecture" in ckpt

    # Verify evaluation function works with denormalization
    metrics, _, _ = evaluate_model(model, test_loader, norm_stats=norm_stats, target_unit="knots")
    assert "mae_knots" in metrics
    assert "r2_score" in metrics
    assert metrics["num_samples"] == len(test_loader.dataset)
