"""IBTrACS cyclone track dataset and data loader factories for PyTorch.

Supports:
1. Row-wise regression: [latitude, longitude] -> [wind]
2. Contiguous temporal splitting (for single-storm datasets such as Cyclone Amphan)
3. Storm-level splitting (for multi-cyclone datasets to prevent cross-storm leakage)
4. Train-only normalization calculation (zero leakage to val/test)
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader, Dataset


class CycloneTrackDataset(Dataset):
    """Row-wise regression dataset: (lat, lon) -> wind.

    Parameters
    ----------
    features : np.ndarray
        Array of shape ``(N, 2)`` — latitude and longitude.
    targets : np.ndarray
        Array of shape ``(N, 1)`` — maximum sustained wind speed (knots).
    """

    def __init__(self, features: np.ndarray, targets: np.ndarray) -> None:
        self.features = torch.tensor(features, dtype=torch.float32)
        self.targets = torch.tensor(targets, dtype=torch.float32)

    def __len__(self) -> int:
        return len(self.features)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, torch.Tensor]:
        return self.features[idx], self.targets[idx]


def split_single_cyclone_contiguous(
    df: pd.DataFrame,
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Contiguous temporal split for a single cyclone track.

    Preserves chronological order:
    [0 : n_train] -> train
    [n_train : n_train + n_val] -> validation
    [n_train + n_val : end] -> test
    """
    total = len(df)
    if total < 3:
        raise ValueError(f"Dataset has only {total} rows; requires at least 3 for train/val/test split.")

    n_train = max(1, int(total * train_ratio))
    n_val = max(1, int(total * val_ratio))
    n_test = total - (n_train + n_val)

    if n_test <= 0:
        # Fallback if rounding causes 0 test samples
        if n_val > 1:
            n_val -= 1
            n_test = 1
        elif n_train > 1:
            n_train -= 1
            n_test = 1

    train_df = df.iloc[:n_train].copy()
    val_df = df.iloc[n_train : n_train + n_val].copy()
    test_df = df.iloc[n_train + n_val :].copy()

    return train_df, val_df, test_df


