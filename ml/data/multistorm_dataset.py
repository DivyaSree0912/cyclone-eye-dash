"""Multi-storm dataset abstraction and leakage-safe storm-level splitting.

WARNING — DATA REALITY & DESIGN:
    Currently, Cyclone Amphan (SID: 2020136N10088) is the ONLY storm in the repository
    with verified full multimodal data (IBTrACS + ERA5 + INSAT-3D).
    This module provides the generalized multi-storm abstraction capable of ingesting
    arbitrary storms (Storm A, Storm B, Storm C, ...) as additional data is acquired.

    Anti-Leakage Guarantees:
    1. Cross-storm leakage prevention: The same storm SID MUST NEVER appear in
       both train and test sets (`assert train_storms.isdisjoint(test_storms)`).
    2. Chronological ordering: Observations within each storm are strictly sorted
       by timestamp ascending.
    3. Causal normalization: Feature normalizers are fitted exclusively on the
       training split and then applied out-of-sample to validation and test splits.
"""

from __future__ import annotations

import math
import warnings
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple, Union

import numpy as np
import pandas as pd
import torch
from torch.utils.data import Dataset

from ml.data.insat3d_geo import (
    DEFAULT_PATCH_HALF_SIZE,
    extract_patch,
    is_inside_insat3d,
    lonlat_to_pixel,
)
from ml.data.insat3d_processor import INSAT3DProcessor

# ─── Feature Column Definitions ──────────────────────────────────────────────
SAT_CHANNELS = ["VIS", "SWIR", "MIR", "TIR1", "TIR2", "WV"]
ERA5_FEATURE_COLS = ["era5_u10", "era5_v10", "era5_t2m", "era5_d2m", "era5_msl", "era5_sst"]
TRACK_FEATURE_COLS = [
    "track_lat",
    "track_lon",
    "track_wind_kts",
    "track_prev_lat",
    "track_prev_lon",
    "track_prev_wind_kts",
    "track_delta_lat",
    "track_delta_lon",
    "track_delta_wind_kts",
    "track_delta_hours",
]
CORE_TRACK_COLS = ["track_lat", "track_lon", "track_wind_kts"]


# ─────────────────────────────────────────────────────────────────────────────
# Normalizer (Fitted strictly on training split)
# ─────────────────────────────────────────────────────────────────────────────

class FeatureNormalizer:
    """Z-score normalizer fitted strictly on training data."""

    def __init__(self) -> None:
        self.means: Dict[str, float] = {}
        self.stds: Dict[str, float] = {}
        self.fitted: bool = False

    def fit(self, df: pd.DataFrame, columns: List[str]) -> FeatureNormalizer:
        """Compute mean and standard deviation from training rows only."""
        for col in columns:
            if col in df.columns:
                series = pd.to_numeric(df[col], errors="coerce").dropna()
                if len(series) > 1 and series.std() > 1e-8:
                    self.means[col] = float(series.mean())
                    self.stds[col] = float(series.std())
                else:
                    self.means[col] = float(series.mean()) if len(series) > 0 else 0.0
                    self.stds[col] = 1.0
            else:
                self.means[col] = 0.0
                self.stds[col] = 1.0
        self.fitted = True
        return self

    def transform(self, values: np.ndarray, columns: List[str]) -> np.ndarray:
        """Apply z-score normalization: (x - mean) / std."""
        if not self.fitted:
            return values
        out = values.copy().astype(np.float32)
        for i, col in enumerate(columns):
            m = self.means.get(col, 0.0)
            s = self.stds.get(col, 1.0)
            s = s if s > 1e-8 else 1.0
            mask = ~np.isnan(out[..., i])
            out[..., i] = np.where(mask, (out[..., i] - m) / s, 0.0)
        return out


# ─────────────────────────────────────────────────────────────────────────────
# Disjoint Splitting Structures & Functions
# ─────────────────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class StormSplitResult:
    """Result of partitioning storms into disjoint train, validation, and test subsets."""
    train_storms: List[str]
    val_storms: List[str]
    test_storms: List[str]
    train_indices: List[int]
    val_indices: List[int]
    test_indices: List[int]

    @property
    def num_train_storms(self) -> int:
        return len(self.train_storms)

    @property
    def num_val_storms(self) -> int:
        return len(self.val_storms)

    @property
    def num_test_storms(self) -> int:
        return len(self.test_storms)

    @property
    def is_disjoint(self) -> bool:
        """Assert zero overlap between train, validation, and test storm sets."""
        tr = set(self.train_storms)
        va = set(self.val_storms)
        te = set(self.test_storms)
        return tr.isdisjoint(va) and tr.isdisjoint(te) and va.isdisjoint(te)

    def summary(self) -> Dict[str, Any]:
        return {
            "train_storms": self.train_storms,
            "val_storms": self.val_storms,
            "test_storms": self.test_storms,
            "train_samples": len(self.train_indices),
            "val_samples": len(self.val_indices),
            "test_samples": len(self.test_indices),
            "is_disjoint": self.is_disjoint,
        }


