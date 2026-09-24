#!/usr/bin/env python3
"""Build the Amphan multimodal aligned dataset.

Usage
-----
    python scripts/build_amphan_multimodal_dataset.py
    python scripts/build_amphan_multimodal_dataset.py --no-satellite
    python scripts/build_amphan_multimodal_dataset.py --era5-tolerance 6

Output
------
    data/processed/amphan_alignment_manifest.csv
        One row per successfully aligned sample. Contains timestamps,
        spatial info, and ERA5 feature values. No raw image data.

    data/processed/amphan_rejected.csv
        One row per rejected observation with the rejection reason.

    data/AMPHAN_MULTIMODAL_ALIGNMENT.md
        Human-readable quality report.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from ml.data.multimodal_alignment import (
    build_multimodal_dataset,
    load_ibtracs_amphan,
    catalogue_insat3d_files,
    MultimodalSample,
    RejectedSample,
    ERA5_VARIABLES,
    ERA5_LAT_MIN, ERA5_LAT_MAX, ERA5_LON_MIN, ERA5_LON_MAX,
    INSAT3D_LAT_MIN, INSAT3D_LAT_MAX, INSAT3D_LON_MIN, INSAT3D_LON_MAX,
)
from ml.data.insat3d_geo import DEFAULT_PATCH_HALF_SIZE

# ─── Paths ────────────────────────────────────────────────────────────────────
IBTRACS_PATH = PROJECT_ROOT / "data" / "raw" / "ibtracs" / "ibtracs.NI.list.v04r01.csv"
ERA5_PATH    = PROJECT_ROOT / "data" / "raw" / "era5" / "amphan_single_levels.grib"
INSAT_DIR    = PROJECT_ROOT / "data" / "raw" / "insat3d" / "amphan"
PROCESSED    = PROJECT_ROOT / "data" / "processed"
REPORT_PATH  = PROJECT_ROOT / "data" / "AMPHAN_MULTIMODAL_ALIGNMENT.md"
STORM_ID     = "2020136N10088"


def _sample_to_dict(s: MultimodalSample) -> dict:
    d: dict = {
        "storm_id": s.storm_id,
        "timestamp": s.timestamp.isoformat(),
        "lat": s.metadata.latitude,
        "lon": s.metadata.longitude,
        "wind_kts_target": s.targets.get("wind_kts", float("nan")),
        # Track
        "track_lat": s.track.latitude,
        "track_lon": s.track.longitude,
        "track_wind_kts": s.track.wind_kts,
        "track_prev_lat": s.track.prev_latitude,
        "track_prev_lon": s.track.prev_longitude,
        "track_prev_wind_kts": s.track.prev_wind_kts,
        "track_delta_lat": s.track.delta_lat,
        "track_delta_lon": s.track.delta_lon,
        "track_delta_wind_kts": s.track.delta_wind_kts,
        "track_delta_hours": s.track.delta_hours,
        # Coverage flags
        "inside_insat_coverage": s.metadata.inside_insat_coverage,
        "inside_era5_coverage": s.metadata.inside_era5_coverage,
        # ERA5
        "era5_valid_time": s.metadata.era5_valid_time.isoformat() if s.metadata.era5_valid_time else None,
        "era5_lag_hours": s.metadata.era5_lag_hours,
        # INSAT
        "insat_file": s.metadata.insat_file,
        "insat_timestamp": s.metadata.insat_timestamp.isoformat() if s.metadata.insat_timestamp else None,
        "insat_time_diff_minutes": s.metadata.insat_time_diff_minutes,
        "satellite_extracted": s.satellite is not None,
        "satellite_within_bounds": s.satellite.within_bounds if s.satellite else None,
    }
    # ERA5 values
    if s.environment:
        d["era5_u10"]  = s.environment.u10
        d["era5_v10"]  = s.environment.v10
        d["era5_t2m"]  = s.environment.t2m
        d["era5_d2m"]  = s.environment.d2m
        d["era5_msl"]  = s.environment.msl
        d["era5_sst"]  = s.environment.sst
    else:
        for v in ["u10", "v10", "t2m", "d2m", "msl", "sst"]:
            d[f"era5_{v}"] = float("nan")
    return d


def _rejected_to_dict(r: RejectedSample) -> dict:
    return {
        "storm_id": r.storm_id,
        "timestamp": r.timestamp.isoformat(),
        "lat": r.latitude,
        "lon": r.longitude,
        "reason": r.reason,
    }


def write_report(
    samples: list,
    rejected: list,
    track_df: "pd.DataFrame",
    insat_count: int,
    patch_half_size: int,
    era5_tolerance: float,
    era5_path: Path,
    report_path: Path,
) -> None:
    """Write the AMPHAN_MULTIMODAL_ALIGNMENT.md report."""
    lines = []
    A = lines.append

    A("# AMPHAN Multimodal Alignment Report")
    A("")
    A(f"**Generated:** {datetime.now(timezone.utc).isoformat()}")
    A(f"**Storm SID:** 2020136N10088 (Cyclone Amphan)")
    A("")
    A("## 1. Data Sources")
    A("")
    A("| Source | File | Size |")
    A("|---|---|---|")
    A(f"| IBTrACS | `{IBTRACS_PATH.name}` | {IBTRACS_PATH.stat().st_size // 1024} KB |")
    A(f"| ERA5 | `{ERA5_PATH.name}` | {ERA5_PATH.stat().st_size // (1024*1024)} MB |")
    A(f"| INSAT-3D | `data/raw/insat3d/amphan/*.h5` | {insat_count} files |")
    A("")
    A("## 2. IBTrACS Observations")
    A("")
    n_total = len(track_df)
    n_wind  = track_df["wind_kts"].notna().sum()
    A(f"- **Total rows for Amphan:** {n_total}")
    A(f"- **Rows with valid wind:** {n_wind}")
    if n_total > 0:
        t0 = track_df['timestamp'].min()
        t1 = track_df['timestamp'].max()
        A(f"- **Time range:** {t0} → {t1}")
    A(f"- **Wind source:** `USA_WIND` (JTWC, knots) — WMO_WIND column is empty for Amphan")
    A("")
    A("## 3. ERA5 Data")
    A("")
    A(f"- **File:** `{ERA5_PATH.name}` ({ERA5_PATH.stat().st_size // (1024*1024)} MB)")
    A(f"- **Variables:** `{ERA5_VARIABLES}`")
    A(f"- **Coverage:** {ERA5_LAT_MIN}°N–{ERA5_LAT_MAX}°N, {ERA5_LON_MIN}°E–{ERA5_LON_MAX}°E")
    A(f"- **Resolution:** 0.25° × 0.25°")
    A(f"- **Temporal resolution:** Hourly")
    A(f"- **Causal tolerance:** {era5_tolerance} hours (only past ERA5 slices used)")
    A("")
    A("## 4. INSAT-3D Data")
    A("")
    A(f"- **Files:** {insat_count} HDF5 files")
    A(f"- **Coverage:** {INSAT3D_LAT_MIN}°–{INSAT3D_LAT_MAX}°N, {INSAT3D_LON_MIN}°–{INSAT3D_LON_MAX}°E")
    A(f"- **Image shape:** (1, 1616, 1618) → squeezed to (1616, 1618)")
    A(f"- **Channels:** VIS, SWIR, MIR, TIR1, TIR2, WV")
    A(f"- **Temporal resolution:** 30 minutes")
    A(f"- **Patch half-size:** {patch_half_size} pixels → patch shape (6, {2*patch_half_size+1}, {2*patch_half_size+1})")
    A("")
    A("## 5. Alignment Results")
    A("")
    A(f"- **Valid samples:** {len(samples)}")
    A(f"- **Rejected samples:** {len(rejected)}")
    A(f"- **Total observations processed:** {len(samples) + len(rejected)}")
    A("")

    if samples:
        n_with_env  = sum(1 for s in samples if s.environment is not None)
        n_with_sat  = sum(1 for s in samples if s.satellite is not None)
        n_in_insat  = sum(1 for s in samples if s.metadata.inside_insat_coverage)
        n_in_era5   = sum(1 for s in samples if s.metadata.inside_era5_coverage)
        lags = [s.metadata.era5_lag_hours for s in samples if s.metadata.era5_lag_hours is not None]
        A(f"- Inside INSAT-3D coverage: {n_in_insat}")
        A(f"- Inside ERA5 coverage: {n_in_era5}")
        A(f"- With ERA5 features: {n_with_env}")
        A(f"- With satellite patch: {n_with_sat}")
        if lags:
            A(f"- ERA5 lag range: {min(lags):.2f}h – {max(lags):.2f}h (mean {sum(lags)/len(lags):.2f}h)")
        A("")
        A("### Causal ERA5 Alignment Confirmation")
        A("")
        A("All ERA5 slices used satisfy: `era5_valid_time <= ibtracs_timestamp`")
        A("")
        max_lag = max(lags) if lags else None
        A(f"- Maximum ERA5 lag observed: **{max_lag:.2f} hours** (≤ {era5_tolerance}h tolerance)")
        A(f"- Future ERA5 data used: **NO** (enforced by causal filter)")
        A("")

    if rejected:
        A("## 6. Rejection Reasons")
        A("")
        from collections import Counter
        # Categorise reasons
        reasons = []
        for r in rejected:
            if "outside ERA5" in r.reason:
                reasons.append("Outside ERA5 coverage")
            elif "ERA5" in r.reason:
                reasons.append("ERA5 lag exceeded tolerance")
            elif "INSAT" in r.reason:
                reasons.append("No INSAT-3D match")
            elif "Satellite" in r.reason:
                reasons.append("Satellite extraction failed")
            else:
                reasons.append(r.reason[:60])
        for reason, count in Counter(reasons).most_common():
            A(f"- **{reason}:** {count} samples")
        A("")

    A("## 7. ERA5 Feature Names (real variable names from GRIB)")
    A("")
    A("| GRIB short name | Description | Units |")
    A("|---|---|---|")
    A("| `u10` | 10m U-component of wind | m/s |")
    A("| `v10` | 10m V-component of wind | m/s |")
    A("| `t2m` | 2m temperature | K |")
    A("| `d2m` | 2m dewpoint temperature | K |")
    A("| `msl` | Mean sea level pressure | Pa |")
    A("| `sst` | Sea surface temperature | K |")
    A("")
    A("## 8. Spatial Coverage Check")
    A("")
    A("Bounds checks performed explicitly for every observation:")
    A("")
    A("| Check | Method |")
    A("|---|---|")
    A("| ERA5 coverage | Geographic bounds: 0–30°N, 70–110°E |")
    A("| INSAT-3D coverage | Geographic bounds from `Projection_Information` attrs |")
    A("| Projection | Ellipsoidal Mercator (from real HDF5 attrs, see `ml/data/insat3d_geo.py`) |")
    A("")

    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Report written to: {report_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Amphan multimodal alignment dataset")
    parser.add_argument("--era5-tolerance", type=float, default=3.0,
                        help="Max ERA5 lag in hours (default 3)")
    parser.add_argument("--insat-tolerance", type=float, default=30.0,
                        help="Max INSAT-3D time gap in minutes (default 30)")
    parser.add_argument("--patch-half-size", type=int, default=DEFAULT_PATCH_HALF_SIZE,
                        help=f"Satellite patch half-size in pixels (default {DEFAULT_PATCH_HALF_SIZE})")
    parser.add_argument("--no-satellite", action="store_true",
                        help="Skip satellite patch extraction (much faster)")
    parser.add_argument("--require-era5", action="store_true", default=True,
                        help="Reject observations outside ERA5 coverage")
    args = parser.parse_args()

    print("=" * 60)
    print("AMPHAN MULTIMODAL DATASET BUILDER")
    print("=" * 60)

    # Verify files exist
    for p, label in [
        (IBTRACS_PATH, "IBTrACS CSV"),
        (ERA5_PATH, "ERA5 GRIB"),
        (INSAT_DIR, "INSAT-3D directory"),
    ]:
        if not p.exists():
            print(f"ERROR: {label} not found: {p}")
            sys.exit(1)
        print(f"  [OK] {label}: {p}")

    insat_count = len(list(INSAT_DIR.glob("*.h5")))
    print(f"  [OK] INSAT-3D files: {insat_count}")

    # Load track for reporting
    track_df = load_ibtracs_amphan(IBTRACS_PATH, STORM_ID)

    # Run pipeline
    samples, rejected = build_multimodal_dataset(
        ibtracs_path=IBTRACS_PATH,
        era5_path=ERA5_PATH,
        insat_dir=INSAT_DIR,
        storm_id=STORM_ID,
        era5_tolerance_hours=args.era5_tolerance,
        insat_tolerance_minutes=args.insat_tolerance,
        patch_half_size=args.patch_half_size,
        require_satellite=False,          # satellite is supplementary
        require_era5=args.require_era5,
    )

    # Save manifests
    PROCESSED.mkdir(parents=True, exist_ok=True)

    manifest_rows = [_sample_to_dict(s) for s in samples]
    rejected_rows = [_rejected_to_dict(r) for r in rejected]

    manifest_path = PROCESSED / "amphan_alignment_manifest.csv"
    rejected_path = PROCESSED / "amphan_rejected.csv"

    pd.DataFrame(manifest_rows).to_csv(manifest_path, index=False)
    pd.DataFrame(rejected_rows).to_csv(rejected_path, index=False)
    print(f"Manifest saved: {manifest_path} ({len(manifest_rows)} rows)")
    print(f"Rejected saved: {rejected_path} ({len(rejected_rows)} rows)")

    # Print summary to console
    print()
    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"IBTrACS observations:      {len(track_df)}")
    print(f"With valid wind:            {track_df['wind_kts'].notna().sum()}")
    print(f"Valid multimodal samples:   {len(samples)}")
    print(f"Rejected:                   {len(rejected)}")
    if samples:
        n_env = sum(1 for s in samples if s.environment is not None)
        n_sat = sum(1 for s in samples if s.satellite is not None)
        print(f"  -> with ERA5 features:    {n_env}")
        print(f"  -> with satellite patch:  {n_sat}")

    if rejected:
        print()
        print("Rejected observations:")
        for r in rejected:
            print(f"  {r.timestamp.isoformat()}  {r.reason}")

    # Write report
    write_report(
        samples=samples,
        rejected=rejected,
        track_df=track_df,
        insat_count=insat_count,
        patch_half_size=args.patch_half_size,
        era5_tolerance=args.era5_tolerance,
        era5_path=ERA5_PATH,
        report_path=REPORT_PATH,
    )


if __name__ == "__main__":
    main()
