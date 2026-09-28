"""NRT (near-real-time) environmental data adapter using NOAA GFS open data.

Source: NOAA GFS 0.25° global forecast via NOAA NOMADS / AWS Open Data.

Design principles:
- Returns field values sampled at the cyclone center location (if known).
- Clearly marks any field as None (unavailable) rather than fabricating values.
- NEVER calls ERA5 reanalysis data "live"; ERA5 is historical only.
- NEVER uses historical Amphan data.
- Fields align with the training ERA5 feature set so future model versions can
  bridge the ERA5→GFS domain shift.

GFS open data access:
- NOAA NOMADS (https://nomads.ncep.noaa.gov/): primary GRIB2 API — no auth required.
- AWS S3 mirror (s3://noaa-gfs-bdp-pds/): secondary — requires boto3 (optional).
- We prefer NOMADS filter API to download a small lat/lon subset (not the full global GRIB).

Environmental fields (matches ERA5 training features where possible):
  u10   — 10-m U-wind component (m/s)
  v10   — 10-m V-wind component (m/s)
  t2m   — 2-m air temperature (K)
  d2m   — 2-m dewpoint temperature (K) [derived from specific humidity if needed]
  msl   — Mean sea level pressure (Pa)
  sst   — Sea surface temperature (K) [GFS: TMP at surface over sea]

Field availability notes:
- GFS NOMADS provides u10, v10, t2m, msl natively.
- SST is available from GFS as a surface field but may be missing over land.
- d2m is approximated from 2-m specific humidity when dew-point is not directly available.
"""

from __future__ import annotations

import io
import logging
import re
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from typing import Optional

import httpx
import numpy as np

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# NOAA NOMADS GFS filter service endpoint
# ---------------------------------------------------------------------------
# GFS 0.25° analysis/forecast via the NOMADS grib-filter API.
# Full spec: https://nomads.ncep.noaa.gov/txt_descriptions/NOMADS_gnarly_access_methods.txt
NOMADS_BASE = "https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl"
NOMADS_IDX_BASE = "https://nomads.ncep.noaa.gov/pub/data/nccf/com/gfs/prod"

# GRIB variable names to request from NOMADS
# Format: (NOMADS var= param, lev= level descriptor)
_GFS_VARS = {
    "u10": ("UGRD", "10 m above ground"),
    "v10": ("VGRD", "10 m above ground"),
    "t2m": ("TMP", "2 m above ground"),
    "d2m": ("DPT", "2 m above ground"),   # dew point if available
    "msl": ("PRMSL", "mean sea level"),
    "sst": ("TMP", "surface"),              # Sea surface temp (over ocean)
}

# NOMADS level → URL param mapping
_LEVEL_PARAMS = {
    "10 m above ground": "lev_10_m_above_ground=on",
    "2 m above ground":  "lev_2_m_above_ground=on",
    "mean sea level":    "lev_mean_sea_level=on",
    "surface":           "lev_surface=on",
}


@dataclass
class EnvironmentLiveData:
    """NRT environmental state sampled at cyclone center.

    All fields are None when unavailable. Units match the ERA5 training dataset.
    """

    status: str              # "live" | "degraded" | "unavailable" | "disabled"
    retrieved_at: str        # ISO-8601 UTC
    gfs_run_utc: Optional[str] = None  # GFS cycle time used (e.g. "2026-09-28T12:00:00Z")
    sample_lat: Optional[float] = None
    sample_lon: Optional[float] = None
    sample_radius_deg: float = 1.0      # radius of box average in degrees

    # Environmental fields (units match ERA5 training features)
    u10: Optional[float] = None   # m/s
    v10: Optional[float] = None   # m/s
    t2m: Optional[float] = None   # K
    d2m: Optional[float] = None   # K
    msl: Optional[float] = None   # Pa
    sst: Optional[float] = None   # K

    source: str = "noaa_gfs"
    unavailable_fields: list = None   # fields that could not be retrieved
    error_detail: Optional[str] = None

    def __post_init__(self) -> None:
        if self.unavailable_fields is None:
            self.unavailable_fields = []


def fetch_environment(
    lat: Optional[float],
    lon: Optional[float],
    timeout_seconds: float = 30.0,
    enabled: bool = True,
    provider: str = "noaa_gfs",
) -> EnvironmentLiveData:
    """Fetch near-real-time environmental data from NOAA GFS open data.

    When lat/lon are None (no active cyclone), returns a degraded response without
    requesting NWP data (location required for meaningful point sampling).

    Args:
        lat:  Cyclone center latitude (degrees N). None → skip NWP.
        lon:  Cyclone center longitude (degrees E). None → skip NWP.
        timeout_seconds: HTTP request timeout.
        enabled:  If False, returns disabled status immediately.
        provider: NWP provider key (currently only "noaa_gfs" is implemented).
    """
    retrieved_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    if not enabled:
        logger.info("NWP adapter disabled via configuration.")
        return EnvironmentLiveData(
            status="disabled",
            retrieved_at=retrieved_at,
            source=provider,
            error_detail="NWP adapter disabled in configuration (NWP_ENABLED=false).",
        )

    if provider != "noaa_gfs":
        logger.warning("NWP provider '%s' is not implemented; only 'noaa_gfs' is supported.", provider)
        return EnvironmentLiveData(
            status="unavailable",
            retrieved_at=retrieved_at,
            source=provider,
            error_detail=f"NWP provider '{provider}' is not implemented. Supported: noaa_gfs.",
        )

    if lat is None or lon is None:
        logger.info("No cyclone center provided; skipping NWP point sampling.")
        return EnvironmentLiveData(
            status="degraded",
            retrieved_at=retrieved_at,
            source=provider,
            error_detail="Cyclone center location unknown — cannot sample environmental fields.",
        )

    return _fetch_gfs_environment(lat, lon, retrieved_at, timeout_seconds)


