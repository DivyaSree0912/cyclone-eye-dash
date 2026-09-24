#!/usr/bin/env python3
"""INSAT-3D HDF5 File Inspector.

Accepts a single HDF5 file path and prints a structured report of every
dataset/group found inside the file.  Designed to be run before writing
the preprocessing pipeline so that no values are hard-coded without
empirical verification.

Usage
-----
    python scripts/inspect_insat3d.py <path-to-h5-file>
    python scripts/inspect_insat3d.py <path-to-h5-file> --output report.md
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

try:
    import h5py
    import numpy as np
except ImportError as exc:
    print(f"ERROR: Required library missing: {exc}")
    print("Install with:  pip install h5py numpy")
    sys.exit(1)


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

_LARGE_SHAPE_THRESHOLD = 100_000  # elements; below this we always compute stats


def _safe_stats(data: np.ndarray, item_name: str) -> dict:
    """Compute min/max/NaN count safely, skipping on non-numeric dtypes."""
    stats: dict = {}
    if not np.issubdtype(data.dtype, np.number):
        return stats
    try:
        flat = data.flat
        # Use nanmin/nanmax so we skip NaN without crashing
        finite_vals = data[np.isfinite(data)] if data.size > 0 else np.array([])
        stats["nan_count"] = int(np.sum(~np.isfinite(data)))
        if finite_vals.size > 0:
            stats["min"] = float(np.nanmin(finite_vals))
            stats["max"] = float(np.nanmax(finite_vals))
        else:
            stats["min"] = None
            stats["max"] = None
    except Exception as exc:  # noqa: BLE001
        stats["stats_error"] = str(exc)
    return stats


def _format_attrs(attrs: h5py.AttributeManager) -> dict:
    result = {}
    for k, v in attrs.items():
        if isinstance(v, bytes):
            result[k] = v.decode("utf-8", errors="replace")
        elif isinstance(v, np.ndarray):
            if v.size <= 8:
                result[k] = v.tolist()
            else:
                result[k] = f"array shape={v.shape} dtype={v.dtype}"
        else:
            result[k] = v
    return result


def _inspect_dataset(ds: h5py.Dataset) -> dict:
    """Return a dict describing one HDF5 dataset."""
    info: dict = {
        "name": ds.name,
        "shape": ds.shape,
        "dtype": str(ds.dtype),
        "size_elements": ds.size,
        "chunks": ds.chunks,
        "compression": ds.compression,
        "attributes": _format_attrs(ds.attrs),
    }

    # For scalar or tiny datasets always load
    if ds.shape == () or ds.size == 0:
        try:
            val = ds[()]
            if isinstance(val, bytes):
                val = val.decode("utf-8", errors="replace")
            info["value"] = repr(val)
        except Exception as exc:  # noqa: BLE001
            info["value_error"] = str(exc)
        return info

    # For string / bytes datasets print first few values
    if h5py.check_string_dtype(ds.dtype) or ds.dtype.kind in ("S", "O"):
        try:
            sample = ds[:min(5, ds.shape[0])]
            decoded = [
                v.decode("utf-8", errors="replace") if isinstance(v, bytes) else str(v)
                for v in sample.flat
            ]
            info["sample_values"] = decoded
        except Exception as exc:  # noqa: BLE001
            info["sample_error"] = str(exc)
        return info

    # For numeric datasets: always report shape; load only if small enough
    if ds.size <= _LARGE_SHAPE_THRESHOLD:
        try:
            data = ds[()]
            info.update(_safe_stats(data, ds.name))
        except Exception as exc:  # noqa: BLE001
            info["load_error"] = str(exc)
    else:
        # Large dataset: load a thin slice to get stats without pulling GB into RAM
        try:
            # Read first "row" (first index of leading dimension)
            if len(ds.shape) == 1:
                sample = ds[:min(1000, ds.shape[0])]
            elif len(ds.shape) == 2:
                sample = ds[0, :]
            elif len(ds.shape) == 3:
                sample = ds[0, 0, :]
            else:
                sample = ds.flat[:1000]  # type: ignore[assignment]
            sample_data = np.array(sample)
            info["stats_source"] = "slice (first row only)"
            info.update(_safe_stats(sample_data, ds.name))
            # Also report full global fill value if present
            fill = ds.fillvalue
            if fill is not None:
                info["fillvalue"] = repr(fill)
        except Exception as exc:  # noqa: BLE001
            info["slice_error"] = str(exc)

    # Always report fill value
    try:
        info["fillvalue"] = repr(ds.fillvalue)
    except Exception:  # noqa: BLE001
        pass

    return info


# ─────────────────────────────────────────────────────────────────────────────
# Recursive walker
# ─────────────────────────────────────────────────────────────────────────────

def walk_h5(node: h5py.Group | h5py.File, records: list, depth: int = 0) -> None:
    for key in node.keys():
        item = node[key]
        if isinstance(item, h5py.Dataset):
            rec = _inspect_dataset(item)
            rec["depth"] = depth
            records.append(rec)
        elif isinstance(item, h5py.Group):
            records.append({
                "name": item.name,
                "type": "group",
                "depth": depth,
                "attributes": _format_attrs(item.attrs),
            })
            walk_h5(item, records, depth + 1)


# ─────────────────────────────────────────────────────────────────────────────
# Formatting
# ─────────────────────────────────────────────────────────────────────────────

def _format_markdown(filepath: str, records: list, root_attrs: dict) -> str:
    lines: list[str] = []
    lines.append(f"# INSAT-3D HDF5 Inspection Report")
    lines.append(f"")
    lines.append(f"**File:** `{filepath}`")
    lines.append(f"")

    if root_attrs:
        lines.append("## Root Attributes")
        lines.append("")
        for k, v in root_attrs.items():
            lines.append(f"- **{k}**: `{v}`")
        lines.append("")

    lines.append("## Datasets")
    lines.append("")

    for rec in records:
        indent = "  " * rec.get("depth", 0)
        name = rec["name"]

        if rec.get("type") == "group":
            lines.append(f"{indent}### Group: `{name}`")
            attrs = rec.get("attributes", {})
            if attrs:
                for k, v in attrs.items():
                    lines.append(f"{indent}- **{k}**: `{v}`")
            lines.append("")
            continue

        lines.append(f"{indent}### `{Path(name).name}`")
        lines.append(f"{indent}- **Full path**: `{name}`")
        lines.append(f"{indent}- **Shape**: `{rec.get('shape')}`")
        lines.append(f"{indent}- **Dtype**: `{rec.get('dtype')}`")
        lines.append(f"{indent}- **Elements**: `{rec.get('size_elements')}`")

        if "chunks" in rec and rec["chunks"]:
            lines.append(f"{indent}- **Chunks**: `{rec['chunks']}`")
        if rec.get("compression"):
            lines.append(f"{indent}- **Compression**: `{rec['compression']}`")
        if "fillvalue" in rec:
            lines.append(f"{indent}- **Fill value**: `{rec['fillvalue']}`")
        if "min" in rec:
            lines.append(f"{indent}- **Min** (slice): `{rec['min']}`")
        if "max" in rec:
            lines.append(f"{indent}- **Max** (slice): `{rec['max']}`")
        if "nan_count" in rec:
            lines.append(f"{indent}- **NaN/Inf count** (slice): `{rec['nan_count']}`")
        if "stats_source" in rec:
            lines.append(f"{indent}- **Stats source**: {rec['stats_source']}")
        if "value" in rec:
            lines.append(f"{indent}- **Value**: `{rec['value']}`")
        if "sample_values" in rec:
            lines.append(f"{indent}- **Sample values**: `{rec['sample_values']}`")

        # Any errors
        for err_key in ("load_error", "slice_error", "value_error", "sample_error", "stats_error"):
            if err_key in rec:
                lines.append(f"{indent}- ⚠ **{err_key}**: `{rec[err_key]}`")

        # Attributes
        attrs = rec.get("attributes", {})
        if attrs:
            lines.append(f"{indent}- **Attributes**:")
            for k, v in attrs.items():
                lines.append(f"{indent}  - `{k}`: `{v}`")

        lines.append("")

    return "\n".join(lines)


def _format_text(filepath: str, records: list, root_attrs: dict) -> str:
    """Plain-text version for terminal output."""
    lines: list[str] = []
    lines.append("=" * 72)
    lines.append(f"INSAT-3D INSPECTION: {filepath}")
    lines.append("=" * 72)

    if root_attrs:
        lines.append("\nROOT ATTRIBUTES:")
        for k, v in root_attrs.items():
            lines.append(f"  {k}: {v}")

    lines.append("\nDATASETS:")
    for rec in records:
        indent = "  " * rec.get("depth", 0)
        name = Path(rec["name"]).name

        if rec.get("type") == "group":
            lines.append(f"\n{indent}[GROUP] {rec['name']}")
            continue

        shape = rec.get("shape", "?")
        dtype = rec.get("dtype", "?")
        lines.append(f"\n{indent}{name}")
        lines.append(f"{indent}  shape={shape}  dtype={dtype}  size={rec.get('size_elements','?')}")

        if "value" in rec:
            lines.append(f"{indent}  value: {rec['value']}")
        if "sample_values" in rec:
            lines.append(f"{indent}  samples: {rec['sample_values']}")
        if "min" in rec:
            src = f" [{rec.get('stats_source','full')}]" if rec.get("stats_source") else ""
            lines.append(f"{indent}  min={rec['min']}  max={rec['max']}  nan/inf={rec.get('nan_count', 0)}{src}")
        if "fillvalue" in rec:
            lines.append(f"{indent}  fillvalue={rec['fillvalue']}")

        attrs = rec.get("attributes", {})
        if attrs:
            for k, v in attrs.items():
                lines.append(f"{indent}  attr {k}: {v}")

        for err_key in ("load_error", "slice_error", "value_error", "sample_error"):
            if err_key in rec:
                lines.append(f"{indent}  WARNING {err_key}: {rec[err_key]}")

    lines.append("\n" + "=" * 72)
    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

def inspect_file(filepath: Path) -> tuple[list, dict]:
    """Open an HDF5 file and return (records, root_attrs)."""
    if not filepath.exists():
        raise FileNotFoundError(f"HDF5 file not found: {filepath}")
    records: list = []
    with h5py.File(filepath, "r") as f:
        root_attrs = _format_attrs(f.attrs)
        walk_h5(f, records)
    return records, root_attrs


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Inspect an INSAT-3D HDF5 file and report all dataset metadata."
    )
    parser.add_argument("filepath", help="Path to the .h5 / .hdf5 file to inspect")
    parser.add_argument(
        "--output", "-o",
        default=None,
        help="Optional output file path. If extension is .md, writes Markdown; otherwise plain text.",
    )
    args = parser.parse_args()

    filepath = Path(args.filepath)
    records, root_attrs = inspect_file(filepath)

    # Always print plain text to stdout
    text_report = _format_text(str(filepath), records, root_attrs)
    print(text_report)

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        if out_path.suffix.lower() == ".md":
            content = _format_markdown(str(filepath), records, root_attrs)
        else:
            content = text_report
        out_path.write_text(content, encoding="utf-8")
        print(f"\nReport saved to: {out_path}")


if __name__ == "__main__":
    main()
