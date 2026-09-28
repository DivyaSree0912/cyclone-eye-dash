"""Generalized IBTrACS North Indian Ocean dataset loader and storm representation.

This module provides a reusable, storm-agnostic representation and data loader
for the official IBTrACS archive (ibtracs.NI.list.v04r01.csv).

Key Capabilities:
    1. Reusable `StormMetadata` capturing identity, lifetime, observations, and wind metrics.
    2. Explicit wind-source fallback policy (WMO_WIND preferred, USA_WIND fallback)
       with mandatory provenance tracking (`wind_source` column: "WMO", "USA", or None).
    3. Chronological sorting and UTC timezone enforcement on all track points.
    4. Storm filtering by season, wind availability, naming, and geographic bounds.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd


# ─────────────────────────────────────────────────────────────────────────────
# Enums and Dataclasses
# ─────────────────────────────────────────────────────────────────────────────

class WindSource(str, Enum):
    """Provenance indicator for track wind intensity."""
    WMO = "WMO"       # World Meteorological Organization / Regional Specialised Meteorological Centre (RSMC New Delhi)
    USA = "USA"       # Joint Typhoon Warning Center (JTWC, USA)
    NONE = "NONE"     # Neither agency reported valid wind


class WindSourcePolicy(str, Enum):
    """Resolution policy when reconciling multi-agency wind observations."""
    WMO_FIRST = "wmo_first"    # Prefer WMO_WIND; fallback to USA_WIND if missing/zero
    USA_FIRST = "usa_first"    # Prefer USA_WIND; fallback to WMO_WIND if missing/zero
    WMO_ONLY = "wmo_only"      # Strictly use WMO_WIND; discard USA_WIND
    USA_ONLY = "usa_only"      # Strictly use USA_WIND; discard WMO_WIND


@dataclass(frozen=True)
class StormMetadata:
    """Reusable, storm-agnostic metadata representing a tropical cyclone."""
    storm_id: str                          # IBTrACS unique SID (e.g., "2020136N10088")
    storm_name: Optional[str]              # Clean uppercase name or None (if NOT_NAMED / UNNAMED)
    basin: str                             # Basin code (e.g., "NI")
    subbasin: Optional[str]                # Subbasin code (e.g., "BB" = Bay of Bengal, "AS" = Arabian Sea)
    season: int                            # Cyclone season / calendar year
    start_time: datetime                   # First observation timestamp (UTC)
    end_time: datetime                     # Final observation timestamp (UTC)
    num_observations: int                  # Total track points in IBTrACS
    num_wind_observations: int             # Points with at least one valid wind value (> 0)
    max_wind_kts: Optional[float]          # Maximum observed wind in knots
    min_pressure_hpa: Optional[float]      # Minimum observed central pressure in hPa
    has_wmo_wind: bool                     # True if WMO_WIND > 0 is present for >= 1 observation
    has_usa_wind: bool                     # True if USA_WIND > 0 is present for >= 1 observation

    @property
    def duration_hours(self) -> float:
        """Total storm duration in hours from first to last observation."""
        return (self.end_time - self.start_time).total_seconds() / 3600.0

    @property
    def is_named(self) -> bool:
        """True if the storm was officially named by an RSMC or TCWC."""
        return bool(self.storm_name and self.storm_name not in ("NOT_NAMED", "UNNAMED"))

    def to_dict(self) -> Dict[str, Any]:
        """Convert metadata to dictionary with ISO-formatted datetime strings."""
        return {
            "storm_id": self.storm_id,
            "storm_name": self.storm_name,
            "basin": self.basin,
            "subbasin": self.subbasin,
            "season": self.season,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat(),
            "duration_hours": round(self.duration_hours, 2),
            "num_observations": self.num_observations,
            "num_wind_observations": self.num_wind_observations,
            "max_wind_kts": self.max_wind_kts,
            "min_pressure_hpa": self.min_pressure_hpa,
            "has_wmo_wind": self.has_wmo_wind,
            "has_usa_wind": self.has_usa_wind,
            "is_named": self.is_named,
        }


# ─────────────────────────────────────────────────────────────────────────────
# Reusable IBTrACS Reader
# ─────────────────────────────────────────────────────────────────────────────

class IBTrACSReader:
    """Reader and parser for official IBTrACS CSV archive files.
    
    Adheres strictly to the wind-source provenance policy:
    WMO_WIND and USA_WIND are tracked with explicit provenance.
    """

    DEFAULT_CSV_PATH = Path("data/raw/ibtracs/ibtracs.NI.list.v04r01.csv")

    def __init__(self, csv_path: Optional[Union[str, Path]] = None) -> None:
        self.csv_path = Path(csv_path) if csv_path else self.DEFAULT_CSV_PATH
        self._df: Optional[pd.DataFrame] = None
        self._storm_cache: Dict[str, StormMetadata] = {}

    def load(self) -> pd.DataFrame:
        """Load and parse the IBTrACS CSV file if not already loaded.
        
        Row 1 (second line) of official IBTrACS contains unit descriptions and is skipped.
        """
        if self._df is not None:
            return self._df

        if not self.csv_path.exists():
            raise FileNotFoundError(f"IBTrACS file not found at: {self.csv_path.resolve()}")

        # Read CSV skipping units row (index 1)
        raw_df = pd.read_csv(self.csv_path, skiprows=[1], low_memory=False)

        # Standardize core column types
        raw_df["SID"] = raw_df["SID"].astype(str).str.strip()
        raw_df["NAME"] = raw_df["NAME"].astype(str).str.strip().str.upper()
        raw_df["BASIN"] = raw_df["BASIN"].astype(str).str.strip()
        if "SUBBASIN" in raw_df.columns:
            raw_df["SUBBASIN"] = raw_df["SUBBASIN"].astype(str).str.strip()

        # Parse season
        raw_df["SEASON"] = pd.to_numeric(raw_df["SEASON"], errors="coerce").fillna(0).astype(int)

        # Parse timestamps as timezone-aware UTC
        raw_df["timestamp"] = pd.to_datetime(raw_df["ISO_TIME"], utc=True, errors="coerce")

        # Parse numeric spatial & weather columns
        for col in ["LAT", "LON", "WMO_WIND", "USA_WIND", "WMO_PRES", "USA_PRES", "DIST2LAND"]:
            if col in raw_df.columns:
                raw_df[col] = pd.to_numeric(raw_df[col], errors="coerce")

        # Rename coordinate columns for standard access
        raw_df = raw_df.rename(columns={"LAT": "lat", "LON": "lon"})

        # Retain only rows with valid coordinate & timestamp
        valid_mask = raw_df["timestamp"].notna() & raw_df["lat"].notna() & raw_df["lon"].notna()
        self._df = raw_df[valid_mask].copy()

        return self._df

    def list_storm_ids(
        self,
        season_min: Optional[int] = None,
        season_max: Optional[int] = None,
        min_observations: int = 1,
    ) -> List[str]:
        """List distinct storm SIDs matching season and observation constraints."""
        df = self.load()
        if season_min is not None:
            df = df[df["SEASON"] >= season_min]
        if season_max is not None:
            df = df[df["SEASON"] <= season_max]

        counts = df["SID"].value_counts()
        eligible = counts[counts >= min_observations].index.tolist()
        return eligible

    def get_storm_metadata(self, storm_id: str) -> Optional[StormMetadata]:
        """Extract comprehensive StormMetadata for a specific storm SID."""
        storm_id = storm_id.strip()
        if storm_id in self._storm_cache:
            return self._storm_cache[storm_id]

        df = self.load()
        storm_df = df[df["SID"] == storm_id]
        if storm_df.empty:
            return None

        # Determine clean storm name
        raw_name = storm_df["NAME"].iloc[0] if "NAME" in storm_df.columns else ""
        clean_name: Optional[str] = None
        if raw_name and raw_name not in ("NOT_NAMED", "UNNAMED", "nan", "None"):
            clean_name = raw_name

        basin = storm_df["BASIN"].iloc[0] if "BASIN" in storm_df.columns else "NI"
        subbasin: Optional[str] = None
        if "SUBBASIN" in storm_df.columns:
            raw_sub = storm_df["SUBBASIN"].dropna().unique()
            if len(raw_sub) > 0 and raw_sub[0] not in ("nan", "None", ""):
                subbasin = raw_sub[0]

        season = int(storm_df["SEASON"].iloc[0])
        sorted_times = storm_df["timestamp"].sort_values()
        start_time = sorted_times.iloc[0].to_pydatetime()
        end_time = sorted_times.iloc[-1].to_pydatetime()
        num_obs = len(storm_df)

        # Check wind availability
        wmo_winds = storm_df["WMO_WIND"].dropna()
        usa_winds = storm_df["USA_WIND"].dropna()

        valid_wmo = wmo_winds[wmo_winds > 0]
        valid_usa = usa_winds[usa_winds > 0]

        has_wmo = len(valid_wmo) > 0
        has_usa = len(valid_usa) > 0

        # Number of points with either WMO or USA valid wind
        combined_valid = (
            (storm_df["WMO_WIND"].notna() & (storm_df["WMO_WIND"] > 0)) |
            (storm_df["USA_WIND"].notna() & (storm_df["USA_WIND"] > 0))
        )
        num_wind_obs = int(combined_valid.sum())

        # Max wind and min pressure across available agency reports
        all_winds = []
        if has_wmo:
            all_winds.append(valid_wmo.max())
        if has_usa:
            all_winds.append(valid_usa.max())
        max_wind = float(max(all_winds)) if all_winds else None

        pressures = []
        for p_col in ["WMO_PRES", "USA_PRES"]:
            if p_col in storm_df.columns:
                valid_p = storm_df[p_col].dropna()
                valid_p = valid_p[valid_p > 800]  # Standard physical filter
                if not valid_p.empty:
                    pressures.append(valid_p.min())
        min_pressure = float(min(pressures)) if pressures else None

        metadata = StormMetadata(
            storm_id=storm_id,
            storm_name=clean_name,
            basin=basin,
            subbasin=subbasin,
            season=season,
            start_time=start_time,
            end_time=end_time,
            num_observations=num_obs,
            num_wind_observations=num_wind_obs,
            max_wind_kts=max_wind,
            min_pressure_hpa=min_pressure,
            has_wmo_wind=has_wmo,
            has_usa_wind=has_usa,
        )
        self._storm_cache[storm_id] = metadata
        return metadata

    def get_storm_observations(
        self,
        storm_id: str,
        wind_policy: WindSourcePolicy = WindSourcePolicy.WMO_FIRST,
        require_valid_wind: bool = False,
    ) -> pd.DataFrame:
        """Extract clean track observations for a given storm under an explicit wind policy.
        
        Parameters
        ----------
        storm_id : str
            The IBTrACS SID (e.g. "2020136N10088").
        wind_policy : WindSourcePolicy, default WMO_FIRST
            How to resolve WMO vs USA wind observations.
            - WMO_FIRST: use WMO_WIND if > 0, else USA_WIND if > 0.
            - USA_FIRST: use USA_WIND if > 0, else WMO_WIND if > 0.
            - WMO_ONLY: use only WMO_WIND (> 0).
            - USA_ONLY: use only USA_WIND (> 0).
        require_valid_wind : bool, default False
            If True, rows where resolved wind is missing or <= 0 are excluded.

        Returns
        -------
        pd.DataFrame
            Sorted chronologically with columns:
            `timestamp`, `lat`, `lon`, `wind_kts`, `wind_source`,
            `storm_id`, `storm_name`, `basin`, `subbasin`, `pressure_hpa`, `nature`.
        """
        df = self.load()
        storm_df = df[df["SID"] == storm_id.strip()].copy()
        if storm_df.empty:
            return pd.DataFrame(columns=[
                "timestamp", "lat", "lon", "wind_kts", "wind_source",
                "storm_id", "storm_name", "basin", "subbasin", "pressure_hpa", "nature"
            ])

        storm_df = storm_df.sort_values("timestamp").reset_index(drop=True)

        wmo_series = storm_df["WMO_WIND"] if "WMO_WIND" in storm_df.columns else pd.Series(np.nan, index=storm_df.index)
        usa_series = storm_df["USA_WIND"] if "USA_WIND" in storm_df.columns else pd.Series(np.nan, index=storm_df.index)

        wmo_valid = wmo_series.notna() & (wmo_series > 0)
        usa_valid = usa_series.notna() & (usa_series > 0)

        wind_kts = pd.Series(np.nan, index=storm_df.index, dtype=float)
        wind_source = pd.Series(None, index=storm_df.index, dtype=object)

        if wind_policy == WindSourcePolicy.WMO_FIRST:
            # 1. Primary: WMO
            wind_kts.loc[wmo_valid] = wmo_series[wmo_valid]
            wind_source.loc[wmo_valid] = WindSource.WMO.value
            # 2. Fallback: USA
            fallback_mask = ~wmo_valid & usa_valid
            wind_kts.loc[fallback_mask] = usa_series[fallback_mask]
            wind_source.loc[fallback_mask] = WindSource.USA.value

        elif wind_policy == WindSourcePolicy.USA_FIRST:
            wind_kts.loc[usa_valid] = usa_series[usa_valid]
            wind_source.loc[usa_valid] = WindSource.USA.value
            fallback_mask = ~usa_valid & wmo_valid
            wind_kts.loc[fallback_mask] = wmo_series[fallback_mask]
            wind_source.loc[fallback_mask] = WindSource.WMO.value

        elif wind_policy == WindSourcePolicy.WMO_ONLY:
            wind_kts.loc[wmo_valid] = wmo_series[wmo_valid]
            wind_source.loc[wmo_valid] = WindSource.WMO.value

        elif wind_policy == WindSourcePolicy.USA_ONLY:
            wind_kts.loc[usa_valid] = usa_series[usa_valid]
            wind_source.loc[usa_valid] = WindSource.USA.value

        # Fill pressure (prefer WMO_PRES, fallback to USA_PRES)
        pressure = pd.Series(np.nan, index=storm_df.index, dtype=float)
        if "WMO_PRES" in storm_df.columns:
            wmo_pres = storm_df["WMO_PRES"]
            p_valid = wmo_pres.notna() & (wmo_pres > 800)
            pressure.loc[p_valid] = wmo_pres[p_valid]
        if "USA_PRES" in storm_df.columns:
            usa_pres = storm_df["USA_PRES"]
            p_fallback = pressure.isna() & usa_pres.notna() & (usa_pres > 800)
            pressure.loc[p_fallback] = usa_pres[p_fallback]

        # Extract name and nature
        raw_name = storm_df["NAME"].iloc[0] if "NAME" in storm_df.columns else ""
        clean_name = raw_name if raw_name not in ("NOT_NAMED", "UNNAMED", "nan", "None", "") else None
        basin = storm_df["BASIN"].iloc[0] if "BASIN" in storm_df.columns else "NI"
        subbasin = storm_df["SUBBASIN"].iloc[0] if "SUBBASIN" in storm_df.columns else None
        nature = storm_df["NATURE"] if "NATURE" in storm_df.columns else pd.Series(None, index=storm_df.index)

        obs_df = pd.DataFrame({
            "timestamp": storm_df["timestamp"],
            "lat": storm_df["lat"],
            "lon": storm_df["lon"],
            "wind_kts": wind_kts,
            "wind_source": wind_source,
            "storm_id": storm_id,
            "storm_name": clean_name,
            "basin": basin,
            "subbasin": subbasin,
            "pressure_hpa": pressure,
            "nature": nature,
        })

        if require_valid_wind:
            obs_df = obs_df[obs_df["wind_kts"].notna() & (obs_df["wind_kts"] > 0)].reset_index(drop=True)

        return obs_df

    def get_all_storms_metadata(
        self,
        season_min: Optional[int] = None,
        season_max: Optional[int] = None,
    ) -> List[StormMetadata]:
        """Compile StormMetadata for all matching storms in the archive."""
        storm_ids = self.list_storm_ids(season_min=season_min, season_max=season_max)
        results: List[StormMetadata] = []
        for sid in storm_ids:
            meta = self.get_storm_metadata(sid)
            if meta is not None:
                results.append(meta)
        return results
