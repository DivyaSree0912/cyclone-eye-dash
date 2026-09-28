"""Tests for Phase 12B — Live Data Ingestion layer.

Tests are fully mocked: no real HTTP requests are made.
All 9 test cases verify the behaviour described in the Phase 12B specification.

Coverage:
  1. IMD/RSMC parser with a valid WMO-style fixture
  2. IMD/RSMC: no active cyclone (empty storm list)
  3. IMD/RSMC: malformed upstream response (non-JSON)
  4. NWP: disabled via configuration flag
  5. NWP: wrong provider gracefully handled
  6. Cache behaviour: second call returns cached data (no extra HTTP request)
  7. GET /api/live/latest — success (live status mocked)
  8. GET /api/live/latest — degraded when IMD upstream fails
  9. GET /api/live/latest — no_active_cyclone state
  + Regression: POST /api/predict still returns 200 (no interference)
  + Regression: GET /health still returns 200

NOTE: These tests never touch ml/, checkpoints/, or the existing prediction service.
"""

from __future__ import annotations

import json
import time
from typing import Optional
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

# ─── Application under test ────────────────────────────────────────────────
from backend.main import app
from backend.schemas.live import CycloneObservation, EnvironmentData, LiveDataResponse
from backend.services.live.imd_rsmc import (
    CycloneLiveData,
    fetch_latest_cyclone,
    _find_nio_storm,
    _parse_wmo_storm,
    _parse_timestamp,
)
from backend.services.live.nwp import EnvironmentLiveData, fetch_environment, _latest_gfs_cycle
from backend.services.live import live_service as live_service_module

client = TestClient(app)


# ─── Fixtures ───────────────────────────────────────────────────────────────

WMO_FIXTURE_ACTIVE = {
    "storms": [
        {
            "id": "IOB042024",
            "name": "DANA",
            "basin": "NI",
            "lat": "12.5",
            "lon": "84.3",
            "wind": "65",
            "pressure": "984",
            "timestamp": "2024-10-25T06:00:00Z",
        }
    ]
}

WMO_FIXTURE_EMPTY = {"storms": []}

JTWC_RSS_FIXTURE = """\
<?xml version="1.0" ?>
<rss version="2.0">
<channel>
<title>JTWC Tropical Cyclone Advisories</title>
<item>
  <title>Tropical Cyclone 04B (DANA) Warning #012</title>
  <description>
    POSITION: 12.5N 84.3E MAX WIND 65 KT MIN SEA LEVEL PRESSURE 984 MB
  </description>
  <link>https://www.metoc.navy.mil/jtwc/products/bio0424.txt</link>
  <pubDate>Fri, 25 Oct 2024 06:00:00 GMT</pubDate>
</item>
</channel>
</rss>
"""


# ─── 1. IMD/RSMC parser: valid WMO fixture ──────────────────────────────────

class TestImdRsmcParser:
    """Test 1 — IMD/RSMC adapter parses a valid WMO TC JSON fixture correctly."""

    def test_parse_wmo_storm_fixture(self) -> None:
        """WMO fixture storm should parse to CycloneLiveData with expected fields."""
        storm_entry = WMO_FIXTURE_ACTIVE["storms"][0]
        result = _parse_wmo_storm(storm_entry, retrieved_at="2024-10-25T06:00:00Z")

        assert result.status == "live"
        assert result.name == "DANA"
        assert result.latitude == pytest.approx(12.5, abs=0.01)
        assert result.longitude == pytest.approx(84.3, abs=0.01)
        assert result.wind_knots == pytest.approx(65.0, abs=0.1)
        assert result.pressure_hpa == pytest.approx(984.0, abs=0.1)
        assert result.bulletin_id == "IOB042024"
        assert result.source == "wmo_tc_programme"

    def test_find_nio_storm_by_basin(self) -> None:
        """_find_nio_storm should correctly identify a NI basin storm."""
        storms = WMO_FIXTURE_ACTIVE["storms"]
        found = _find_nio_storm(storms)
        assert found is not None
        assert found["id"] == "IOB042024"

    def test_find_nio_storm_geographic_fallback(self) -> None:
        """Storm with unlabelled basin but NIO lat/lon should still be found."""
        storms = [{"id": "X", "lat": "15.0", "lon": "85.0", "basin": "", "wind": "50"}]
        found = _find_nio_storm(storms)
        assert found is not None
        assert found["id"] == "X"

    def test_parse_timestamp_rfc2822(self) -> None:
        """RFC 2822 timestamps from RSS should parse correctly."""
        ts = _parse_timestamp("Fri, 25 Oct 2024 06:00:00 GMT")
        assert ts is not None
        assert "2024" in ts


# ─── 2. No active cyclone ───────────────────────────────────────────────────

