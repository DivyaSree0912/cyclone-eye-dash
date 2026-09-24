"""INSAT-3D HDF5 Level-1C data preprocessing module.

Provides lazy, validated reading of MOSDAC INSAT-3D 3DIMG_L1C_ASIA_MER
product files using h5py.  This module is intentionally kept free of any
neural-network or model code so it can be reused across training, evaluation,
and inspection workflows.

Expected product filename pattern
----------------------------------
    3DIMG_<DDMMMYYYY>_<HHMM>_L1C_ASIA_MER_V01R00.h5

Six primary imaging channels supported
---------------------------------------
    VIS   → dataset name "IMG_VIS"
    SWIR  → dataset name "IMG_SWIR"
    MIR   → dataset name "IMG_MIR"
    TIR1  → dataset name "IMG_TIR1"
    TIR2  → dataset name "IMG_TIR2"
    WV    → dataset name "IMG_WV"

Notes
-----
- All value ranges, fill values, and coordinate references are discovered
  from the actual HDF5 metadata; nothing is hard-coded here.
- Fill/missing values are replaced with ``np.nan`` for floating-point arrays
  and surfaced as ``np.nan`` in downstream callers.
- The class does NOT load any dataset until explicitly requested (lazy pattern).
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np

try:
    import h5py
except ImportError as exc:
    raise ImportError(
        "h5py is required for INSAT-3D data processing.  "
        "Install with: pip install h5py"
    ) from exc


# ─────────────────────────────────────────────────────────────────────────────
# Channel map — logical name → HDF5 dataset key
# ─────────────────────────────────────────────────────────────────────────────

CHANNEL_MAP: Dict[str, str] = {
    "VIS":  "IMG_VIS",
    "SWIR": "IMG_SWIR",
    "MIR":  "IMG_MIR",
    "TIR1": "IMG_TIR1",
    "TIR2": "IMG_TIR2",
    "WV":   "IMG_WV",
}

# Keys of per-channel derived products we do NOT treat as primary channels
_DERIVED_SUFFIXES = ("_RADIANCE", "_TEMP", "_ALBEDO")

# Filename parsing regex
_FILENAME_RE = re.compile(
    r"3DIMG_(\d{2}[A-Z]{3}\d{4})_(\d{4})_L1C_ASIA_MER",
    re.IGNORECASE,
)
_MONTH_MAP = {
    "JAN": 1, "FEB": 2, "MAR": 3, "APR": 4, "MAY": 5, "JUN": 6,
    "JUL": 7, "AUG": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DEC": 12,
}


# ─────────────────────────────────────────────────────────────────────────────
# Exceptions
# ─────────────────────────────────────────────────────────────────────────────

class INSAT3DValidationError(Exception):
    """Raised when a required dataset or structural element is missing/invalid."""


# ─────────────────────────────────────────────────────────────────────────────
# Main processor class
# ─────────────────────────────────────────────────────────────────────────────

class INSAT3DProcessor:
    """Reader and validator for a single INSAT-3D Level-1C HDF5 file.

    Parameters
    ----------
    filepath : str | Path
        Path to the .h5 file.

    Raises
    ------
    FileNotFoundError
        If the given path does not exist.
    INSAT3DValidationError
        If the file is missing mandatory structural elements.
    """

    def __init__(self, filepath: Union[str, Path]) -> None:
        self.filepath = Path(filepath)
        if not self.filepath.exists():
            raise FileNotFoundError(f"INSAT-3D file not found: {self.filepath.resolve()}")

        # Open file handle (kept open for lazy loading)
        self._f: h5py.File = h5py.File(self.filepath, "r")

        # Discover available datasets at construction time
        self._dataset_keys: List[str] = self._discover_keys()

        # Validate mandatory structural elements
        self._validate_structure()

    # ── Context manager support ───────────────────────────────────────────────

    def __enter__(self) -> "INSAT3DProcessor":
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying HDF5 file handle."""
        if self._f and self._f.id.valid:
            self._f.close()

    # ── Discovery ─────────────────────────────────────────────────────────────

    def _discover_keys(self) -> List[str]:
        """Collect all top-level dataset names present in the file."""
        keys: List[str] = []
        self._f.visit(lambda name: keys.append(name) if isinstance(self._f[name], h5py.Dataset) else None)
        return keys

    def _validate_structure(self) -> None:
        """Raise INSAT3DValidationError if any mandatory element is absent."""
        required = ["X", "Y"]  # Coordinate grids must exist
        missing = [r for r in required if r not in self._f]
        if missing:
            raise INSAT3DValidationError(
                f"Mandatory datasets missing from {self.filepath.name}: {missing}. "
                f"Available top-level keys: {list(self._f.keys())}"
            )

    # ── Properties ────────────────────────────────────────────────────────────

    @property
    def available_datasets(self) -> List[str]:
        """All dataset paths present in the file (full h5py paths)."""
        return self._dataset_keys

    @property
    def available_channels(self) -> List[str]:
        """Logical channel names (VIS, SWIR, …) confirmed present in this file."""
        return [ch for ch, ds in CHANNEL_MAP.items() if ds in self._f]

    @property
    def root_attributes(self) -> Dict[str, Any]:
        """File-level HDF5 attributes decoded to Python types."""
        return _decode_attrs(self._f.attrs)

    # ── Inspection ────────────────────────────────────────────────────────────

    def inspect(self) -> Dict[str, Any]:
        """Return a nested summary dict describing every dataset in the file.

        Designed for human review; does not load large arrays into memory.
        Stats are computed from a thin slice where arrays are large.
        """
        summary: Dict[str, Any] = {
            "filepath": str(self.filepath),
            "root_attributes": self.root_attributes,
            "available_channels": self.available_channels,
            "datasets": {},
        }

        def _visit(name: str) -> None:
            item = self._f[name]
            if not isinstance(item, h5py.Dataset):
                return
            ds = item
            info: Dict[str, Any] = {
                "shape": ds.shape,
                "dtype": str(ds.dtype),
                "size": ds.size,
                "chunks": ds.chunks,
                "compression": ds.compression,
                "fillvalue": _repr_value(ds.fillvalue),
                "attributes": _decode_attrs(ds.attrs),
            }
            # Compute stats from slice to avoid pulling huge arrays
            if ds.size > 0:
                try:
                    if ds.size <= 200_000:
                        data = ds[()]
                    elif len(ds.shape) >= 2:
                        data = np.array(ds[0, :])
                    else:
                        data = np.array(ds[:min(1000, ds.shape[0])])
                    info["stats"] = _compute_stats(data)
                    info["stats_note"] = (
                        "full array" if ds.size <= 200_000 else "first row/slice"
                    )
                except Exception as exc:  # noqa: BLE001
                    info["stats_error"] = str(exc)
            summary["datasets"][name] = info

        self._f.visit(_visit)
        return summary

    # ── Coordinate loading ────────────────────────────────────────────────────

    def load_coordinates(self) -> Tuple[np.ndarray, np.ndarray]:
        """Load X and Y coordinate arrays from the HDF5 file.

        Returns
        -------
        x_coords : np.ndarray
            X coordinate array (longitude-related, shape depends on file).
        y_coords : np.ndarray
            Y coordinate array (latitude-related, shape depends on file).

        Notes
        -----
        The actual physical meaning of X/Y (geographic longitude/latitude,
        column/row indices, or projected coordinates) must be confirmed
        from the ``Projection_Information`` dataset and root attributes.
        """
        x_ds = self._f["X"]
        y_ds = self._f["Y"]
        return np.array(x_ds[()], dtype=np.float64), np.array(y_ds[()], dtype=np.float64)

    # ── Timestamp loading ─────────────────────────────────────────────────────

    def load_timestamp(self) -> Optional[datetime]:
        """Extract and parse the observation timestamp.

        Strategy (in order of preference):
        1. Read the ``time`` dataset if present.
        2. Parse the filename (``3DIMG_DDMMMYYYY_HHMM_…``).
        3. Return ``None`` if neither succeeds.

        Returns
        -------
        datetime or None
            UTC datetime, or ``None`` if no timestamp could be determined.
        """
        # 1. Try the ``time`` dataset
        if "time" in self._f:
            try:
                raw = self._f["time"][()]
                units = self._f["time"].attrs.get("units", b"")
                if isinstance(units, bytes):
                    units = units.decode("utf-8", errors="replace")
                elif isinstance(units, np.ndarray):
                    units = str(units.flat[0])
                return _parse_time_dataset(raw, units=units)
            except Exception:  # noqa: BLE001
                pass  # Fall through to filename parsing

        # 2. Parse filename
        return _parse_timestamp_from_filename(self.filepath.name)

    # ── Channel loading ───────────────────────────────────────────────────────

    def load_channel(
        self,
        channel: str,
        apply_fill: bool = True,
    ) -> np.ndarray:
        """Load a single imaging channel as a float32 numpy array.

        Parameters
        ----------
        channel : str
            Logical channel name: ``"VIS"``, ``"SWIR"``, ``"MIR"``,
            ``"TIR1"``, ``"TIR2"``, or ``"WV"``.
        apply_fill : bool
            If ``True`` (default), replaces the HDF5 fill value with
            ``np.nan``.  Conversion to float32 is performed automatically.

        Returns
        -------
        np.ndarray
            2-D float32 array with shape ``(rows, cols)``.

        Raises
        ------
        INSAT3DValidationError
            If the requested channel dataset is not present in the file.
        ValueError
            If the channel name is not one of the six supported channels.
        """
        channel = channel.upper()
        if channel not in CHANNEL_MAP:
            raise ValueError(
                f"Unknown channel '{channel}'. "
                f"Supported channels: {list(CHANNEL_MAP.keys())}"
            )
        ds_name = CHANNEL_MAP[channel]
        if ds_name not in self._f:
            raise INSAT3DValidationError(
                f"Channel '{channel}' (dataset '{ds_name}') not found in "
                f"{self.filepath.name}.  Available datasets: {list(self._f.keys())}"
            )

        ds = self._f[ds_name]
        raw = np.array(ds[()], dtype=np.float32)

        # Real L1C files store images as (1, H, W); squeeze to (H, W)
        if raw.ndim == 3 and raw.shape[0] == 1:
            raw = raw[0]

        if apply_fill:
            fill = ds.fillvalue
            if fill is not None:
                try:
                    fill_f = float(fill)
                    raw[raw == fill_f] = np.nan
                except (TypeError, ValueError):
                    pass  # Non-numeric fill value; skip masking

        return raw

    def load_channels(
        self,
        channels: Optional[List[str]] = None,
        apply_fill: bool = True,
    ) -> Dict[str, np.ndarray]:
        """Load multiple channels.

        Parameters
        ----------
        channels : list of str, optional
            Logical channel names to load.  Defaults to all available channels.
        apply_fill : bool
            Passed through to :meth:`load_channel`.

        Returns
        -------
        dict
            Mapping ``channel_name -> float32 ndarray``.
        """
        if channels is None:
            channels = self.available_channels
        return {ch: self.load_channel(ch, apply_fill=apply_fill) for ch in channels}

    # ── Projection information ────────────────────────────────────────────────

    def load_projection_info(self) -> Dict[str, Any]:
        """Return the raw Projection_Information dataset content and attributes.

        Returns
        -------
        dict with keys:
            - ``"value"`` : raw dataset value (bytes decoded to str if applicable)
            - ``"attributes"`` : dict of HDF5 attributes attached to the dataset
        If the dataset is absent, returns ``{"value": None, "attributes": {}}``.
        """
        if "Projection_Information" not in self._f:
            return {"value": None, "attributes": {}}
        ds = self._f["Projection_Information"]
        try:
            raw = ds[()]
            if isinstance(raw, bytes):
                value: Any = raw.decode("utf-8", errors="replace")
            elif isinstance(raw, np.ndarray) and raw.dtype.kind in ("S", "O", "U"):
                value = raw.flat[0]
                if isinstance(value, bytes):
                    value = value.decode("utf-8", errors="replace")
            else:
                value = _repr_value(raw)
        except Exception as exc:  # noqa: BLE001
            value = f"<error reading value: {exc}>"
        return {"value": value, "attributes": _decode_attrs(ds.attrs)}

    # ── Validation ────────────────────────────────────────────────────────────

    def validate(self) -> Dict[str, Any]:
        """Run a basic validity check and return a structured report.

        Does NOT raise; instead returns a dict with a ``"valid"`` boolean
        and a list of ``"errors"`` for downstream decision-making.
        """
        errors: List[str] = []
        warnings: List[str] = []

        # Check primary channels
        for ch, ds_name in CHANNEL_MAP.items():
            if ds_name not in self._f:
                warnings.append(f"Primary channel '{ch}' (dataset '{ds_name}') is absent.")

        # Check coordinates
        for coord in ("X", "Y"):
            if coord not in self._f:
                errors.append(f"Coordinate dataset '{coord}' is missing.")

        # Check timestamp availability
        ts = self.load_timestamp()
        if ts is None:
            warnings.append("Could not determine observation timestamp from file or filename.")

        # Check image shape consistency across available channels
        shapes = {}
        for ch, ds_name in CHANNEL_MAP.items():
            if ds_name in self._f:
                shapes[ch] = self._f[ds_name].shape
        unique_shapes = set(shapes.values())
        if len(unique_shapes) > 1:
            warnings.append(
                f"Channels have inconsistent shapes: {shapes}. "
                "This may be expected for multi-resolution sensors."
            )

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "timestamp": ts.isoformat() if ts else None,
            "available_channels": self.available_channels,
            "channel_shapes": shapes,
        }


