"""Live data orchestrator — coordinates IMD/RSMC + NWP adapters with in-memory caching.

Responsibilities:
- Call imd_rsmc.fetch_latest_cyclone() and nwp.fetch_environment() in sequence.
- Cache the combined result for a configurable TTL (default 1800 s).
- Return stale cached data with status="stale" on upstream failure (better than error).
- Return a clean degraded response if both upstream and cache fail.
- NEVER crash FastAPI — all exceptions are caught and wrapped.

Thread safety:
- Python GIL provides adequate protection for this read-heavy workload with a
  simple dict-based cache. No threading.Lock is required for MVP.
  If asyncio concurrency is later introduced, replace with asyncio.Lock.

Cache structure:
  _cache = {
      "data": LiveDataResponse | None,
      "expires_at": float (time.monotonic()),
  }
"""

from __future__ import annotations

import logging
import time
from datetime import datetime, timezone
from typing import Optional

from backend.config import settings
from backend.schemas.live import (
    CycloneObservation,
    EnvironmentData,
    LiveDataResponse,
)
from backend.services.live.imd_rsmc import CycloneLiveData, fetch_latest_cyclone
from backend.services.live.nwp import EnvironmentLiveData, fetch_environment

logger = logging.getLogger(__name__)

# Module-level in-memory cache (simple dict, adequate for single-process FastAPI)
_cache: dict = {
    "data": None,
    "expires_at": 0.0,
}