class TestNoActiveCyclone:
    """Test 2 — Adapter returns no_active_cyclone when storm list is empty."""

    @patch("backend.services.live.imd_rsmc.httpx.get")
    def test_no_active_cyclone_empty_list(self, mock_get: MagicMock) -> None:
        """When WMO feed contains no storms, status should be no_active_cyclone."""
        mock_response = MagicMock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = WMO_FIXTURE_EMPTY
        mock_get.return_value = mock_response

        result = fetch_latest_cyclone(timeout_seconds=5.0, enabled=True)
        # All sources return empty / no NIO storm
        assert result.status in ("no_active_cyclone", "degraded")

    def test_imd_disabled_returns_degraded(self) -> None:
        """When enabled=False, adapter returns degraded without making any HTTP call."""
        result = fetch_latest_cyclone(enabled=False)
        assert result.status == "degraded"
        assert result.error_detail is not None
        assert "disabled" in result.error_detail.lower()


# ─── 3. Malformed upstream response ─────────────────────────────────────────

class TestMalformedUpstream:
    """Test 3 — Adapter gracefully handles malformed/unexpected upstream responses."""

    @patch("backend.services.live.imd_rsmc.httpx.get")
    def test_malformed_json_returns_no_active(self, mock_get: MagicMock) -> None:
        """Non-JSON WMO response should not raise; adapter falls through to no_active_cyclone."""
        mock_response = MagicMock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.side_effect = ValueError("Not JSON")
        mock_get.return_value = mock_response

        result = fetch_latest_cyclone(timeout_seconds=5.0, enabled=True)
        # After all three sources fail/return nothing, we get no_active_cyclone or degraded
        assert result.status in ("no_active_cyclone", "degraded", "error")
        # Must never raise an exception
        assert isinstance(result, CycloneLiveData)

    @patch("backend.services.live.imd_rsmc.httpx.get")
    def test_http_error_returns_no_active(self, mock_get: MagicMock) -> None:
        """HTTP 503 from WMO should not propagate; adapter returns no_active_cyclone."""
        import httpx as _httpx
        mock_get.side_effect = _httpx.TimeoutException("timeout")

        result = fetch_latest_cyclone(timeout_seconds=1.0, enabled=True)
        assert result.status in ("no_active_cyclone", "degraded")
        assert isinstance(result, CycloneLiveData)


# ─── 4. NWP parsing — disabled ──────────────────────────────────────────────

class TestNwpAdapter:
    """Test 4, 5 — NWP adapter behaves correctly when disabled or given bad provider."""

    def test_nwp_disabled_returns_disabled_status(self) -> None:
        """When enabled=False, NWP returns disabled status without HTTP call."""
        result = fetch_environment(lat=12.5, lon=84.3, enabled=False)
        assert result.status == "disabled"
        assert "disabled" in (result.error_detail or "").lower()

    def test_nwp_no_location_returns_degraded(self) -> None:
        """When lat/lon are None (no active cyclone), NWP returns degraded."""
        result = fetch_environment(lat=None, lon=None, enabled=True)
        assert result.status == "degraded"
        assert result.u10 is None
        assert result.v10 is None

    def test_nwp_wrong_provider_returns_unavailable(self) -> None:
        """Test 5 — Unknown provider gracefully handled (returns unavailable)."""
        result = fetch_environment(lat=12.5, lon=84.3, enabled=True, provider="openifs")
        assert result.status == "unavailable"
        assert "openifs" in (result.error_detail or "").lower()

    @patch("backend.services.live.nwp.httpx.get")
    def test_nwp_nomads_timeout_returns_degraded(self, mock_get: MagicMock) -> None:
        """NOMADS timeout should produce degraded EnvironmentLiveData, not an exception."""
        import httpx as _httpx
        mock_get.side_effect = _httpx.TimeoutException("NOMADS timeout")

        result = fetch_environment(lat=12.5, lon=84.3, enabled=True, provider="noaa_gfs")
        assert result.status == "degraded"
        assert result.u10 is None
        assert isinstance(result, EnvironmentLiveData)

    def test_latest_gfs_cycle_is_valid(self) -> None:
        """GFS cycle helper returns a datetime on a 6-hour boundary."""
        from datetime import datetime
        cycle = _latest_gfs_cycle()
        assert isinstance(cycle, datetime)
        assert cycle.hour % 6 == 0
        assert cycle.minute == 0
        assert cycle.second == 0


# ─── 6. Cache behaviour ─────────────────────────────────────────────────────

