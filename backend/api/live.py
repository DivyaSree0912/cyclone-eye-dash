"""FastAPI router for live cyclone and environmental data ingestion endpoint."""

from __future__ import annotations

from fastapi import APIRouter
from backend.schemas.live import LiveDataResponse
from backend.services.live.live_service import live_service

router = APIRouter(prefix="/live", tags=["Live Data"])


@router.get(
    "/latest",
    response_model=LiveDataResponse,
    summary="Latest live cyclone and NWP environmental data",
    description=(
        "Returns the most recent live cyclone advisory from IMD/RSMC New Delhi "
        "and near-real-time environmental fields from NOAA GFS, sampled at the "
        "cyclone center. Results are cached for the configured TTL "
        "(default 1800 s / 30 min).\n\n"
        "**Status semantics:**\n"
        "- `live` — fresh data from both sources\n"
        "- `no_active_cyclone` — no active North Indian Ocean cyclone found\n"
        "- `degraded` — one or more upstream sources failed; partial data returned\n"
        "- `stale` — cached data past TTL returned because fresh fetch failed\n"
        "- `disabled` — LIVE_DATA_ENABLED=false in server configuration\n\n"
        "**Important:** This endpoint does NOT run model inference. "
        "It is a raw data ingestion layer only. "
        "The existing baseline model (`POST /api/predict`) operates independently."
    ),
)
def get_live_latest() -> LiveDataResponse:
    """Fetch or return cached live cyclone advisory and NWP environment data.

    This endpoint never returns 5xx. All upstream failures result in a
    degraded/stale LiveDataResponse rather than an exception.
    """
    return live_service.get_latest()