def split_storms_disjoint(
    data: Union[pd.DataFrame, "MultiStormDataset", Sequence[str]],
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
    seed: int = 42,
    shuffle: bool = True,
) -> StormSplitResult:
    """Partition unique storm IDs into strictly disjoint subsets with zero cross-storm leakage.

    Parameters
    ----------
    data : pd.DataFrame, MultiStormDataset, or sequence of storm IDs
        Input data containing storm identifiers.
    train_ratio : float
        Proportion of storms allocated to training.
    val_ratio : float
        Proportion of storms allocated to validation.
    test_ratio : float
        Proportion of storms allocated to testing.
    seed : int
        Random seed for reproducibility.
    shuffle : bool
        Whether to shuffle storm IDs before splitting.

    Returns
    -------
    StormSplitResult
        Dataclass containing storm partitions and corresponding sample row indices.
    """
    if not math.isclose(train_ratio + val_ratio + test_ratio, 1.0, rel_tol=1e-5):
        raise ValueError(
            f"Ratios must sum to 1.0; got train={train_ratio}, val={val_ratio}, test={test_ratio}"
        )

    # Extract storm ID series and index mapping
    df: Optional[pd.DataFrame] = None
    if isinstance(data, pd.DataFrame):
        df = data
        storm_series = df["storm_id"].astype(str)
        unique_storms = sorted(storm_series.unique().tolist())
    elif isinstance(data, MultiStormDataset):
        df = data.df
        storm_series = df["storm_id"].astype(str)
        unique_storms = sorted(data.storm_ids)
    elif isinstance(data, (list, tuple)):
        storm_series = pd.Series(data).astype(str)
        unique_storms = sorted(storm_series.unique().tolist())
    else:
        raise TypeError(f"Unsupported data type for split_storms_disjoint: {type(data)}")

    n_storms = len(unique_storms)
    if n_storms == 0:
        raise ValueError("Cannot split an empty set of storms.")

    if n_storms == 1:
        warnings.warn(
            f"Only 1 unique storm ({unique_storms[0]}) available in dataset. "
            "Storm-level disjoint splitting requires multiple storms. "
            "Allocating the single storm to TRAIN and leaving val/test empty.",
            UserWarning,
            stacklevel=2,
        )
        train_storms = unique_storms
        val_storms: List[str] = []
        test_storms: List[str] = []
    elif n_storms == 2:
        # With 2 storms, 1 train, 1 test
        train_storms = [unique_storms[0]]
        val_storms = []
        test_storms = [unique_storms[1]]
    else:
        # 3 or more storms: partition according to ratios
        storms_copy = list(unique_storms)
        if shuffle:
            rng = np.random.default_rng(seed)
            rng.shuffle(storms_copy)

        n_train = max(1, int(round(n_storms * train_ratio)))
        n_val = max(1, int(round(n_storms * val_ratio)))
        # Ensure at least 1 storm for test if >= 3 storms
        if n_train + n_val >= n_storms:
            n_train = max(1, n_storms - 2)
            n_val = 1
        n_test = n_storms - (n_train + n_val)
        if n_test < 1:
            n_test = 1
            if n_train > 1:
                n_train -= 1
            elif n_val > 1:
                n_val -= 1

        train_storms = storms_copy[:n_train]
        val_storms = storms_copy[n_train:n_train + n_val]
        test_storms = storms_copy[n_train + n_val:]

    # Enforce strict disjointness assertion
    train_set = set(train_storms)
    val_set = set(val_storms)
    test_set = set(test_storms)

    assert train_set.isdisjoint(val_set), f"Train and Val overlap: {train_set & val_set}"
    assert train_set.isdisjoint(test_set), f"Train and Test overlap: {train_set & test_set}"
    assert val_set.isdisjoint(test_set), f"Val and Test overlap: {val_set & test_set}"

    # Map storms to row indices if dataframe is available
    train_idx: List[int] = []
    val_idx: List[int] = []
    test_idx: List[int] = []

    if df is not None:
        train_idx = df.index[storm_series.isin(train_set)].tolist()
        val_idx = df.index[storm_series.isin(val_set)].tolist()
        test_idx = df.index[storm_series.isin(test_set)].tolist()

    return StormSplitResult(
        train_storms=train_storms,
        val_storms=val_storms,
        test_storms=test_storms,
        train_indices=train_idx,
        val_indices=val_idx,
        test_indices=test_idx,
    )


