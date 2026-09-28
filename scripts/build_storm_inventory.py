#!/usr/bin/env python3
"""Build the North Indian Ocean storm inventory and multimodal availability manifest.

This script inspects the official IBTrACS North Indian Ocean archive,
checks local disk contents for ERA5 and INSAT-3D data, and produces:
    1. data/STORM_INVENTORY.md (Comprehensive factual report)
    2. data/multimodal_manifest.json (Machine-readable inventory)

Usage:
    python scripts/build_storm_inventory.py
    python scripts/build_storm_inventory.py --modern-only
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from ml.data.ibtracs_dataset import IBTrACSReader, StormMetadata, WindSourcePolicy


# ─────────────────────────────────────────────────────────────────────────────
# Disk Inspection Helpers
# ─────────────────────────────────────────────────────────────────────────────

def check_era5_availability(
    storm_id: str,
    storm_name: Optional[str],
    era5_dir: Path,
) -> Tuple[bool, Optional[Path]]:
    """Check if an ERA5 GRIB file exists on disk for this storm."""
    if not era5_dir.exists():
        return False, None

    candidates = [
        era5_dir / f"{storm_id}_single_levels.grib",
    ]
    if storm_name:
        candidates.extend([
            era5_dir / f"{storm_name.lower()}_single_levels.grib",
            era5_dir / f"{storm_name.upper()}_single_levels.grib",
        ])

    for cand in candidates:
        if cand.exists() and cand.is_file() and cand.stat().st_size > 0:
            return True, cand

    return False, None


def check_insat3d_availability(
    storm_id: str,
    storm_name: Optional[str],
    insat_dir: Path,
) -> Tuple[bool, int, Optional[Path]]:
    """Check if INSAT-3D HDF5 files exist locally for this storm."""
    if not insat_dir.exists():
        return False, 0, None

    candidate_dirs = [
        insat_dir / storm_id,
    ]
    if storm_name:
        candidate_dirs.extend([
            insat_dir / storm_name.lower(),
            insat_dir / storm_name.upper(),
        ])

    for c_dir in candidate_dirs:
        if c_dir.exists() and c_dir.is_dir():
            h5_files = list(c_dir.glob("*.h5")) + list(c_dir.glob("*.hdf5"))
            if len(h5_files) > 0:
                return True, len(h5_files), c_dir

    return False, 0, None


def check_alignment_manifest(
    storm_id: str,
    storm_name: Optional[str],
    processed_dir: Path,
) -> Tuple[bool, Optional[Path]]:
    """Check if a processed alignment manifest CSV exists on disk."""
    if not processed_dir.exists():
        return False, None

    candidates = [
        processed_dir / f"{storm_id}_alignment_manifest.csv",
    ]
    if storm_name:
        candidates.extend([
            processed_dir / f"{storm_name.lower()}_alignment_manifest.csv",
            processed_dir / f"{storm_name.upper()}_alignment_manifest.csv",
        ])

    for cand in candidates:
        if cand.exists() and cand.is_file() and cand.stat().st_size > 10:
            return True, cand

    return False, None


def classify_storm_availability(
    ibtracs_available: bool,
    era5_available: bool,
    insat3d_available: bool,
    manifest_available: bool,
) -> str:
    """Classify multi-modal availability into one of the 4 strict tiers."""
    if not ibtracs_available:
        return "UNAVAILABLE"

    if era5_available and insat3d_available:
        return "FULL_MULTIMODAL"
    elif era5_available and not insat3d_available:
        return "IBTRACS_ERA5_ONLY"
    elif not era5_available and not insat3d_available:
        return "IBTRACS_ONLY"
    elif insat3d_available and not era5_available:
        return "INSAT_AVAILABLE_BUT_ALIGNMENT_INCOMPLETE"
    return "IBTRACS_ONLY"


# ─────────────────────────────────────────────────────────────────────────────
# Inventory Generator
# ─────────────────────────────────────────────────────────────────────────────

def build_inventory(
    ibtracs_path: Path,
    era5_dir: Path,
    insat_dir: Path,
    processed_dir: Path,
    output_report_path: Path,
    output_manifest_path: Path,
    season_min: Optional[int] = None,
) -> Dict[str, Any]:
    """Inspect the entire archive and generate inventory report and JSON manifest."""
    reader = IBTrACSReader(ibtracs_path)
    all_sids = reader.list_storm_ids(season_min=season_min)

    manifest_entries: List[Dict[str, Any]] = []
    category_counts = {
        "FULL_MULTIMODAL": 0,
        "IBTRACS_ERA5_ONLY": 0,
        "IBTRACS_ONLY": 0,
        "INSAT_AVAILABLE_BUT_ALIGNMENT_INCOMPLETE": 0,
    }

    storms_with_wind = 0
    storms_named = 0
    modern_storms: List[Dict[str, Any]] = []

    for sid in all_sids:
        meta = reader.get_storm_metadata(sid)
        if meta is None:
            continue

        if meta.num_wind_observations > 0:
            storms_with_wind += 1
        if meta.is_named:
            storms_named += 1

        era5_ok, era5_p = check_era5_availability(meta.storm_id, meta.storm_name, era5_dir)
        insat_ok, insat_count, insat_p = check_insat3d_availability(meta.storm_id, meta.storm_name, insat_dir)
        manifest_ok, manifest_p = check_alignment_manifest(meta.storm_id, meta.storm_name, processed_dir)

        tier = classify_storm_availability(
            ibtracs_available=True,
            era5_available=era5_ok,
            insat3d_available=insat_ok,
            manifest_available=manifest_ok,
        )
        category_counts[tier] = category_counts.get(tier, 0) + 1

        multimodal_ready = (tier == "FULL_MULTIMODAL" and manifest_ok)

        entry = {
            "storm_id": meta.storm_id,
            "storm_name": meta.storm_name,
            "basin": meta.basin,
            "subbasin": meta.subbasin,
            "season": meta.season,
            "start_time": meta.start_time.isoformat(),
            "end_time": meta.end_time.isoformat(),
            "duration_hours": round(meta.duration_hours, 2),
            "num_observations": meta.num_observations,
            "num_wind_observations": meta.num_wind_observations,
            "max_wind_kts": meta.max_wind_kts,
            "min_pressure_hpa": meta.min_pressure_hpa,
            "has_wmo_wind": meta.has_wmo_wind,
            "has_usa_wind": meta.has_usa_wind,
            "ibtracs_available": True,
            "era5_available": era5_ok,
            "era5_file": str(era5_p.relative_to(PROJECT_ROOT)).replace("\\", "/") if era5_p else None,
            "insat3d_available": insat_ok,
            "insat3d_file_count": insat_count,
            "insat3d_dir": str(insat_p.relative_to(PROJECT_ROOT)).replace("\\", "/") if insat_p else None,
            "alignment_manifest_available": manifest_ok,
            "alignment_manifest_path": str(manifest_p.relative_to(PROJECT_ROOT)).replace("\\", "/") if manifest_p else None,
            "classification": tier,
            "multimodal_ready": multimodal_ready,
        }
        manifest_entries.append(entry)

        if meta.season >= 2014:
            modern_storms.append(entry)

    # Sort manifest entries by start_time ascending
    manifest_entries.sort(key=lambda x: x["start_time"])
    modern_storms.sort(key=lambda x: x["start_time"], reverse=True)

    # Save JSON manifest
    output_manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest_entries, f, indent=2)

    # Generate Markdown Report
    full_multimodal_storms = [s for s in manifest_entries if s["classification"] == "FULL_MULTIMODAL"]

    report_lines = [
        "# North Indian Ocean Storm Inventory & Multimodal Data Availability",
        "",
        f"**Generated**: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        f"**Source Archive**: `{ibtracs_path.name}` (Official NOAA NCEI IBTrACS v04r01)",
        "",
        "---",
        "",
        "## 1. Executive Summary & Inventory Counts",
        "",
        f"- **Total North Indian Ocean Storms in Archive**: {len(manifest_entries):,}",
        f"- **Storms with Valid Wind Observations (> 0 kts)**: {storms_with_wind:,}",
        f"- **Storms with Official Names**: {storms_named:,}",
        f"- **Modern Satellite Era Storms (2014–2025, INSAT-3D operational era)**: {len(modern_storms):,}",
        f"- **Earliest Storm in Archive**: {manifest_entries[0]['start_time'][:10]} (Season {manifest_entries[0]['season']})",
        f"- **Latest Storm in Archive**: {manifest_entries[-1]['end_time'][:10]} (Season {manifest_entries[-1]['season']})",
        "",
        "---",
        "",
        "## 2. Multimodal Data Availability Classification",
        "",
        "To prevent data leakage and false assumptions, every storm is classified based strictly on **real filesystem verification**:",
        "",
        "| Availability Tier | Criteria | Storm Count | Percent of Total |",
        "|---|---|---|---|",
        f"| `FULL_MULTIMODAL` | Verified IBTrACS track + local ERA5 GRIB + local INSAT-3D HDF5 patches | **{category_counts['FULL_MULTIMODAL']}** | {category_counts['FULL_MULTIMODAL']/len(manifest_entries)*100:.3f}% |",
        f"| `IBTRACS_ERA5_ONLY` | Verified IBTrACS track + local ERA5 GRIB, no local satellite imagery | **{category_counts['IBTRACS_ERA5_ONLY']}** | {category_counts['IBTRACS_ERA5_ONLY']/len(manifest_entries)*100:.3f}% |",
        f"| `IBTRACS_ONLY` | Verified IBTrACS track observations, neither ERA5 nor INSAT-3D locally stored | **{category_counts['IBTRACS_ONLY']}** | {category_counts['IBTRACS_ONLY']/len(manifest_entries)*100:.3f}% |",
        f"| `INSAT_AVAILABLE_BUT_ALIGNMENT_INCOMPLETE` | INSAT-3D files present but track/ERA5 missing or unaligned | **{category_counts['INSAT_AVAILABLE_BUT_ALIGNMENT_INCOMPLETE']}** | {category_counts['INSAT_AVAILABLE_BUT_ALIGNMENT_INCOMPLETE']/len(manifest_entries)*100:.3f}% |",
        "",
        "### Current FULL_MULTIMODAL Storms:",
    ]

    for fms in full_multimodal_storms:
        report_lines.extend([
            f"- **{fms['storm_name']}** (SID: `{fms['storm_id']}`, Season {fms['season']}):",
            f"  - IBTrACS observations: {fms['num_observations']} ({fms['num_wind_observations']} with valid wind)",
            f"  - Max observed wind: {fms['max_wind_kts']} kts | Min pressure: {fms['min_pressure_hpa']} hPa",
            f"  - ERA5 GRIB file: `{fms['era5_file']}`",
            f"  - INSAT-3D directory: `{fms['insat3d_dir']}` ({fms['insat3d_file_count']} HDF5 files)",
            f"  - Alignment manifest: `{fms['alignment_manifest_path']}` (Status: `multimodal_ready={fms['multimodal_ready']}`)",
        ])

    report_lines.extend([
        "",
        "---",
        "",
        "## 3. Modern Satellite Era Storms (2014–2025, Candidate Expansion Population)",
        "",
        "The table below lists recent North Indian Ocean storms during the operational lifespan of INSAT-3D (launched 2013).",
        "These represent the prioritized candidates for future satellite and ERA5 acquisition.",
        "",
        "| Storm ID | Name | Season | Basin | Dates (UTC) | Obs | Wind Obs | Max Wind (kts) | WMO? | USA? | Classification |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ])

    for s in modern_storms[:40]:  # Top 40 modern storms
        name_str = s["storm_name"] if s["storm_name"] else "*UNNAMED*"
        sub_str = s["subbasin"] if s["subbasin"] else s["basin"]
        dates = f"{s['start_time'][:10]} to {s['end_time'][:10]}"
        max_w = f"{s['max_wind_kts']:.0f}" if s["max_wind_kts"] is not None else "-"
        wmo_flag = "Yes" if s["has_wmo_wind"] else "No"
        usa_flag = "Yes" if s["has_usa_wind"] else "No"
        report_lines.append(
            f"| `{s['storm_id']}` | **{name_str}** | {s['season']} | {sub_str} | {dates} | {s['num_observations']} | {s['num_wind_observations']} | {max_w} | {wmo_flag} | {usa_flag} | `{s['classification']}` |"
        )

    if len(modern_storms) > 40:
        report_lines.append(f"| ... | *({len(modern_storms) - 40} more modern storms in JSON manifest)* | ... | ... | ... | ... | ... | ... | ... | ... | ... |")

    report_lines.extend([
        "",
        "---",
        "",
        "## 4. IBTrACS Wind-Source Provenance Policy",
        "",
        "In the North Indian Ocean basin, WMO/RSMC New Delhi winds (`WMO_WIND`, 3-minute sustained) are frequently unpopulated",
        "during early depression stages or for historical storms where JTWC (`USA_WIND`, 1-minute sustained) provided records.",
        "",
        "**Strict Reconciled Policy (`wmo_first`)**:",
        "1. **Preferred**: `WMO_WIND` if non-null and > 0 (recorded as `wind_source = 'WMO'`).",
        "2. **Fallback**: `USA_WIND` if `WMO_WIND` is missing or 0, and `USA_WIND` > 0 (recorded as `wind_source = 'USA'`).",
        "3. **Missing**: If neither agency reported valid wind, the observation target is NaN (`wind_source = None`).",
        "4. **No Silent Blending**: Every aligned observation explicitly retains its `wind_source` provenance.",
        "",
        "---",
        "",
        "## 5. Machine-Readable Manifest Reference",
        "",
        f"The full machine-readable inventory containing all {len(manifest_entries)} storms is saved at:",
        f"`{output_manifest_path.relative_to(PROJECT_ROOT)}`",
    ])

    output_report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines) + "\n")

    return {
        "total_storms": len(manifest_entries),
        "storms_with_wind": storms_with_wind,
        "modern_storms": len(modern_storms),
        "category_counts": category_counts,
        "full_multimodal_storms": [s["storm_name"] for s in full_multimodal_storms],
    }


def main():
    parser = argparse.ArgumentParser(description="Build North Indian Ocean storm inventory and availability manifest.")
    parser.add_argument("--ibtracs", type=Path, default=PROJECT_ROOT / "data" / "raw" / "ibtracs" / "ibtracs.NI.list.v04r01.csv")
    parser.add_argument("--era5-dir", type=Path, default=PROJECT_ROOT / "data" / "raw" / "era5")
    parser.add_argument("--insat-dir", type=Path, default=PROJECT_ROOT / "data" / "raw" / "insat3d")
    parser.add_argument("--processed-dir", type=Path, default=PROJECT_ROOT / "data" / "processed")
    parser.add_argument("--report-out", type=Path, default=PROJECT_ROOT / "data" / "STORM_INVENTORY.md")
    parser.add_argument("--manifest-out", type=Path, default=PROJECT_ROOT / "data" / "multimodal_manifest.json")
    parser.add_argument("--modern-only", action="store_true", help="Filter only modern era (>= 2014)")

    args = parser.parse_args()

    season_min = 2014 if args.modern_only else None
    summary = build_inventory(
        ibtracs_path=args.ibtracs,
        era5_dir=args.era5_dir,
        insat_dir=args.insat_dir,
        processed_dir=args.processed_dir,
        output_report_path=args.report_out,
        output_manifest_path=args.manifest_out,
        season_min=season_min,
    )

    print("\n=== Storm Inventory Summary ===")
    print(f"Total storms processed: {summary['total_storms']}")
    print(f"Storms with valid wind: {summary['storms_with_wind']}")
    print(f"Modern satellite era storms (>= 2014): {summary['modern_storms']}")
    print(f"Availability breakdown: {summary['category_counts']}")
    print(f"Full multimodal storms: {summary['full_multimodal_storms']}")
    print(f"Report written to: {args.report_out}")
    print(f"Manifest written to: {args.manifest_out}")


if __name__ == "__main__":
    main()