# ─────────────────────────────────────────────────────────────────────────────
# Module-level helper functions
# ─────────────────────────────────────────────────────────────────────────────

def _decode_attrs(attrs: h5py.AttributeManager) -> Dict[str, Any]:
    result: Dict[str, Any] = {}
    for k, v in attrs.items():
        if isinstance(v, bytes):
            result[k] = v.decode("utf-8", errors="replace")
        elif isinstance(v, np.ndarray):
            result[k] = v.tolist() if v.size <= 16 else f"array shape={v.shape} dtype={v.dtype}"
        elif isinstance(v, np.generic):
            result[k] = v.item()
        else:
            result[k] = v
    return result


def _repr_value(val: Any) -> Any:
    if isinstance(val, bytes):
        return val.decode("utf-8", errors="replace")
    if isinstance(val, np.generic):
        return val.item()
    return val


def _compute_stats(data: np.ndarray) -> Dict[str, Any]:
    if not np.issubdtype(data.dtype, np.number):
        return {"type": str(data.dtype)}
    finite = data[np.isfinite(data)]
    return {
        "min": float(np.min(finite)) if finite.size > 0 else None,
        "max": float(np.max(finite)) if finite.size > 0 else None,
        "nan_inf_count": int(data.size - finite.size),
        "mean": float(np.mean(finite)) if finite.size > 0 else None,
    }


