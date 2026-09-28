"""Pydantic v2 schemas for the live data ingestion layer (GET /api/live/latest).

Design rules:
- All fields that may be genuinely unavailable (no active cyclone, partial NWP) are Optional.
- All fields default to None — never fabricate placeholder values.
- Uses Pydantic v2 conventions: model_config, not class Config.
- Avoids Field(example=) — uses json_schema_extra on the model instead for OpenAPI docs.
- Never re-uses or exposes the historical training Amphan data through these schemas.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class CycloneObservation(BaseModel):
    """Live cyclone state as reported by IMD/RSMC bulletin.

    All positional/meteorological fields are Optional:
    - None means the field was not reported or could not be parsed from the upstream source.
    - This is NOT the same as "missing data imputed to zero" — None means genuinely unknown.
    """

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "DANA",
                "status": "live",
                "source_timestamp": "2024-10-25T06:00:00Z",
                "latitude": 12.5,
                "longitude": 84.3,
                "wind_knots": 65.0,
                "pressure_hpa": 984.0,
                "bulletin_id": "IOB092024",
                "source": "wmo_tc_programme",
                "source_url": "https://severeweather.wmo.int/v2/list.json",
                "error_detail": None,
            }
        }
    }

    name: Optional[str] = Field(default=None, description="Storm name as reported by source (uppercase)")
    status: str = Field(..., description="Cyclone data status: 'live' | 'degraded' | 'error'")
    source_timestamp: Optional[str] = Field(
        default=None,
        description="ISO-8601 UTC timestamp as published in the bulletin, if parseable",
    )
    latitude: Optional[float] = Field(default=None, ge=-90.0, le=90.0, description="Center latitude (°N)")
    longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0, description="Center longitude (°E)")
    wind_knots: Optional[float] = Field(default=None, ge=0.0, description="Maximum sustained wind speed (kt)")
    pressure_hpa: Optional[float] = Field(default=None, description="Minimum central pressure (hPa)")
    bulletin_id: Optional[str] = Field(default=None, description="Source bulletin identifier, if available")
    source: str = Field(default="imd_rsmc", description="Data source identifier")
    source_url: Optional[str] = Field(default=None, description="URL of the bulletin used")
    error_detail: Optional[str] = Field(default=None, description="Parse/fetch warning if status is degraded")


class EnvironmentData(BaseModel):
    """NRT environmental fields sampled at the cyclone center from NOAA GFS.

    All meteorological fields are Optional for the same reason as CycloneObservation:
    GFS may not have published the current cycle yet, or some fields may be unavailable
    for an ocean surface point.

    Units match the ERA5 training feature set (future model can align GFS→ERA5 with bias-correction).
    """

    model_config = {
        "json_schema_extra": {
            "example": {
                "status": "live",
                "gfs_run_utc": "2026-09-28T12:00:00Z",
                "sample_lat": 12.5,
                "sample_lon": 84.3,
                "u10": -3.2,
                "v10": 8.1,
                "t2m": 300.5,
                "d2m": 297.0,
                "msl": 98400.0,
                "sst": 301.2,
                "source": "noaa_gfs",
                "unavailable_fields": [],
                "error_detail": None,
            }
        }
    }

    status: str = Field(..., description="NWP data status: 'live' | 'degraded' | 'unavailable' | 'disabled'")
    gfs_run_utc: Optional[str] = Field(default=None, description="GFS forecast cycle time used (ISO-8601 UTC)")
    sample_lat: Optional[float] = Field(default=None, ge=-90.0, le=90.0, description="Latitude of sample point (°N)")
    sample_lon: Optional[float] = Field(default=None, ge=-180.0, le=180.0, description="Longitude of sample point (°E)")

    # Environmental fields (match ERA5 training feature set — see ml/data/era5_processor.py)
    u10: Optional[float] = Field(default=None, description="10-m U-wind component (m/s)")
    v10: Optional[float] = Field(default=None, description="10-m V-wind component (m/s)")
    t2m: Optional[float] = Field(default=None, description="2-m air temperature (K)")
    d2m: Optional[float] = Field(default=None, description="2-m dew point temperature (K)")
    msl: Optional[float] = Field(default=None, description="Mean sea level pressure (Pa)")
    sst: Optional[float] = Field(default=None, description="Sea surface temperature (K) — ocean only")

    source: str = Field(default="noaa_gfs", description="NWP data source identifier")
    unavailable_fields: List[str] = Field(
        default_factory=list,
        description="List of fields that could not be retrieved from GFS for this location/time",
    )
    error_detail: Optional[str] = Field(default=None, description="Fetch/parse warning message")


class LiveDataResponse(BaseModel):
    """Combined response payload for GET /api/live/latest.

    status values:
      "live"              — fresh data from both IMD/RSMC and NWP
      "no_active_cyclone" — no active NIO basin cyclone found (inter-season)
      "degraded"          — partial data (one source failed or fields missing)
      "stale"             — cached data past TTL returned because fresh fetch failed
      "disabled"          — LIVE_DATA_ENABLED=false in configuration
      "error"             — unexpected internal error (should be rare)

    cyclone is None when status is "no_active_cyclone" or "disabled".
    """

    model_config = {
        "json_schema_extra": {
            "example": {
                "status": "no_active_cyclone",
                "retrieved_at": "2026-09-28T12:00:00Z",
                "cache_ttl_seconds": 1800,
                "cyclone": None,
                "environment": {
                    "status": "degraded",
                    "gfs_run_utc": None,
                    "sample_lat": None,
                    "sample_lon": None,
                    "u10": None,
                    "v10": None,
                    "t2m": None,
                    "d2m": None,
                    "msl": None,
                    "sst": None,
                    "source": "noaa_gfs",
                    "unavailable_fields": ["u10", "v10", "t2m", "d2m", "msl", "sst"],
                    "error_detail": "Cyclone center location unknown — cannot sample environmental fields.",
                },
            }
        }
    }

    status: str = Field(
        ...,
        description=(
            "Overall live data status: 'live' | 'no_active_cyclone' | 'degraded' | "
            "'stale' | 'disabled' | 'error'"
        ),
    )
    retrieved_at: str = Field(..., description="ISO-8601 UTC timestamp of this response")
    cache_ttl_seconds: int = Field(..., description="Cache TTL in seconds used for this response")
    cyclone: Optional[CycloneObservation] = Field(
        default=None,
        description="Active cyclone observation — None if no active NIO cyclone",
    )
    environment: Optional[EnvironmentData] = Field(
        default=None,
        description="NRT environmental fields at cyclone center — None if live data is disabled",
    )