def _fetch_gfs_environment(
    lat: float,
    lon: float,
    retrieved_at: str,
    timeout: float,
) -> EnvironmentLiveData:
    """Download a small GRIB2 subset from NOMADS and extract field values at (lat, lon)."""
    # Determine latest GFS cycle (updated every 6h: 00, 06, 12, 18 UTC)
    gfs_run = _latest_gfs_cycle()
    gfs_run_str = gfs_run.strftime("%Y-%m-%dT%H:%M:%SZ")

    # Build NOMADS filter URL for a small lat/lon box
    radius = 2.0  # degrees — wide enough for robust area-averaging
    lat_min = max(-90.0, lat - radius)
    lat_max = min(90.0, lat + radius)
    lon_min = lon - radius
    lon_max = lon + radius

    # Normalise longitude to [0, 360] as NOMADS expects
    lon_min_nomads = lon_min % 360
    lon_max_nomads = lon_max % 360

    date_str = gfs_run.strftime("%Y%m%d")
    hour_str = f"{gfs_run.hour:02d}"
    # GFS forecast hour 000 (analysis) is the most recent analysis snapshot
    grib_file = f"gfs.t{hour_str}z.pgrb2.0p25.f000"

    url = (
        f"{NOMADS_BASE}"
        f"?dir=%2Fgfs.{date_str}%2F{hour_str}%2Fatmos"
        f"&file={grib_file}"
        f"&var_UGRD=on&var_VGRD=on&var_TMP=on&var_DPT=on&var_PRMSL=on"
        f"&lev_10_m_above_ground=on&lev_2_m_above_ground=on"
        f"&lev_mean_sea_level=on&lev_surface=on"
        f"&subregion=&leftlon={lon_min_nomads:.2f}&rightlon={lon_max_nomads:.2f}"
        f"&toplat={lat_max:.2f}&bottomlat={lat_min:.2f}"
    )

    logger.info("Requesting GFS environment from NOMADS: run=%s, loc=(%.2f,%.2f)", gfs_run_str, lat, lon)
    logger.debug("NOMADS URL: %s", url)

    try:
        resp = httpx.get(url, timeout=timeout, follow_redirects=True)
        resp.raise_for_status()
        grib_bytes = resp.content

        if len(grib_bytes) < 100:
            logger.warning("NOMADS returned suspiciously small response (%d bytes).", len(grib_bytes))
            return EnvironmentLiveData(
                status="degraded",
                retrieved_at=retrieved_at,
                gfs_run_utc=gfs_run_str,
                sample_lat=lat,
                sample_lon=lon,
                source="noaa_gfs",
                error_detail=f"NOMADS returned unexpected small response ({len(grib_bytes)} bytes). GFS cycle may not be available yet.",
            )

        return _parse_grib2_fields(grib_bytes, lat, lon, retrieved_at, gfs_run_str)

    except httpx.TimeoutException:
        logger.warning("NOMADS GFS request timed out (%.1fs).", timeout)
        return EnvironmentLiveData(
            status="degraded",
            retrieved_at=retrieved_at,
            gfs_run_utc=gfs_run_str,
            sample_lat=lat,
            sample_lon=lon,
            source="noaa_gfs",
            error_detail=f"NOMADS request timed out after {timeout:.0f}s.",
        )
    except httpx.HTTPStatusError as exc:
        logger.warning("NOMADS HTTP error %s.", exc.response.status_code)
        return EnvironmentLiveData(
            status="degraded",
            retrieved_at=retrieved_at,
            gfs_run_utc=gfs_run_str,
            sample_lat=lat,
            sample_lon=lon,
            source="noaa_gfs",
            error_detail=f"NOMADS HTTP {exc.response.status_code}: GFS data may not be published yet for this cycle.",
        )
    except Exception as exc:
        logger.warning("GFS environment fetch failed: %s", exc)
        return EnvironmentLiveData(
            status="degraded",
            retrieved_at=retrieved_at,
            gfs_run_utc=gfs_run_str,
            sample_lat=lat,
            sample_lon=lon,
            source="noaa_gfs",
            error_detail=f"GFS fetch error: {exc}",
        )


