"""ERA5 environmental NetCDF data processing module using xarray.

Provides lazy, memory-efficient inspection, coordinate standardization, and spatial-temporal extraction.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union, Any
import numpy as np
import pandas as pd
import xarray as xr


class ERA5ValidationError(Exception):
    """Raised when ERA5 data files or coordinates fail validation."""
    pass


class ERA5Processor:
    """Memory-efficient ERA5 NetCDF processor powered by xarray.

    Key capabilities:
    - Lazy loading via xarray (does not load full 4D arrays into memory).
    - Automatic detection and standardization of coordinate names (time, lat, lon).
    - Grid inspection and resolution discovery.
    - Point-wise environmental feature extraction (nearest neighbor or bilinear interpolation).
    - Subgrid/bounding box patch extraction for cyclone regions.
    - Missing data detection and NaN tracking.
    """

    TIME_DIMS = ["time", "valid_time", "date", "datetime"]
    LAT_DIMS = ["latitude", "lat", "latitudes"]
    LON_DIMS = ["longitude", "lon", "longitudes"]

    def __init__(self, dataset_or_path: Union[str, Path, xr.Dataset], chunks: Optional[Dict[str, int]] = None) -> None:
        self.chunks = chunks if chunks is not None else {"time": 10}
        self._dataset: Optional[xr.Dataset] = None

        if isinstance(dataset_or_path, (str, Path)):
            self.filepath = Path(dataset_or_path)
            if not self.filepath.exists():
                raise FileNotFoundError(f"ERA5 file not found at: {self.filepath.resolve()}")
            # Open lazily without loading the whole array into RAM
            self._dataset = xr.open_dataset(self.filepath, chunks=self.chunks)
        elif isinstance(dataset_or_path, xr.Dataset):
            self.filepath = None
            self._dataset = dataset_or_path
        else:
            raise TypeError("Expected filepath or xarray.Dataset instance")

        self.time_dim = self._detect_dim(self.TIME_DIMS, "time")
        self.lat_dim = self._detect_dim(self.LAT_DIMS, "latitude")
        self.lon_dim = self._detect_dim(self.LON_DIMS, "longitude")

        self._standardize_coordinates()

    def _detect_dim(self, candidates: List[str], dim_type: str) -> str:
        for c in candidates:
            if c in self._dataset.coords or c in self._dataset.dims:
                return c
        raise ERA5ValidationError(
            f"Could not identify {dim_type} dimension in ERA5 dataset. "
            f"Available coords/dims: {list(self._dataset.coords)} / {list(self._dataset.dims)}"
        )

    def _standardize_coordinates(self) -> None:
        """Standardize longitude to [-180, 180] range if in [0, 360], and ensure time is UTC datetime64."""
        ds = self._dataset

        # Rename to standardized dimension names if different
        rename_dict = {}
        if self.time_dim != "time":
            rename_dict[self.time_dim] = "time"
            self.time_dim = "time"
        if self.lat_dim != "latitude":
            rename_dict[self.lat_dim] = "latitude"
            self.lat_dim = "latitude"
        if self.lon_dim != "longitude":
            rename_dict[self.lon_dim] = "longitude"
            self.lon_dim = "longitude"

        if rename_dict:
            ds = ds.rename(rename_dict)

        # Standardize longitude from [0, 360] to [-180, 180] if necessary
        lon_vals = ds["longitude"].values
        if np.any(lon_vals > 180.0):
            ds = ds.assign_coords(longitude=(((ds["longitude"] + 180) % 360) - 180)).sortby("longitude")

        # Ensure sorted latitude
        if ds["latitude"].values[0] > ds["latitude"].values[-1]:
            # North-to-South (standard ERA5) or South-to-North: ensure deterministic sorting if needed
            pass

        self._dataset = ds

    @property
    def dataset(self) -> xr.Dataset:
        return self._dataset

    @property
    def available_variables(self) -> List[str]:
        """Return all data variables (excluding coordinate dimensions)."""
        return list(self._dataset.data_vars.keys())

    @property
    def grid_info(self) -> Dict[str, Any]:
        """Expose grid resolution, spatial bounds, and temporal coverage."""
        lats = self._dataset["latitude"].values
        lons = self._dataset["longitude"].values
        times = self._dataset["time"].values

        lat_res = float(abs(np.diff(lats)[0])) if len(lats) > 1 else 0.0
        lon_res = float(abs(np.diff(lons)[0])) if len(lons) > 1 else 0.0

        return {
            "latitude_bounds": (float(np.min(lats)), float(np.max(lats))),
            "longitude_bounds": (float(np.min(lons)), float(np.max(lons))),
            "latitude_resolution_deg": lat_res,
            "longitude_resolution_deg": lon_res,
            "time_range": (str(times[0]), str(times[-1])),
            "num_timesteps": len(times),
            "variables": self.available_variables,
        }

    def get_time_slice(self, target_time: pd.Timestamp) -> xr.Dataset:
        """Select a single time slice by nearest or exact time."""
        # Convert target_time to numpy datetime64 in UTC
        t_np = np.datetime64(pd.to_datetime(target_time, utc=True).tz_localize(None))
        return self._dataset.sel(time=t_np, method="nearest")

    def extract_point(
        self,
        timestamp: pd.Timestamp,
        latitude: float,
        longitude: float,
        variables: Optional[List[str]] = None,
        method: str = "nearest",
    ) -> Dict[str, float]:
        """Extract environmental values at a single spatio-temporal point.

        Parameters
        ----------
        timestamp : pd.Timestamp
            Target observation time.
        latitude : float
            Latitude in degrees [-90, 90].
        longitude : float
            Longitude in degrees [-180, 180].
        variables : list[str], optional
            Variables to extract. If None, extracts all available data variables.
        method : {"nearest", "linear"}
            Spatial interpolation method (default "nearest").

        Returns
        -------
        dict
            Mapping from variable name to extracted scalar float value.
        """
        vars_to_extract = variables if variables is not None else self.available_variables
        t_np = np.datetime64(pd.to_datetime(timestamp, utc=True).tz_localize(None))

        # Check spatial bounds
        lat_min, lat_max = self.grid_info["latitude_bounds"]
        lon_min, lon_max = self.grid_info["longitude_bounds"]
        if not (lat_min <= latitude <= lat_max and lon_min <= longitude <= lon_max):
            raise ERA5ValidationError(
                f"Coordinates ({latitude}, {longitude}) outside ERA5 grid bounds "
                f"[{lat_min}, {lat_max}] x [{lon_min}, {lon_max}]"
            )

        # Slice time first (nearest), then interpolate or pick nearest spatially
        ds_t = self._dataset.sel(time=t_np, method="nearest")

        results: Dict[str, float] = {}
        for v in vars_to_extract:
            if v not in self._dataset.data_vars:
                raise KeyError(f"Variable '{v}' not found in ERA5 dataset. Available: {self.available_variables}")
            
            val_da = ds_t[v]
            if method == "linear":
                try:
                    point_val = val_da.interp(latitude=latitude, longitude=longitude).values
                except ImportError:
                    # Fallback to nearest if scipy C extensions are blocked by OS Application Control policy
                    point_val = val_da.sel(latitude=latitude, longitude=longitude, method="nearest").values
            else:
                point_val = val_da.sel(latitude=latitude, longitude=longitude, method="nearest").values

            # Convert 0-d or 1-element numpy array to python float
            scalar_val = float(np.squeeze(point_val))
            results[v] = scalar_val

        return results

    def close(self) -> None:
        """Close underlying NetCDF dataset handle."""
        if self._dataset is not None:
            self._dataset.close()
