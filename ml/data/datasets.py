"""IBTrACS cyclone track dataset for PyTorch.

Expects a CSV file with columns: lat, lon, wind (maximum sustained wind in knots).
Each row is one 6-hourly observation along a cyclone track.

Task: row-wise regression — (lat, lon) → wind.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader, Dataset


class CycloneTrackDataset(Dataset):
    """Row-wise regression dataset: (lat, lon) → wind.

    Parameters
    ----------
    features : np.ndarray
        Array of shape ``(N, 2)`` — latitude and longitude.
    targets : np.ndarray
        Array of shape ``(N, 1)`` — maximum sustained wind speed.
    """

    def __init__(self, features: np.ndarray, targets: np.ndarray) -> None:
        self.features = torch.tensor(features, dtype=torch.float32)
        self.targets = torch.tensor(targets, dtype=torch.float32)

    def __len__(self) -> int:
        return len(self.features)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, torch.Tensor]:
        return self.features[idx], self.targets[idx]


def build_dataloaders(
    csv_path: str | Path,
    batch_size: int = 4,
    train_ratio: float = 0.8,
    normalize: bool = True,
    shuffle_train: bool = True,
) -> Tuple[DataLoader, DataLoader, Dict[str, np.ndarray | None]]:
    """Build train/val DataLoaders from a cyclone track CSV.

    Uses a **contiguous temporal split** (first ``train_ratio`` rows for
    training, remainder for validation) to respect temporal ordering.

    Normalization statistics are computed from the **training split only**
    and applied to both splits to prevent data leakage.

    Returns
    -------
    train_loader, val_loader, norm_stats
        ``norm_stats`` is a dict with keys ``feature_mean``, ``feature_std``,
        ``target_mean``, ``target_std`` (None if normalize=False).
    """
    df = pd.read_csv(csv_path)

    required = {"lat", "lon", "wind"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"CSV missing required columns: {missing}")

    features = df[["lat", "lon"]].values.astype(np.float32)
    targets = df[["wind"]].values.astype(np.float32)

    # Contiguous temporal split.
    n_train = int(len(features) * train_ratio)
    if n_train == 0 or n_train == len(features):
        raise ValueError(
            f"Split produces empty set: {len(features)} rows, "
            f"train_ratio={train_ratio} → n_train={n_train}"
        )

    train_features, val_features = features[:n_train], features[n_train:]
    train_targets, val_targets = targets[:n_train], targets[n_train:]

    norm_stats: Dict[str, np.ndarray | None] = {
        "feature_mean": None,
        "feature_std": None,
        "target_mean": None,
        "target_std": None,
    }

    if normalize:
        f_mean = train_features.mean(axis=0)
        f_std = train_features.std(axis=0)
        f_std[f_std == 0] = 1.0

        t_mean = train_targets.mean(axis=0)
        t_std = train_targets.std(axis=0)
        t_std[t_std == 0] = 1.0

        train_features = (train_features - f_mean) / f_std
        val_features = (val_features - f_mean) / f_std
        train_targets = (train_targets - t_mean) / t_std
        val_targets = (val_targets - t_mean) / t_std

        norm_stats = {
            "feature_mean": f_mean,
            "feature_std": f_std,
            "target_mean": t_mean,
            "target_std": t_std,
        }

    train_set = CycloneTrackDataset(train_features, train_targets)
    val_set = CycloneTrackDataset(val_features, val_targets)

    train_loader = DataLoader(train_set, batch_size=batch_size, shuffle=shuffle_train)
    val_loader = DataLoader(val_set, batch_size=batch_size, shuffle=False)

    return train_loader, val_loader, norm_stats