def split_multi_cyclone_by_storm(
    df: pd.DataFrame,
    storm_col: str = "storm_id",
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
    seed: int = 42,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Storm-level split ensuring observations from the same cyclone never cross splits."""
    if storm_col not in df.columns:
        # Check alternative name columns
        for c in ["STORM_ID", "NAME", "storm_name", "sid"]:
            if c in df.columns:
                storm_col = c
                break
        else:
            raise KeyError(f"Storm grouping column '{storm_col}' not found in DataFrame.")

    unique_storms = df[storm_col].dropna().unique()
    if len(unique_storms) < 3:
        raise ValueError(
            f"Storm-level split requires at least 3 distinct storms, found {len(unique_storms)}. "
            f"Use 'contiguous_temporal' split for single-cyclone datasets."
        )

    rng = np.random.default_rng(seed)
    shuffled_storms = rng.permutation(unique_storms)

    n_storms = len(shuffled_storms)
    n_train_s = max(1, int(n_storms * train_ratio))
    n_val_s = max(1, int(n_storms * val_ratio))

    train_storms = set(shuffled_storms[:n_train_s])
    val_storms = set(shuffled_storms[n_train_s : n_train_s + n_val_s])
    test_storms = set(shuffled_storms[n_train_s + n_val_s :])

    train_df = df[df[storm_col].isin(train_storms)].copy()
    val_df = df[df[storm_col].isin(val_storms)].copy()
    test_df = df[df[storm_col].isin(test_storms)].copy()

    return train_df, val_df, test_df


def build_dataloaders(
    csv_path: Union[str, Path, pd.DataFrame],
    batch_size: int = 4,
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
    split_strategy: str = "contiguous_temporal",
    normalize: bool = True,
    shuffle_train: bool = True,
    seed: int = 42,
) -> Tuple[DataLoader, DataLoader, DataLoader, Dict[str, Any], Dict[str, Any]]:
    """Build train, validation, and test DataLoaders from cyclone track data.

    Normalization statistics are calculated strictly from the **training split only**
    and applied unchanged to validation and test data.

    Returns
    -------
    train_loader, val_loader, test_loader, norm_stats, split_info
    """
    if isinstance(csv_path, (str, Path)):
        path = Path(csv_path)
        if not path.exists():
            raise FileNotFoundError(f"Track data not found at: {path.resolve()}")
        df = pd.read_csv(path)
    elif isinstance(csv_path, pd.DataFrame):
        df = csv_path.copy()
    else:
        raise TypeError("csv_path must be a file path or pandas DataFrame.")

    # Resolve column names
    lat_col = next((c for c in ["lat", "latitude", "LAT", "USA_LAT"] if c in df.columns), None)
    lon_col = next((c for c in ["lon", "longitude", "LON", "USA_LON"] if c in df.columns), None)
    wind_col = next((c for c in ["wind", "vmax", "WIND", "WMO_WIND", "USA_WIND"] if c in df.columns), None)

    if not lat_col or not lon_col or not wind_col:
        raise ValueError(
            f"Missing required coordinate/wind columns in dataset. Available: {list(df.columns)}"
        )

    # 1. Perform dataset splitting
    if split_strategy == "storm_level":
        train_df, val_df, test_df = split_multi_cyclone_by_storm(
            df, train_ratio=train_ratio, val_ratio=val_ratio, test_ratio=test_ratio, seed=seed
        )
    elif split_strategy == "contiguous_temporal":
        train_df, val_df, test_df = split_single_cyclone_contiguous(
            df, train_ratio=train_ratio, val_ratio=val_ratio, test_ratio=test_ratio
        )
    else:
        raise ValueError(f"Unknown split_strategy '{split_strategy}'. Choose 'contiguous_temporal' or 'storm_level'.")

    # 2. Extract feature arrays
    train_feat = train_df[[lat_col, lon_col]].values.astype(np.float32)
    val_feat = val_df[[lat_col, lon_col]].values.astype(np.float32)
    test_feat = test_df[[lat_col, lon_col]].values.astype(np.float32)

    train_tgt = train_df[[wind_col]].values.astype(np.float32)
    val_tgt = val_df[[wind_col]].values.astype(np.float32)
    test_tgt = test_df[[wind_col]].values.astype(np.float32)

    # 3. Train-only normalization
    norm_stats: Dict[str, Any] = {
        "feature_mean": None,
        "feature_std": None,
        "target_mean": None,
        "target_std": None,
    }

    if normalize:
        f_mean = train_feat.mean(axis=0)
        f_std = train_feat.std(axis=0)
        f_std[f_std == 0] = 1.0

        t_mean = train_tgt.mean(axis=0)
        t_std = train_tgt.std(axis=0)
        t_std[t_std == 0] = 1.0

        train_feat = (train_feat - f_mean) / f_std
        val_feat = (val_feat - f_mean) / f_std
        test_feat = (test_feat - f_mean) / f_std

        train_tgt = (train_tgt - t_mean) / t_std
        val_tgt = (val_tgt - t_mean) / t_std
        test_tgt = (test_tgt - t_mean) / t_std

        norm_stats = {
            "feature_mean": f_mean.tolist(),
            "feature_std": f_std.tolist(),
            "target_mean": t_mean.tolist(),
            "target_std": t_std.tolist(),
        }

    # 4. Build Datasets & DataLoaders
    train_ds = CycloneTrackDataset(train_feat, train_tgt)
    val_ds = CycloneTrackDataset(val_feat, val_tgt)
    test_ds = CycloneTrackDataset(test_feat, test_tgt)

    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=shuffle_train)
    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False)
    test_loader = DataLoader(test_ds, batch_size=batch_size, shuffle=False)

    split_info = {
        "total_samples": len(df),
        "train_samples": len(train_ds),
        "val_samples": len(val_ds),
        "test_samples": len(test_ds),
        "split_strategy": split_strategy,
        "normalized": normalize,
    }

    return train_loader, val_loader, test_loader, norm_stats, split_info