# ─────────────────────────────────────────────────────────────────────────────
# Multi-Storm Dataset Class
# ─────────────────────────────────────────────────────────────────────────────

class MultiStormDataset(Dataset):
    """PyTorch Dataset representing multi-modal observations from arbitrary cyclones.
    
    Supports:
    - Ingestion of multiple storm alignment manifests (CSV files)
    - Filtering by storm IDs (enabling strict zero-leakage splits)
    - Lazy loading of INSAT-3D satellite patches on __getitem__
    - Causal feature normalization fitted strictly on training data
    - Graceful handling of missing modalities across historical storms
    """

    def __init__(
        self,
        manifest_paths: Optional[Union[Path, str, Sequence[Union[Path, str]]]] = None,
        df: Optional[pd.DataFrame] = None,
        storm_ids: Optional[Sequence[str]] = None,
        insat_base_dir: Optional[Union[Path, str]] = None,
        normalizer: Optional[FeatureNormalizer] = None,
        fit_normalizer: bool = False,
        require_satellite: bool = False,
        require_environment: bool = False,
        track_cols: Optional[List[str]] = None,
        era5_cols: Optional[List[str]] = None,
        patch_half_size: int = DEFAULT_PATCH_HALF_SIZE,
    ) -> None:
        super().__init__()
        self.insat_base_dir = Path(insat_base_dir) if insat_base_dir else None
        self.patch_half_size = patch_half_size
        self.track_cols = track_cols or TRACK_FEATURE_COLS
        self.era5_cols = era5_cols or ERA5_FEATURE_COLS
        self.require_satellite = require_satellite
        self.require_environment = require_environment

        # 1. Load and merge manifest rows
        if df is not None:
            merged_df = df.copy()
        elif manifest_paths is not None:
            merged_df = self._load_manifests(manifest_paths)
        else:
            merged_df = pd.DataFrame(columns=["storm_id", "timestamp", "wind_kts_target"])

        # 2. Filter by storm_ids if specified
        if storm_ids is not None and not merged_df.empty:
            storm_set = set(str(s).strip() for s in storm_ids)
            merged_df = merged_df[merged_df["storm_id"].astype(str).isin(storm_set)].copy()

        # 3. Filter by required modalities if specified
        if require_satellite and not merged_df.empty:
            merged_df = merged_df[merged_df["insat_file"].notna() & (merged_df["insat_file"] != "")].copy()
        if require_environment and not merged_df.empty:
            merged_df = merged_df[merged_df["era5_valid_time"].notna() & (merged_df["era5_valid_time"] != "")].copy()

        # 4. Enforce chronological sort within each storm
        if not merged_df.empty:
            merged_df["timestamp_dt"] = pd.to_datetime(merged_df["timestamp"], utc=True, errors="coerce")
            merged_df = merged_df.sort_values(["storm_id", "timestamp_dt"]).reset_index(drop=True)

        self.df = merged_df
        self._storm_ids = sorted(self.df["storm_id"].astype(str).unique().tolist()) if not self.df.empty else []

        # 5. Normalizer handling
        self.normalizer = normalizer or FeatureNormalizer()
        if fit_normalizer and not self.df.empty:
            all_num_cols = [c for c in self.track_cols + self.era5_cols if c in self.df.columns]
            self.normalizer.fit(self.df, all_num_cols)

    @staticmethod
    def _load_manifests(manifest_paths: Union[Path, str, Sequence[Union[Path, str]]]) -> pd.DataFrame:
        """Load and concatenate one or more manifest CSV files."""
        if isinstance(manifest_paths, (str, Path)):
            p = Path(manifest_paths)
            if p.is_dir():
                paths = list(p.glob("*_alignment_manifest.csv"))
            else:
                paths = [p]
        else:
            paths = [Path(p) for p in manifest_paths]

        dfs: List[pd.DataFrame] = []
        for path in paths:
            if not path.exists():
                warnings.warn(f"Manifest file not found: {path}", UserWarning, stacklevel=2)
                continue
            if path.stat().st_size < 10:
                continue
            try:
                sub_df = pd.read_csv(path, low_memory=False)
                if not sub_df.empty:
                    dfs.append(sub_df)
            except Exception as e:
                warnings.warn(f"Failed to read manifest {path}: {e}", UserWarning, stacklevel=2)

        if not dfs:
            return pd.DataFrame()
        return pd.concat(dfs, ignore_index=True)

    @property
    def storm_ids(self) -> List[str]:
        """List of distinct storm SIDs represented in this dataset."""
        return self._storm_ids

    @property
    def num_storms(self) -> int:
        """Count of distinct storms."""
        return len(self._storm_ids)

    def __len__(self) -> int:
        return len(self.df)

    def get_storm_dataset(self, storm_id: str) -> MultiStormDataset:
        """Return a child dataset subset for a single storm."""
        sub_df = self.df[self.df["storm_id"].astype(str) == str(storm_id)].copy()
        return MultiStormDataset(
            df=sub_df,
            insat_base_dir=self.insat_base_dir,
            normalizer=self.normalizer,
            fit_normalizer=False,
            require_satellite=self.require_satellite,
            require_environment=self.require_environment,
            track_cols=self.track_cols,
            era5_cols=self.era5_cols,
            patch_half_size=self.patch_half_size,
        )

    def _extract_track_tensor(self, row: pd.Series) -> torch.Tensor:
        """Extract and normalize 1D track features."""
        vals: List[float] = []
        for col in self.track_cols:
            v = row.get(col, np.nan)
            vals.append(float(v) if pd.notna(v) else 0.0)
        arr = np.array(vals, dtype=np.float32)
        if self.normalizer.fitted:
            arr = self.normalizer.transform(arr, self.track_cols)
        return torch.from_numpy(arr)

    def _extract_era5_tensor(self, row: pd.Series) -> Optional[torch.Tensor]:
        """Extract and normalize 1D ERA5 atmospheric features."""
        if pd.isna(row.get("era5_valid_time")) or row.get("era5_valid_time") is None:
            return None

        vals: List[float] = []
        for col in self.era5_cols:
            v = row.get(col, np.nan)
            vals.append(float(v) if pd.notna(v) else 0.0)
        arr = np.array(vals, dtype=np.float32)
        if self.normalizer.fitted:
            arr = self.normalizer.transform(arr, self.era5_cols)
        return torch.from_numpy(arr)

    def _load_satellite_patch(self, row: pd.Series) -> Optional[torch.Tensor]:
        """Lazy load and extract INSAT-3D 6-channel satellite patch from HDF5."""
        filename = row.get("insat_file")
        if pd.isna(filename) or not filename or not self.insat_base_dir:
            return None

        storm_tag = str(row.get("storm_id", ""))
        storm_dir = self.insat_base_dir / storm_tag
        if not storm_dir.exists():
            # Try lowercase name or direct file inside insat_base_dir
            storm_dir = self.insat_base_dir

        h5_path = storm_dir / str(filename)
        if not h5_path.exists():
            candidates = list(self.insat_base_dir.rglob(str(filename)))
            if candidates:
                h5_path = candidates[0]
            else:
                return None

        lat = float(row["lat"])
        lon = float(row["lon"])
        from ml.data.multimodal_alignment import extract_satellite_features

        features, err = extract_satellite_features(h5_path, lat, lon, self.patch_half_size)
        if features is not None:
            # Replace fill / NaN with 0.0
            patch = np.nan_to_num(features.patch, nan=0.0, posinf=0.0, neginf=0.0)
            return torch.from_numpy(patch)
        elif err:
            warnings.warn(f"Satellite extraction note for {h5_path.name}: {err}", UserWarning, stacklevel=2)
            return None
        return None

    def __getitem__(self, idx: int) -> Dict[str, Any]:
        """Retrieve a single observation sample with all available modalities."""
        row = self.df.iloc[idx]

        storm_id = str(row.get("storm_id", ""))
        timestamp_str = str(row.get("timestamp", ""))
        target_wind = float(row.get("wind_kts_target", np.nan))

        track_tensor = self._extract_track_tensor(row)
        era5_tensor = self._extract_era5_tensor(row)
        sat_tensor = self._load_satellite_patch(row)

        return {
            "storm_id": storm_id,
            "timestamp": timestamp_str,
            "track": track_tensor,
            "environment": era5_tensor,
            "satellite": sat_tensor,
            "target": torch.tensor(target_wind, dtype=torch.float32),
            "has_environment": era5_tensor is not None,
            "has_satellite": sat_tensor is not None,
            "metadata": {
                "storm_id": storm_id,
                "lat": float(row.get("lat", np.nan)),
                "lon": float(row.get("lon", np.nan)),
                "wind_source": row.get("wind_source"),
                "inside_era5_coverage": bool(row.get("inside_era5_coverage", False)),
                "inside_insat_coverage": bool(row.get("inside_insat_coverage", False)),
                "era5_lag_hours": float(row.get("era5_lag_hours", np.nan)) if pd.notna(row.get("era5_lag_hours")) else None,
                "insat_time_diff_minutes": float(row.get("insat_time_diff_minutes", np.nan)) if pd.notna(row.get("insat_time_diff_minutes")) else None,
            },
        }
