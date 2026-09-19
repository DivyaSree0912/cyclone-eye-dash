"""Multimodal Spatio-Temporal Alignment Pipeline for Cyclone Prediction.

Aligns IBTrACS cyclone observations with ERA5 environmental grids.
Includes extensibility hooks for INSAT-3D satellite imagery.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd

from ml.data.era5_processor import ERA5Processor, ERA5ValidationError


class TemporalMatchStrategy(str, Enum):
    """Rule used to match IBTrACS observation timestamps with ERA5 gridded times."""
    EXACT = "exact"
    NEAREST_WITHIN_THRESHOLD = "nearest_within_threshold"


class SpatialInterpolationStrategy(str, Enum):
    """Method used to extract ERA5 grid values at cyclone center coordinates."""
    NEAREST = "nearest"
    BILINEAR = "linear"


@dataclass
class AlignedCycloneSample:
    """Model-ready aligned multimodal cyclone sample.

    Attributes
    ----------
    timestamp : pd.Timestamp
        Observation timestamp in UTC.
    latitude : float
        Original cyclone center latitude (-90 to 90 degrees).
    longitude : float
        Original cyclone center longitude (-180 to 180 degrees).
    wind : float
        Maximum sustained wind in knots (from IBTrACS).
    era5_matched_time : pd.Timestamp
        Exact ERA5 time slice matched to this observation.
    time_diff_hours : float
        Absolute temporal difference (in hours) between observation and ERA5 slice.
    era5_features : Dict[str, float]
        Environmental variables extracted from ERA5 at (lat, lon).
    satellite_features : Optional[Any]
        Extensibility hook for future INSAT-3D multi-channel satellite patches.
    metadata : Dict[str, Any]
        Additional context (e.g., storm name, validation flags).
    """

    timestamp: pd.Timestamp
    latitude: float
    longitude: float
    wind: float
    era5_matched_time: pd.Timestamp
    time_diff_hours: float
    era5_features: Dict[str, float] = field(default_factory=dict)
    satellite_features: Optional[Any] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Flatten sample to a single dictionary (suitable for DataFrame or ML tabular input)."""
        base = {
            "timestamp": self.timestamp.isoformat(),
            "latitude": self.latitude,
            "longitude": self.longitude,
            "wind": self.wind,
            "era5_matched_time": self.era5_matched_time.isoformat(),
            "time_diff_hours": self.time_diff_hours,
        }
        for k, v in self.era5_features.items():
            base[f"era5_{k}"] = v
        for k, v in self.metadata.items():
            base[f"meta_{k}"] = v
        return base