def _parse_time_dataset(raw: Any, units: str = "") -> Optional[datetime]:
    """Interpret the time dataset value.

    Real INSAT-3D L1C files store ``time`` as float64 = **minutes since
    2000-01-01 00:00:00 UTC**.  This function handles that convention as
    well as Unix-epoch seconds/milliseconds and ISO string formats.
    """
    _EPOCH_2000 = datetime(2000, 1, 1, tzinfo=timezone.utc)

    if isinstance(raw, np.ndarray):
        raw = raw.flat[0]

    # Numeric value
    if isinstance(raw, (np.floating, float, np.integer, int)):
        val = float(raw)
        # "minutes since 2000-01-01" — INSAT-3D convention
        if "minutes since 2000" in units.lower() or (0 < val < 30_000_000):
            # 10_713_960 minutes ≈ 20.4 years after 2000 → May 2020 ✓
            from datetime import timedelta
            return _EPOCH_2000 + timedelta(minutes=val)
        # Unix milliseconds
        if val > 1e12:
            return datetime.fromtimestamp(int(val) / 1000, tz=timezone.utc)
        # Unix seconds
        return datetime.fromtimestamp(int(val), tz=timezone.utc)

    # Bytes / string ISO format
    if isinstance(raw, (bytes, str)):
        s = raw.decode("utf-8", errors="replace") if isinstance(raw, bytes) else raw
        for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y%m%d%H%M%S", "%Y%m%d%H%M"):
            try:
                return datetime.strptime(s.strip(), fmt).replace(tzinfo=timezone.utc)
            except ValueError:
                continue

    return None


def _parse_timestamp_from_filename(filename: str) -> Optional[datetime]:
    """Parse timestamp from the standard 3DIMG filename convention."""
    m = _FILENAME_RE.search(filename)
    if not m:
        return None
    date_str = m.group(1).upper()  # e.g. "15MAY2020"
    time_str = m.group(2)          # e.g. "0600"
    day   = int(date_str[:2])
    mon_s = date_str[2:5]
    year  = int(date_str[5:])
    month = _MONTH_MAP.get(mon_s)
    if month is None:
        return None
    hour   = int(time_str[:2])
    minute = int(time_str[2:])
    return datetime(year, month, day, hour, minute, tzinfo=timezone.utc)