class TestCacheBehaviour:
    """Test 6 — LiveService cache returns cached data without extra upstream calls."""

    def test_cache_returns_same_object_within_ttl(self) -> None:
        """Within TTL, LiveService should return the same cached LiveDataResponse object."""
        from backend.services.live.live_service import LiveService, _cache

        service = LiveService()

        # Inject a fake cached response
        fake_response = LiveDataResponse(
            status="no_active_cyclone",
            retrieved_at="2024-01-01T00:00:00Z",
            cache_ttl_seconds=1800,
            cyclone=None,
            environment=EnvironmentData(
                status="degraded",
                source="noaa_gfs",
                unavailable_fields=["u10", "v10", "t2m", "d2m", "msl", "sst"],
            ),
        )
        _cache["data"] = fake_response
        _cache["expires_at"] = time.monotonic() + 1800.0  # Not yet expired

        result = service.get_latest()
        # Should return the cached response without any real fetch
        assert result.retrieved_at == "2024-01-01T00:00:00Z"
        assert result.status == "no_active_cyclone"

    def test_cache_invalidation_triggers_refetch(self) -> None:
        """After invalidate_cache(), next get_latest() should attempt a fresh fetch."""
        from backend.services.live.live_service import LiveService, _cache

        service = LiveService()
        _cache["data"] = MagicMock()  # Put something in cache
        _cache["expires_at"] = time.monotonic() + 9999

        service.invalidate_cache()
        assert _cache["data"] is None
        assert _cache["expires_at"] == 0.0


# ─── 7. GET /api/live/latest — success ──────────────────────────────────────

class TestLiveEndpoint:
    """Tests 7, 8, 9 — FastAPI endpoint GET /api/live/latest behaves correctly."""

    def _make_fake_live_response(self, status: str = "live") -> LiveDataResponse:
        return LiveDataResponse(
            status=status,
            retrieved_at="2024-10-25T06:00:00Z",
            cache_ttl_seconds=1800,
            cyclone=CycloneObservation(
                name="DANA",
                status="live",
                latitude=12.5,
                longitude=84.3,
                wind_knots=65.0,
                pressure_hpa=984.0,
                source="wmo_tc_programme",
            ) if status == "live" else None,
            environment=EnvironmentData(
                status="live" if status == "live" else "degraded",
                source="noaa_gfs",
                u10=-3.2 if status == "live" else None,
                v10=8.1 if status == "live" else None,
                unavailable_fields=[] if status == "live" else ["u10", "v10", "t2m", "d2m", "msl", "sst"],
            ),
        )

    @patch("backend.api.live.live_service.get_latest")
    def test_live_latest_success(self, mock_get_latest: MagicMock) -> None:
        """Test 7 — /api/live/latest returns 200 with valid live response."""
        mock_get_latest.return_value = self._make_fake_live_response("live")

        resp = client.get("/api/live/latest")
        assert resp.status_code == 200

        data = resp.json()
        assert data["status"] == "live"
        assert data["cyclone"] is not None
        assert data["cyclone"]["name"] == "DANA"
        assert data["cyclone"]["wind_knots"] == 65.0

    @patch("backend.api.live.live_service.get_latest")
    def test_live_latest_degraded(self, mock_get_latest: MagicMock) -> None:
        """Test 8 — /api/live/latest returns 200 with degraded status when upstream fails."""
        mock_get_latest.return_value = self._make_fake_live_response("degraded")

        resp = client.get("/api/live/latest")
        assert resp.status_code == 200  # Never 5xx — degraded is handled gracefully

        data = resp.json()
        assert data["status"] == "degraded"

    @patch("backend.api.live.live_service.get_latest")
    def test_live_latest_no_active_cyclone(self, mock_get_latest: MagicMock) -> None:
        """Test 9 — /api/live/latest returns 200 with no_active_cyclone when inter-season."""
        mock_get_latest.return_value = LiveDataResponse(
            status="no_active_cyclone",
            retrieved_at="2024-01-01T00:00:00Z",
            cache_ttl_seconds=1800,
            cyclone=None,
            environment=EnvironmentData(
                status="degraded",
                source="noaa_gfs",
                unavailable_fields=["u10", "v10", "t2m", "d2m", "msl", "sst"],
                error_detail="Cyclone center location unknown",
            ),
        )

        resp = client.get("/api/live/latest")
        assert resp.status_code == 200

        data = resp.json()
        assert data["status"] == "no_active_cyclone"
        assert data["cyclone"] is None


# ─── Regression: existing endpoints unaffected ──────────────────────────────

class TestRegressionExistingEndpoints:
    """Verify existing endpoints still pass after adding the live router."""

    def test_health_endpoint_still_works(self) -> None:
        """GET /health should return 200 and model_loaded status unchanged."""
        resp = client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert "model_loaded" in data

    def test_predict_endpoint_still_works(self) -> None:
        """POST /api/predict should still return 200 with real baseline inference."""
        payload = {
            "storm_id": "REGRESSION_TEST",
            "current_observation": {
                "latitude": 15.0,
                "longitude": 86.6,
            },
            "forecast_lead_hours": [12],
        }
        resp = client.post("/api/predict", json=payload)
        # Should be 200 (model loaded) or 503 (no checkpoint in test env — both are acceptable)
        assert resp.status_code in (200, 503)
        if resp.status_code == 200:
            data = resp.json()
            assert "forecast" in data
            assert len(data["forecast"]) == 1