class LiveService:
    """Orchestrates real-time cyclone and environmental data ingestion.

    Usage (singleton pattern mirrors PredictionService):
        from backend.services.live.live_service import live_service
        response = live_service.get_latest()
    """

    def __init__(self) -> None:
        self._ttl: float = float(settings.live_cache_ttl_seconds)
        self._timeout: float = float(settings.live_request_timeout_seconds)
        self._imd_enabled: bool = settings.imd_rsmc_enabled
        self._nwp_enabled: bool = settings.nwp_enabled
        self._nwp_provider: str = settings.nwp_provider
        self._live_enabled: bool = settings.live_data_enabled

    # ------------------------------------------------------------------ public

    def get_latest(self) -> LiveDataResponse:
        """Return combined live data response (from cache if valid, else fresh fetch).

        This method never raises. On all failures, returns a degraded LiveDataResponse.
        """
        if not self._live_enabled:
            return self._disabled_response()

        now = time.monotonic()
        cached = _cache.get("data")
        expires_at = _cache.get("expires_at", 0.0)

        if cached is not None and now < expires_at:
            logger.debug("Returning cached live data (TTL %.0fs remaining).", expires_at - now)
            return cached

        # Cache miss or expired — fetch fresh data
        try:
            fresh = self._fetch_fresh()
        except Exception as exc:
            logger.error("Unexpected error in LiveService._fetch_fresh(): %s", exc)
            if cached is not None:
                return self._mark_stale(cached)
            return self._error_response(str(exc))

        # On degraded fresh fetch, prefer returning stale cache if available
        if fresh.status == "degraded" and cached is not None:
            logger.info("Fresh fetch degraded; returning stale cached data.")
            return self._mark_stale(cached)

        # Update cache
        _cache["data"] = fresh
        _cache["expires_at"] = now + self._ttl
        return fresh

    def invalidate_cache(self) -> None:
        """Force the next get_latest() call to fetch fresh data."""
        _cache["data"] = None
        _cache["expires_at"] = 0.0
        logger.info("Live data cache invalidated.")

    # ----------------------------------------------------------------- private

    def _fetch_fresh(self) -> LiveDataResponse:
        """Fetch fresh IMD/RSMC + NWP data and return assembled LiveDataResponse."""
        retrieved_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

        # ── Step 1: Cyclone position from IMD/RSMC ──
        cyclone_raw: CycloneLiveData = fetch_latest_cyclone(
            timeout_seconds=self._timeout,
            enabled=self._imd_enabled,
        )

        # ── Step 2: Environment from NWP (only if cyclone location is known) ──
        cyclone_lat = cyclone_raw.latitude if cyclone_raw.status == "live" else None
        cyclone_lon = cyclone_raw.longitude if cyclone_raw.status == "live" else None

        env_raw: EnvironmentLiveData = fetch_environment(
            lat=cyclone_lat,
            lon=cyclone_lon,
            timeout_seconds=self._timeout,
            enabled=self._nwp_enabled,
            provider=self._nwp_provider,
        )

        # ── Step 3: Assemble Pydantic response ──
        cyclone_obs = self._map_cyclone(cyclone_raw)
        env_data = self._map_environment(env_raw)

        # Overall status: live only if both components are live; else degraded
        if cyclone_raw.status == "no_active_cyclone":
            overall_status = "no_active_cyclone"
        elif cyclone_raw.status == "live":
            overall_status = "live" if env_raw.status in ("live", "degraded") else "degraded"
        else:
            overall_status = "degraded"

        return LiveDataResponse(
            status=overall_status,
            retrieved_at=retrieved_at,
            cache_ttl_seconds=int(self._ttl),
            cyclone=cyclone_obs,
            environment=env_data,
        )

    @staticmethod
    def _map_cyclone(raw: CycloneLiveData) -> Optional[CycloneObservation]:
        """Convert CycloneLiveData dataclass to Pydantic CycloneObservation schema."""
        if raw.status == "no_active_cyclone":
            return None  # No active storm — return null cyclone block
        return CycloneObservation(
            name=raw.name,
            status=raw.status,
            source_timestamp=raw.source_timestamp,
            latitude=raw.latitude,
            longitude=raw.longitude,
            wind_knots=raw.wind_knots,
            pressure_hpa=raw.pressure_hpa,
            bulletin_id=raw.bulletin_id,
            source=raw.source,
            source_url=raw.source_url,
            error_detail=raw.error_detail,
        )

    @staticmethod
    def _map_environment(raw: EnvironmentLiveData) -> EnvironmentData:
        """Convert EnvironmentLiveData dataclass to Pydantic EnvironmentData schema."""
        return EnvironmentData(
            status=raw.status,
            gfs_run_utc=raw.gfs_run_utc,
            sample_lat=raw.sample_lat,
            sample_lon=raw.sample_lon,
            u10=raw.u10,
            v10=raw.v10,
            t2m=raw.t2m,
            d2m=raw.d2m,
            msl=raw.msl,
            sst=raw.sst,
            source=raw.source,
            unavailable_fields=raw.unavailable_fields or [],
            error_detail=raw.error_detail,
        )

    @staticmethod
    def _mark_stale(cached: LiveDataResponse) -> LiveDataResponse:
        """Return a copy of cached response with status='stale'."""
        return cached.model_copy(update={"status": "stale"})

    @staticmethod
    def _disabled_response() -> LiveDataResponse:
        retrieved_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        return LiveDataResponse(
            status="disabled",
            retrieved_at=retrieved_at,
            cache_ttl_seconds=0,
            cyclone=None,
            environment=EnvironmentData(
                status="disabled",
                source="noaa_gfs",
                unavailable_fields=["u10", "v10", "t2m", "d2m", "msl", "sst"],
                error_detail="Live data ingestion is disabled (LIVE_DATA_ENABLED=false).",
            ),
        )

    @staticmethod
    def _error_response(detail: str) -> LiveDataResponse:
        retrieved_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        return LiveDataResponse(
            status="error",
            retrieved_at=retrieved_at,
            cache_ttl_seconds=0,
            cyclone=None,
            environment=EnvironmentData(
                status="error",
                source="noaa_gfs",
                unavailable_fields=["u10", "v10", "t2m", "d2m", "msl", "sst"],
                error_detail=detail,
            ),
        )


# Global singleton (mirrors pattern of PredictionService)
live_service = LiveService()