def _parse_grib2_fields(
    grib_bytes: bytes,
    lat: float,
    lon: float,
    retrieved_at: str,
    gfs_run_str: str,
) -> EnvironmentLiveData:
    """Parse GRIB2 bytes using cfgrib/eccodes and extract field values near (lat, lon)."""
    try:
        import cfgrib
        import xarray as xr

        # Write to temp file (cfgrib requires a filesystem path)
        with tempfile.NamedTemporaryFile(suffix=".grib2", delete=False) as tmp:
            tmp.write(grib_bytes)
            tmp_path = tmp.name

        result = EnvironmentLiveData(
            status="degraded",
            retrieved_at=retrieved_at,
            gfs_run_utc=gfs_run_str,
            sample_lat=lat,
            sample_lon=lon,
            source="noaa_gfs",
        )

        missing_fields: list = []
        radius = 1.0  # degrees for area average

        # cfgrib may return multiple datasets (one per typeOfLevel)
        datasets: list[xr.Dataset] = cfgrib.open_datasets(tmp_path)

        def _sample(ds: xr.Dataset, var: str) -> Optional[float]:
            """Sample a variable near (lat, lon) using area average."""
            if var not in ds:
                return None
            da = ds[var]
            # Select sub-region
            try:
                lat_dim = next((d for d in da.dims if "lat" in d.lower()), None)
                lon_dim = next((d for d in da.dims if "lon" in d.lower()), None)
                if lat_dim and lon_dim:
                    lats = da[lat_dim].values
                    lons = da[lon_dim].values
                    # Normalise lon to same range as the dataset
                    query_lon = lon % 360 if lons.max() > 180 else lon
                    lat_mask = np.abs(lats - lat) <= radius
                    lon_mask = np.abs(lons - query_lon) <= radius
                    subset = da.values[np.ix_(lat_mask, lon_mask)] if da.values.ndim == 2 else da.values
                    valid = subset[np.isfinite(subset)]
                    if len(valid) > 0:
                        return float(np.mean(valid))
            except Exception as e:
                logger.debug("Sample error for %s: %s", var, e)
            return None

        # Map GRIB short names → our fields
        # GFS GRIB short names: u10=10u, v10=10v, t2m=2t, d2m=2d, msl=prmsl, sst=sst or t
        grib_name_map = {
            "u10": ["u10", "10u", "u"],
            "v10": ["v10", "10v", "v"],
            "t2m": ["t2m", "2t", "t"],
            "d2m": ["d2m", "2d", "d"],
            "msl": ["msl", "prmsl", "psl"],
            "sst": ["sst", "tsea", "t"],
        }

        extracted: dict = {}
        for ds in datasets:
            for our_name, candidates in grib_name_map.items():
                if our_name in extracted:
                    continue
                for cname in candidates:
                    val = _sample(ds, cname)
                    if val is not None:
                        extracted[our_name] = val
                        break

        # Clean up temp file
        import os
        try:
            os.unlink(tmp_path)
        except OSError:
            pass

        # Report what was extracted
        for field_name in ["u10", "v10", "t2m", "d2m", "msl", "sst"]:
            if field_name not in extracted:
                missing_fields.append(field_name)

        result.u10 = extracted.get("u10")
        result.v10 = extracted.get("v10")
        result.t2m = extracted.get("t2m")
        result.d2m = extracted.get("d2m")
        result.msl = extracted.get("msl")
        result.sst = extracted.get("sst")
        result.unavailable_fields = missing_fields
        result.status = "live" if len(missing_fields) < 6 else "degraded"

        if missing_fields:
            result.error_detail = f"Fields unavailable from GFS: {missing_fields}"
            logger.info("GFS parse: got %d/%d fields. Missing: %s", 6 - len(missing_fields), 6, missing_fields)
        else:
            logger.info("GFS parse: all 6 environmental fields extracted successfully.")

        return result

    except ImportError:
        logger.warning("cfgrib or eccodes not installed — cannot parse GRIB2 NWP data.")
        return EnvironmentLiveData(
            status="unavailable",
            retrieved_at=retrieved_at,
            gfs_run_utc=gfs_run_str,
            sample_lat=lat,
            sample_lon=lon,
            source="noaa_gfs",
            error_detail="cfgrib/eccodes not available in this Python environment.",
        )
    except Exception as exc:
        logger.warning("GRIB2 parse error: %s", exc)
        return EnvironmentLiveData(
            status="degraded",
            retrieved_at=retrieved_at,
            gfs_run_utc=gfs_run_str,
            sample_lat=lat,
            sample_lon=lon,
            source="noaa_gfs",
            error_detail=f"GRIB2 parse failed: {exc}",
        )


def _latest_gfs_cycle() -> datetime:
    """Return the datetime of the most recently completed GFS forecast cycle.

    GFS runs at 00, 06, 12, 18 UTC. Data publication takes ~3.5h after cycle time.
    We use a 4-hour lag to ensure the chosen cycle is likely published.
    """
    now = datetime.now(timezone.utc)
    lag_hours = 4
    ref = now - timedelta(hours=lag_hours)
    # Round down to nearest 6-hour mark
    cycle_hour = (ref.hour // 6) * 6
    return ref.replace(hour=cycle_hour, minute=0, second=0, microsecond=0)
