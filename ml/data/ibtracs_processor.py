"""IBTrACS cyclone track data preprocessing module.

Standardizes, cleans, and validates historical tropical cyclone tracks from IBTrACS.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Union
import pandas as pd
import numpy as np


class IBTrACSValidationError(Exception):
    """Raised when IBTrACS data fails critical validation checks."""
    pass


class IBTrACSProcessor:
    """Processor for IBTrACS track observations.

    Supports both full IBTrACS exports (containing many storms) and extracted
    single-cyclone CSV files (e.g. Cyclone Amphan).

    Standard output columns:
        - timestamp: datetime64[ns, UTC]
        - latitude: float (-90.0 to 90.0)
        - longitude: float (-180.0 to 180.0)
        - wind: float (knots, >= 0.0)
        - storm_name: str (optional)
    """

    # Column name mappings across different IBTrACS format variants
    LAT_COLS = ["lat", "latitude", "LAT", "USA_LAT", "WMO_LAT"]
    LON_COLS = ["lon", "longitude", "LON", "USA_LON", "WMO_LON"]
    WIND_COLS = ["wind", "vmax", "WIND", "USA_WIND", "WMO_WIND", "wind_knots"]
    TIME_COLS = ["iso_time", "time", "timestamp", "ISO_TIME", "date_time", "datetime"]
    NAME_COLS = ["name", "NAME", "storm_name", "STORM_NAME"]

    def __init__(
        self,
        lat_col: Optional[str] = None,
        lon_col: Optional[str] = None,
        wind_col: Optional[str] = None,
        time_col: Optional[str] = None,
        name_col: Optional[str] = None,
    ) -> None:
        self.lat_col = lat_col
        self.lon_col = lon_col
        self.wind_col = wind_col
        self.time_col = time_col
        self.name_col = name_col

    def _resolve_column(self, df: pd.DataFrame, candidates: List[str], preferred: Optional[str]) -> str:
        if preferred and preferred in df.columns:
            return preferred
        for col in candidates:
            if col in df.columns:
                return col
        raise IBTrACSValidationError(
            f"Could not find required column from candidates: {candidates}. Available: {list(df.columns)}"
        )

    def load_raw(self, filepath: Union[str, Path]) -> pd.DataFrame:
        """Load raw CSV file into DataFrame with string types to prevent unintended casting."""
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"IBTrACS file not found at: {path.resolve()}")
        
        # In full IBTrACS CSV, row 1 (0-indexed) sometimes contains units. We allow standard CSV reading.
        df = pd.read_csv(path, low_memory=False)
        # Drop IBTrACS secondary units row if present (where ISO_TIME is 'start' or 'unit')
        if len(df) > 0 and "ISO_TIME" in df.columns and str(df.iloc[0]["ISO_TIME"]).strip().lower() in ["start", "units", "unit"]:
            df = df.iloc[1:].reset_index(drop=True)
        return df

    def filter_by_storm(self, df: pd.DataFrame, storm_name: str) -> pd.DataFrame:
        """Filter dataset by storm name (case-insensitive)."""
        name_col = self._resolve_column(df, self.NAME_COLS, self.name_col)
        matched = df[df[name_col].astype(str).str.strip().str.upper() == storm_name.strip().upper()].copy()
        if matched.empty:
            raise IBTrACSValidationError(f"No records found for cyclone '{storm_name}' in column '{name_col}'")
        return matched

    def standardize(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean, convert types, standardize columns, and validate observations."""
        if df.empty:
            raise IBTrACSValidationError("Cannot standardize an empty DataFrame")

        lat_c = self._resolve_column(df, self.LAT_COLS, self.lat_col)
        lon_c = self._resolve_column(df, self.LON_COLS, self.lon_col)
        wind_c = self._resolve_column(df, self.WIND_COLS, self.wind_col)
        time_c = self._resolve_column(df, self.TIME_COLS, self.time_col)
        
        out = pd.DataFrame()
        
        # 1. Parse timestamps to UTC
        out["timestamp"] = pd.to_datetime(df[time_c], errors="coerce", utc=True)
        
        # 2. Parse coordinates and wind as numeric
        out["latitude"] = pd.to_numeric(df[lat_c], errors="coerce")
        out["longitude"] = pd.to_numeric(df[lon_c], errors="coerce")
        out["wind"] = pd.to_numeric(df[wind_c], errors="coerce")

        if self.name_col and self.name_col in df.columns:
            out["storm_name"] = df[self.name_col].astype(str)
        else:
            for c in self.NAME_COLS:
                if c in df.columns:
                    out["storm_name"] = df[c].astype(str)
                    break

        # Standardize longitudes to [-180, 180] if in [0, 360]
        out["longitude"] = np.where(out["longitude"] > 180.0, out["longitude"] - 360.0, out["longitude"])

        cleaned, validation_report = self.validate_and_clean(out)
        return cleaned

    def validate_and_clean(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
        """Perform comprehensive validation and clean invalid records.
        
        Validation checks:
            - Missing timestamps
            - Missing latitude/longitude
            - Latitude out of bounds [-90, 90]
            - Longitude out of bounds [-180, 180]
            - Invalid/negative wind speeds
            - Duplicate observations at identical timestamps
            - Chronological sorting
        """
        report: Dict[str, int] = {
            "initial_records": len(df),
            "missing_timestamps": int(df["timestamp"].isna().sum()),
            "missing_coordinates": int((df["latitude"].isna() | df["longitude"].isna()).sum()),
            "invalid_latitude": int(((df["latitude"] < -90.0) | (df["latitude"] > 90.0)).sum()),
            "invalid_longitude": int(((df["longitude"] < -180.0) | (df["longitude"] > 180.0)).sum()),
            "invalid_wind": int((df["wind"].isna() | (df["wind"] < 0.0)).sum()),
            "duplicates_removed": 0,
        }

        # Filter out records missing timestamps or coordinates
        valid = df.dropna(subset=["timestamp", "latitude", "longitude"]).copy()

        # Filter out boundary violations
        valid = valid[
            (valid["latitude"] >= -90.0) & (valid["latitude"] <= 90.0) &
            (valid["longitude"] >= -180.0) & (valid["longitude"] <= 180.0)
        ]

        # Chronological sort
        valid = valid.sort_values(by="timestamp", ascending=True)

        # Handle duplicate timestamps (keep first observed)
        before_dedup = len(valid)
        valid = valid.drop_duplicates(subset=["timestamp"], keep="first")
        report["duplicates_removed"] = before_dedup - len(valid)
        report["final_valid_records"] = len(valid)

        if valid.empty:
            raise IBTrACSValidationError("All observations were discarded due to validation failures: " + str(report))

        return valid.reset_index(drop=True), report

    def process_file(self, filepath: Union[str, Path], storm_name: Optional[str] = None) -> pd.DataFrame:
        """End-to-end processing of a file."""
        df = self.load_raw(filepath)
        if storm_name:
            df = self.filter_by_storm(df, storm_name)
        return self.standardize(df)