class DataAlignmentPipeline:
    """Orchestrates temporal and spatial alignment between cyclone tracks and gridded ERA5 data.

    Temporal Alignment:
        Each IBTrACS observation has an exact UTC timestamp. ERA5 time slices are typically hourly
        or 3-hourly or 6-hourly. The pipeline finds the nearest ERA5 time and validates that
        |t_obs - t_era5| <= max_time_diff_hours. Unmatched timestamps are dropped and recorded.

    Spatial Alignment:
        Preserves original cyclone coordinates (latitude, longitude). Samples ERA5 grid using
        specified spatial method (nearest grid cell or bilinear interpolation).
        Detects missing/NaN environmental values (e.g. SST unavailable on land).

    Satellite Extensibility:
        Provides an `attach_satellite_data` hook so INSAT-3D patches can be added in Phase 9
        without modifying this core pipeline.
    """

    def __init__(
        self,
        era5_processor: ERA5Processor,
        temporal_strategy: TemporalMatchStrategy = TemporalMatchStrategy.NEAREST_WITHIN_THRESHOLD,
        max_time_diff_hours: float = 3.0,
        spatial_strategy: SpatialInterpolationStrategy = SpatialInterpolationStrategy.NEAREST,
        variables_to_extract: Optional[List[str]] = None,
        drop_nan_environmental: bool = True,
    ) -> None:
        self.era5 = era5_processor
        self.temporal_strategy = temporal_strategy
        self.max_time_diff_hours = max_time_diff_hours
        self.spatial_strategy = spatial_strategy
        self.variables_to_extract = variables_to_extract
        self.drop_nan_environmental = drop_nan_environmental

        # Cache available ERA5 times as normalized pandas Timestamps in UTC
        raw_era5_times = self.era5.dataset["time"].values
        self._era5_timestamps = pd.to_datetime(raw_era5_times, utc=True)

    def _match_time(self, obs_time: pd.Timestamp) -> Tuple[pd.Timestamp, float]:
        """Find the matching ERA5 timestamp and time delta in hours."""
        if obs_time.tzinfo is None:
            obs_time = obs_time.tz_localize("UTC")
        else:
            obs_time = obs_time.tz_convert("UTC")

        diffs = np.abs((self._era5_timestamps - obs_time).total_seconds()) / 3600.0
        min_idx = int(np.argmin(diffs))
        min_diff = float(diffs[min_idx])
        matched_time = self._era5_timestamps[min_idx]

        if self.temporal_strategy == TemporalMatchStrategy.EXACT and min_diff > 1e-4:
            raise ValueError(f"No exact ERA5 timestamp found for {obs_time}. Nearest is {matched_time} (diff {min_diff:.2f}h)")

        if min_diff > self.max_time_diff_hours:
            raise ValueError(
                f"Nearest ERA5 time for {obs_time} is {matched_time}, differing by {min_diff:.2f}h "
                f"which exceeds allowable threshold of {self.max_time_diff_hours}h"
            )

        return matched_time, min_diff

    def align(self, track_df: pd.DataFrame) -> Tuple[List[AlignedCycloneSample], Dict[str, Any]]:
        """Align standardized track DataFrame with ERA5 data.

        Parameters
        ----------
        track_df : pd.DataFrame
            Standardized DataFrame with columns: timestamp, latitude, longitude, wind.

        Returns
        -------
        aligned_samples : List[AlignedCycloneSample]
            List of validated, aligned samples.
        summary : Dict[str, Any]
            Audit summary of alignment results and dropped points.
        """
        required_cols = {"timestamp", "latitude", "longitude", "wind"}
        if not required_cols.issubset(track_df.columns):
            raise ValueError(f"track_df missing required columns: {required_cols - set(track_df.columns)}")

        aligned_samples: List[AlignedCycloneSample] = []
        dropped_records: List[Dict[str, Any]] = []

        for idx, row in track_df.iterrows():
            obs_time = row["timestamp"]
            lat = float(row["latitude"])
            lon = float(row["longitude"])
            wind = float(row["wind"])

            # 1. Temporal Matching
            try:
                matched_time, time_diff = self._match_time(obs_time)
            except ValueError as e:
                dropped_records.append({
                    "index": idx,
                    "timestamp": str(obs_time),
                    "reason": f"Temporal alignment failed: {str(e)}",
                })
                continue

            # 2. Spatial Alignment & Environmental Extraction
            try:
                env_vals = self.era5.extract_point(
                    timestamp=matched_time,
                    latitude=lat,
                    longitude=lon,
                    variables=self.variables_to_extract,
                    method=self.spatial_strategy.value,
                )
            except (ERA5ValidationError, KeyError) as e:
                dropped_records.append({
                    "index": idx,
                    "timestamp": str(obs_time),
                    "coordinates": (lat, lon),
                    "reason": f"Spatial alignment failed: {str(e)}",
                })
                continue

            # 3. Check for NaN in environmental values
            has_nan = any(np.isnan(v) for v in env_vals.values())
            if has_nan and self.drop_nan_environmental:
                dropped_records.append({
                    "index": idx,
                    "timestamp": str(obs_time),
                    "coordinates": (lat, lon),
                    "reason": f"ERA5 variable contains NaN: {env_vals}",
                })
                continue

            sample = AlignedCycloneSample(
                timestamp=obs_time,
                latitude=lat,
                longitude=lon,
                wind=wind,
                era5_matched_time=matched_time,
                time_diff_hours=time_diff,
                era5_features=env_vals,
                metadata={"storm_name": row.get("storm_name", "UNKNOWN"), "original_row_index": idx},
            )
            aligned_samples.append(sample)

        summary = {
            "total_track_points": len(track_df),
            "successfully_aligned": len(aligned_samples),
            "dropped_points": len(dropped_records),
            "drop_details": dropped_records,
            "temporal_strategy": self.temporal_strategy.value,
            "spatial_strategy": self.spatial_strategy.value,
            "max_time_diff_hours": self.max_time_diff_hours,
            "era5_variables_extracted": self.variables_to_extract or self.era5.available_variables,
        }

        return aligned_samples, summary

    def attach_satellite_data(
        self,
        samples: List[AlignedCycloneSample],
        satellite_loader_fn: Any,
    ) -> List[AlignedCycloneSample]:
        """Hook for INSAT-3D integration in Phase 9.

        Parameters
        ----------
        samples : List[AlignedCycloneSample]
            List of aligned track-ERA5 samples.
        satellite_loader_fn : Callable[[Timestamp, float, float], Any]
            Function that loads satellite imagery tensor for given (time, lat, lon).
        """
        for s in samples:
            s.satellite_features = satellite_loader_fn(s.timestamp, s.latitude, s.longitude)
        return samples
