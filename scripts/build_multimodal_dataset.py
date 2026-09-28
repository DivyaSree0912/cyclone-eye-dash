#!/usr/bin/env python3
"""Build generalized multimodal aligned dataset for any cyclone storm.

Usage:
    # Amphan (full multimodal alignment with ERA5 + INSAT-3D):
    python scripts/build_multimodal_dataset.py --storm-id 2020136N10088

    # Any historical storm (track-only or with available ERA5):
    python scripts/build_multimodal_dataset.py --storm-id 2019116N02090

    # Custom file paths:
    python scripts/build_multimodal_dataset.py --storm-id 2020136N10088 \\
        --era5 data/raw/era5/amphan_single_levels.grib \\
        --insat-dir data/raw/insat3d/amphan
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from ml.data.ibtracs_dataset import IBTrACSReader, StormMetadata, WindSourcePolicy
from ml.data.multimodal_alignment import (
    build_multimodal_dataset,
    MultimodalSample,
    RejectedSample,
    DEFAULT_PATCH_HALF_SIZE,
    ERA5_VARIABLES,
    ERA5_LAT_MIN, ERA5_LAT_MAX, ERA5_LON_MIN, ERA5_LON_MAX,
    INSAT3D_LAT_MIN, INSAT3D_LAT_MAX, INSAT3D_LON_MIN, INSAT3D_LON_MAX,
)


def sample_to_dict(s: MultimodalSample, wind_source_map: Optional[Dict[datetime, Optional[str]]] = None) -> dict:
    """Serialize a MultimodalSample to a dictionary suitable for CSV manifest writing."""
    source_val = None
    if wind_source_map and s.timestamp in wind_source_map:
        source_val = wind_source_map[s.timestamp]

    d: dict = {
        "storm_id": s.storm_id,
        "timestamp": s.timestamp.isoformat(),
        "lat": s.metadata.latitude,
        "lon": s.metadata.longitude,
        "wind_kts_target": s.targets.get("wind_kts", float("nan")),
        "wind_source": source_val,
        # Track features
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
        # ERA5 metadata
        "era5_valid_time": s.metadata.era5_valid_time.isoformat() if s.metadata.era5_valid_time else None,
        "era5_lag_hours": s.metadata.era5_lag_hours,
        # INSAT-3D metadata
        "insat_file": s.metadata.insat_file,
        "insat_timestamp": s.metadata.insat_timestamp.isoformat() if s.metadata.insat_timestamp else None,
        "insat_time_diff_minutes": s.metadata.insat_time_diff_minutes,
        "satellite_extracted": s.satellite is not None,
        "satellite_within_bounds": s.satellite.within_bounds if s.satellite else None,
    }
    # ERA5 variable values
    if s.environment:
        d["era5_u10"] = s.environment.u10
        d["era5_v10"] = s.environment.v10
        d["era5_t2m"] = s.environment.t2m
        d["era5_d2m"] = s.environment.d2m
        d["era5_msl"] = s.environment.msl
        d["era5_sst"] = s.environment.sst
    else:
        for v in ERA5_VARIABLES:
            d[f"era5_{v}"] = float("nan")
    return d


def rejected_to_dict(r: RejectedSample) -> dict:
    """Serialize a RejectedSample to a dictionary."""
    return {
        "storm_id": r.storm_id,
        "timestamp": r.timestamp.isoformat(),
        "lat": r.latitude,
        "lon": r.longitude,
        "reason": r.reason,
    }


def find_default_era5_path(storm_id: str, storm_name: Optional[str], era5_dir: Path) -> Optional[Path]:
    """Auto-detect matching ERA5 GRIB file on disk."""
    candidates = [era5_dir / f"{storm_id}_single_levels.grib"]
    if storm_name:
        candidates.extend([
            era5_dir / f"{storm_name.lower()}_single_levels.grib",
            era5_dir / f"{storm_name.upper()}_single_levels.grib",
        ])
    for c in candidates:
        if c.exists() and c.is_file() and c.stat().st_size > 0:
            return c
    return None


def find_default_insat_dir(storm_id: str, storm_name: Optional[str], insat_base_dir: Path) -> Optional[Path]:
    """Auto-detect matching INSAT-3D directory on disk."""
    candidates = [insat_base_dir / storm_id]
    if storm_name:
        candidates.extend([
            insat_base_dir / storm_name.lower(),
            insat_base_dir / storm_name.upper(),
        ])
    for c in candidates:
        if c.exists() and c.is_dir() and len(list(c.glob("*.h5")) + list(c.glob("*.hdf5"))) > 0:
            return c
    return None


def main():
    parser = argparse.ArgumentParser(description="Generalized Multimodal Cyclone Dataset Builder")
    parser.add_argument("--storm-id", type=str, default="2020136N10088",
                        help="IBTrACS storm unique SID (default: 2020136N10088 / Amphan)")
    parser.add_argument("--ibtracs", type=Path,
                        default=PROJECT_ROOT / "data" / "raw" / "ibtracs" / "ibtracs.NI.list.v04r01.csv",
                        help="Path to official IBTrACS CSV archive")
    parser.add_argument("--era5", type=Path, default=None,
                        help="Path to ERA5 GRIB file (auto-detected if omitted)")
    parser.add_argument("--insat-dir", type=Path, default=None,
                        help="Path to directory containing INSAT-3D HDF5 files (auto-detected if omitted)")
    parser.add_argument("--wind-policy", type=str, default="wmo_first",
                        choices=["wmo_first", "usa_first", "wmo_only", "usa_only"],
                        help="Reconciliation policy between WMO and USA wind observations")
    parser.add_argument("--era5-tolerance", type=float, default=3.0,
                        help="Max allowed causal ERA5 lag in hours (default: 3.0)")
    parser.add_argument("--insat-tolerance", type=float, default=30.0,
                        help="Max allowed INSAT-3D time gap in minutes (default: 30.0)")
    parser.add_argument("--patch-half-size", type=int, default=DEFAULT_PATCH_HALF_SIZE,
                        help=f"Satellite patch half-size in pixels (default: {DEFAULT_PATCH_HALF_SIZE})")
    parser.add_argument("--require-era5", action="store_true", default=False,
                        help="Reject samples if ERA5 data is missing")
    parser.add_argument("--require-satellite", action="store_true", default=False,
                        help="Reject samples if INSAT-3D satellite patch is missing")
    parser.add_argument("--output-manifest", type=Path, default=None,
                        help="Destination path for alignment manifest CSV")
    parser.add_argument("--output-rejected", type=Path, default=None,
                        help="Destination path for rejected observations CSV")

    args = parser.parse_args()

    print("=" * 65)
    print("GENERALIZED MULTIMODAL CYCLONE DATASET BUILDER")
    print("=" * 65)

    # 1. Initialize reader and load storm metadata
    reader = IBTrACSReader(args.ibtracs)
    meta = reader.get_storm_metadata(args.storm_id)
    if meta is None:
        print(f"ERROR: Storm ID '{args.storm_id}' not found in {args.ibtracs}")
        sys.exit(1)

    print(f"Storm SID:        {meta.storm_id}")
    print(f"Storm Name:       {meta.storm_name or 'UNNAMED'}")
    print(f"Season:           {meta.season}")
    print(f"Basin/Subbasin:   {meta.basin} / {meta.subbasin or 'N/A'}")
    print(f"Total IBTrACS:    {meta.num_observations} observations")
    print(f"Valid Winds:      {meta.num_wind_observations} observations")
    print(f"Lifetime:         {meta.start_time.isoformat()} to {meta.end_time.isoformat()} ({meta.duration_hours:.1f}h)")

    # 2. Extract track observations with explicit wind policy
    policy = WindSourcePolicy(args.wind_policy)
    track_df = reader.get_storm_observations(args.storm_id, wind_policy=policy, require_valid_wind=False)
    wind_source_map = {row["timestamp"]: row["wind_source"] for _, row in track_df.iterrows()}
    print(f"Wind policy:      {policy.value} (WMO: {(track_df['wind_source'] == 'WMO').sum()}, USA: {(track_df['wind_source'] == 'USA').sum()})")

    # 3. Resolve ERA5 path
    era5_path = args.era5
    if era5_path is None:
        era5_path = find_default_era5_path(meta.storm_id, meta.storm_name, PROJECT_ROOT / "data" / "raw" / "era5")

    if era5_path and era5_path.exists():
        print(f"ERA5 file:        {era5_path.name} ({era5_path.stat().st_size // (1024*1024)} MB)")
    else:
        print("ERA5 file:        NOT FOUND (proceeding without ERA5 environment features)")
        era5_path = None

    # 4. Resolve INSAT-3D directory
    insat_dir = args.insat_dir
    if insat_dir is None:
        insat_dir = find_default_insat_dir(meta.storm_id, meta.storm_name, PROJECT_ROOT / "data" / "raw" / "insat3d")

    if insat_dir and insat_dir.exists():
        insat_files = list(insat_dir.glob("*.h5")) + list(insat_dir.glob("*.hdf5"))
        print(f"INSAT-3D dir:     {insat_dir} ({len(insat_files)} files)")
    else:
        print("INSAT-3D dir:     NOT FOUND (proceeding without satellite features)")
        insat_dir = None

    # 5. Run alignment
    samples, rejected = build_multimodal_dataset(
        ibtracs_path=args.ibtracs,
        era5_path=era5_path,
        insat_dir=insat_dir,
        storm_id=args.storm_id,
        era5_tolerance_hours=args.era5_tolerance,
        insat_tolerance_minutes=args.insat_tolerance,
        patch_half_size=args.patch_half_size,
        require_satellite=args.require_satellite,
        require_era5=args.require_era5,
        track_df=track_df,
    )

    # 6. Save manifests
    tag = meta.storm_name.lower() if meta.storm_name else meta.storm_id
    out_manifest = args.output_manifest or (PROJECT_ROOT / "data" / "processed" / f"{tag}_alignment_manifest.csv")
    out_rejected = args.output_rejected or (PROJECT_ROOT / "data" / "processed" / f"{tag}_rejected.csv")

    out_manifest.parent.mkdir(parents=True, exist_ok=True)

    manifest_rows = [sample_to_dict(s, wind_source_map) for s in samples]
    rejected_rows = [rejected_to_dict(r) for r in rejected]

    pd.DataFrame(manifest_rows).to_csv(out_manifest, index=False)
    pd.DataFrame(rejected_rows).to_csv(out_rejected, index=False)

    print("\n" + "=" * 65)
    print("ALIGNMENT COMPLETE")
    print("=" * 65)
    print(f"Valid Samples:       {len(manifest_rows)}")
    print(f"Rejected Samples:    {len(rejected_rows)}")
    if samples:
        n_env = sum(1 for s in samples if s.environment is not None)
        n_sat = sum(1 for s in samples if s.satellite is not None)
        print(f"  -> with ERA5 env:  {n_env}")
        print(f"  -> with INSAT-3D:  {n_sat}")
    print(f"Manifest written:    {out_manifest}")
    print(f"Rejected written:    {out_rejected}")


if __name__ == "__main__":
    main()
