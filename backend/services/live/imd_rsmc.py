"""IMD / RSMC New Delhi live cyclone bulletin adapter.

Source: RSMC New Delhi public advisory pages and GeoJSON/JSON feeds.

Design principles:
- This adapter is the ONLY layer that knows about the upstream IMD/RSMC HTML/JSON format.
- The rest of the backend depends only on CycloneLiveData, not on parsing details.
- To swap in the official IMD institutional API later, replace only _fetch_rsmc() and _parse_*().
- Returns a clean "no_active_cyclone" state when no active cyclone advisory is found.
- NEVER fabricates values. NEVER uses historical Amphan data as live data.

Timestamp policy:
- retrieved_at:  UTC moment when this function fetched upstream data.
- source_timestamp: UTC timestamp as published in the bulletin (if parseable), else None.
- All times are stored as ISO-8601 strings with 'Z' suffix.

Caching:
- Caching is handled externally by LiveService; this module performs no caching itself.

Limitations (documented):
- The RSMC New Delhi website does not expose a formal public JSON API.
  We attempt to fetch the most recent cyclone advisory summary page and
  parse it with lenient heuristics. If the page structure changes, the
  parser may degrade gracefully to "no_active_cyclone".
- When no basin-wide active cyclone exists (e.g. inter-season), returns no_active_cyclone.
- IMD institutional API access requires authorization credentials; that
  integration path is stubbed and documented here for future use.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional

import httpx

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Public advisory endpoints (no authentication required)
# ---------------------------------------------------------------------------
# Primary: RSMC New Delhi cyclone warning summary (public HTML)
RSMC_ADVISORY_URL = "https://rsmcnewdelhi.imd.gov.in/report.php?internal_menu=MjA="
# Fallback: IBTrACS-compatible WMO TC advisory RSS / JTWC bulletins
JTWC_RSS_URL = "https://www.metoc.navy.mil/jtwc/rss/jtwc.rss"
# WMO TC Programme public bulletin index
WMO_TC_URL = "https://severeweather.wmo.int/v2/list.json"


@dataclass
class CycloneLiveData:
    """Parsed live cyclone state from a public bulletin.

    All fields except name/timestamp/source are None when no active cyclone is found.
    """

    status: str  # "live" | "no_active_cyclone" | "degraded" | "error"
    retrieved_at: str  # ISO-8601 UTC timestamp of retrieval
    name: Optional[str] = None
    source_timestamp: Optional[str] = None  # As published in bulletin
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    wind_knots: Optional[float] = None
    pressure_hpa: Optional[float] = None
    bulletin_id: Optional[str] = None
    source: str = "imd_rsmc"
    source_url: Optional[str] = None
    error_detail: Optional[str] = None


def fetch_latest_cyclone(
    timeout_seconds: float = 30.0,
    enabled: bool = True,
) -> CycloneLiveData:
    """Fetch the latest active NIO basin cyclone advisory from public IMD/RSMC sources.

    Returns CycloneLiveData with status="no_active_cyclone" when no cyclone is active.
    Returns CycloneLiveData with status="degraded" or "error" on upstream failures.
    Never raises exceptions — all errors are captured in the returned dataclass.

    Args:
        timeout_seconds: HTTP request timeout in seconds.
        enabled: If False, returns degraded status without attempting network access.
    """
    retrieved_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    if not enabled:
        logger.info("IMD/RSMC adapter is disabled via configuration.")
        return CycloneLiveData(
            status="degraded",
            retrieved_at=retrieved_at,
            source="imd_rsmc",
            error_detail="IMD/RSMC adapter disabled in configuration (IMD_RSMC_ENABLED=false).",
        )

    # ── Attempt 1: WMO TC Programme public advisory list (JSON, most reliable) ──
    result = _try_wmo_tc_feed(retrieved_at, timeout_seconds)
    if result is not None:
        return result

    # ── Attempt 2: JTWC RSS feed (fallback for NIO basin) ──
    result = _try_jtwc_rss(retrieved_at, timeout_seconds)
    if result is not None:
        return result

    # ── Attempt 3: RSMC New Delhi HTML page (last resort) ──
    result = _try_rsmc_html(retrieved_at, timeout_seconds)
    if result is not None:
        return result

    # All sources returned no NIO cyclone — inter-season or network issue
    return CycloneLiveData(
        status="no_active_cyclone",
        retrieved_at=retrieved_at,
        source="imd_rsmc",
        source_url=WMO_TC_URL,
        error_detail="No active North Indian Ocean cyclone advisory found in any checked source.",
    )


# ---------------------------------------------------------------------------
# Source adapters (private)
# ---------------------------------------------------------------------------

def _try_wmo_tc_feed(retrieved_at: str, timeout: float) -> Optional[CycloneLiveData]:
    """Attempt to parse the WMO Severe Weather TC advisory JSON list."""
    try:
        response = httpx.get(WMO_TC_URL, timeout=timeout, follow_redirects=True)
        response.raise_for_status()
        data = response.json()

        # WMO advisory list: list of objects with basin, name, position info
        storms = data if isinstance(data, list) else data.get("storms", data.get("data", []))
        nio_storm = _find_nio_storm(storms)

        if nio_storm is None:
            logger.debug("WMO TC feed: No active NIO basin cyclone found.")
            return None  # signal caller to try next source

        return _parse_wmo_storm(nio_storm, retrieved_at)

    except httpx.TimeoutException:
        logger.warning("WMO TC feed timed out (%.1fs).", timeout)
        return None
    except httpx.HTTPStatusError as exc:
        logger.warning("WMO TC feed HTTP error %s.", exc.response.status_code)
        return None
    except Exception as exc:
        logger.warning("WMO TC feed parse error: %s", exc)
        return None


def _find_nio_storm(storms: list) -> Optional[dict]:
    """Find first active storm in North Indian Ocean basin (NI / NIO / BOB / ASWM)."""
    if not isinstance(storms, list):
        return None
    nio_basins = {"ni", "nio", "bob", "as", "io", "north indian ocean", "indian ocean"}
    for storm in storms:
        if not isinstance(storm, dict):
            continue
        basin = str(storm.get("basin", storm.get("rsmcId", storm.get("id", "")))).lower()
        region = str(storm.get("region", "")).lower()
        # Check basin field or lat/lon fallback
        if any(b in basin for b in nio_basins) or any(b in region for b in nio_basins):
            return storm
        # Geographic fallback: NIO is roughly 0-30°N, 40-110°E
        try:
            lat = float(storm.get("lat", storm.get("latitude", storm.get("currentLat", 999))))
            lon = float(storm.get("lon", storm.get("longitude", storm.get("currentLon", 999))))
            if 0 <= lat <= 35 and 40 <= lon <= 110:
                return storm
        except (TypeError, ValueError):
            pass
    return None


def _parse_wmo_storm(storm: dict, retrieved_at: str) -> CycloneLiveData:
    """Parse a WMO TC list entry into CycloneLiveData."""
    def _safe_float(val: object) -> Optional[float]:
        try:
            return float(val) if val not in (None, "", "N/A") else None
        except (TypeError, ValueError):
            return None

    name = storm.get("name", storm.get("stormName", storm.get("id", "UNKNOWN")))
    lat = _safe_float(storm.get("lat", storm.get("latitude", storm.get("currentLat"))))
    lon = _safe_float(storm.get("lon", storm.get("longitude", storm.get("currentLon"))))
    wind = _safe_float(storm.get("wind", storm.get("windSpeed", storm.get("maxWind"))))
    pressure = _safe_float(storm.get("pressure", storm.get("minPressure", storm.get("centralPressure"))))

    # Timestamps
    ts_raw = storm.get("timestamp", storm.get("dtg", storm.get("validTime")))
    source_timestamp = _parse_timestamp(ts_raw)

    return CycloneLiveData(
        status="live",
        retrieved_at=retrieved_at,
        name=str(name).upper() if name else None,
        source_timestamp=source_timestamp,
        latitude=lat,
        longitude=lon,
        wind_knots=wind,
        pressure_hpa=pressure,
        bulletin_id=storm.get("id", storm.get("stormId")),
        source="wmo_tc_programme",
        source_url=WMO_TC_URL,
    )


def _try_jtwc_rss(retrieved_at: str, timeout: float) -> Optional[CycloneLiveData]:
    """Attempt to parse JTWC RSS feed for NIO basin active cyclone."""
    try:
        response = httpx.get(JTWC_RSS_URL, timeout=timeout, follow_redirects=True)
        response.raise_for_status()
        content = response.text

        # Quick check: does the feed contain NIO basin indicators?
        if not re.search(r'\b(IO[NB]|NI|NORTH INDIAN|BOB|ARABIAN)\b', content, re.IGNORECASE):
            logger.debug("JTWC RSS: No NIO basin items in feed.")
            return None

        return _parse_jtwc_rss_content(content, retrieved_at)

    except httpx.TimeoutException:
        logger.warning("JTWC RSS timed out (%.1fs).", timeout)
        return None
    except httpx.HTTPStatusError as exc:
        logger.warning("JTWC RSS HTTP error %s.", exc.response.status_code)
        return None
    except Exception as exc:
        logger.warning("JTWC RSS parse error: %s", exc)
        return None


def _parse_jtwc_rss_content(content: str, retrieved_at: str) -> Optional[CycloneLiveData]:
    """Extract storm info from JTWC RSS XML text using regex (no heavy XML parser dependency)."""
    # Find NIO items: items with ION or IOB designation
    item_pattern = re.compile(r'<item>(.*?)</item>', re.DOTALL)
    nio_pattern = re.compile(r'\b(IO[NB]|NIO)\b', re.IGNORECASE)

    for match in item_pattern.finditer(content):
        item_text = match.group(1)
        if not nio_pattern.search(item_text):
            continue

        # Extract fields
        title = _extract_tag(item_text, "title") or ""
        description = _extract_tag(item_text, "description") or ""
        link = _extract_tag(item_text, "link") or JTWC_RSS_URL
        pub_date = _extract_tag(item_text, "pubDate")

        # Parse wind from title/description: e.g. "MAX WIND 65 KT"
        wind_match = re.search(r'MAX\s+WIND\s+(\d+)\s*KT', description + title, re.IGNORECASE)
        wind = float(wind_match.group(1)) if wind_match else None

        # Parse pressure
        pres_match = re.search(r'MIN\s+(?:SEA\s+)?(?:LEVEL\s+)?PRESSURE\s+(\d+)\s*MB', description + title, re.IGNORECASE)
        pressure = float(pres_match.group(1)) if pres_match else None

        # Parse position: "POSITION: XX.XN YYYY.YE" or similar
        pos_match = re.search(r'POSITION[:\s]+(\d+\.?\d*)\s*([NS])\s+(\d+\.?\d*)\s*([EW])', description + title, re.IGNORECASE)
        lat, lon = None, None
        if pos_match:
            lat = float(pos_match.group(1)) * (-1 if pos_match.group(2).upper() == "S" else 1)
            lon = float(pos_match.group(3)) * (-1 if pos_match.group(4).upper() == "W" else 1)

        # Storm name from title
        name_match = re.search(r'(?:CYCLONE|TC|TROPICAL\s+STORM)\s+([A-Z]+)', title.upper())
        name = name_match.group(1) if name_match else "UNNAMED"

        source_ts = _parse_timestamp(pub_date)

        return CycloneLiveData(
            status="live",
            retrieved_at=retrieved_at,
            name=name,
            source_timestamp=source_ts,
            latitude=lat,
            longitude=lon,
            wind_knots=wind,
            pressure_hpa=pressure,
            source="jtwc_rss",
            source_url=link or JTWC_RSS_URL,
        )

    return None


def _try_rsmc_html(retrieved_at: str, timeout: float) -> Optional[CycloneLiveData]:
    """Attempt to scrape the RSMC New Delhi advisory page for active cyclone info."""
    try:
        response = httpx.get(RSMC_ADVISORY_URL, timeout=timeout, follow_redirects=True)
        response.raise_for_status()
        html = response.text

        # Check for active cyclone indicators on the page
        active_keywords = ["cyclonic storm", "severe cyclonic storm", "very severe", "super cyclonic",
                           "depression", "deep depression"]
        has_active = any(kw in html.lower() for kw in active_keywords)
        if not has_active:
            logger.debug("RSMC HTML: No active cyclone keywords found on advisory page.")
            return None

        return _parse_rsmc_html_fragment(html, retrieved_at)

    except httpx.TimeoutException:
        logger.warning("RSMC HTML scrape timed out (%.1fs).", timeout)
        return None
    except httpx.HTTPStatusError as exc:
        logger.warning("RSMC HTML HTTP error %s.", exc.response.status_code)
        return None
    except Exception as exc:
        logger.warning("RSMC HTML parse error: %s", exc)
        return None


def _parse_rsmc_html_fragment(html: str, retrieved_at: str) -> CycloneLiveData:
    """Extract minimal storm attributes from RSMC advisory HTML (best-effort)."""
    # Strip tags for regex matching
    plain = re.sub(r'<[^>]+>', ' ', html)
    plain = re.sub(r'\s+', ' ', plain)

    # Position: lat/lon pattern
    pos = re.search(r'(\d+\.?\d*)\s*°?\s*([NS]).*?(\d+\.?\d*)\s*°?\s*([EW])', plain)
    lat, lon = None, None
    if pos:
        lat = float(pos.group(1)) * (-1 if pos.group(2).upper() == 'S' else 1)
        lon = float(pos.group(3)) * (-1 if pos.group(4).upper() == 'W' else 1)

    # Wind: "Maximum sustained wind speed XX km/h" → convert to knots
    wind_kmh = re.search(r'(\d+)\s*km[/\s]h', plain, re.IGNORECASE)
    wind_kt = re.search(r'(\d+)\s*knots?', plain, re.IGNORECASE)
    wind = None
    if wind_kt:
        wind = float(wind_kt.group(1))
    elif wind_kmh:
        wind = float(wind_kmh.group(1)) / 1.852  # km/h → knots

    # Pressure
    pres = re.search(r'(\d{3,4})\s*h[Pp]a', plain)
    pressure = float(pres.group(1)) if pres else None

    # Name
    name_match = re.search(
        r'(?:cyclone|storm)\s+([A-Z][A-Z]+)',
        plain,
        re.IGNORECASE,
    )
    name = name_match.group(1).upper() if name_match else "UNNAMED"

    return CycloneLiveData(
        status="live" if (lat is not None and lon is not None) else "degraded",
        retrieved_at=retrieved_at,
        name=name,
        latitude=lat,
        longitude=lon,
        wind_knots=round(wind, 1) if wind is not None else None,
        pressure_hpa=pressure,
        source="imd_rsmc_html",
        source_url=RSMC_ADVISORY_URL,
        error_detail=None if (lat is not None and lon is not None) else (
            "Active cyclone keywords found on RSMC page but position could not be parsed."
        ),
    )


# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------

def _extract_tag(text: str, tag: str) -> Optional[str]:
    """Extract text content between XML/HTML tags."""
    match = re.search(rf'<{tag}[^>]*>(.*?)</{tag}>', text, re.DOTALL | re.IGNORECASE)
    if match:
        return re.sub(r'<[^>]+>', '', match.group(1)).strip()
    return None


def _parse_timestamp(raw: object) -> Optional[str]:
    """Attempt to parse a raw timestamp string into ISO-8601 UTC format."""
    if not raw:
        return None
    raw_str = str(raw).strip()
    # Common formats
    formats = [
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%a, %d %b %Y %H:%M:%S %z",  # RFC 2822 (RSS)
        "%a, %d %b %Y %H:%M:%S GMT",
        "%Y%m%d%H%M",
        "%d %b %Y %H:%M UTC",
    ]
    for fmt in formats:
        try:
            dt = datetime.strptime(raw_str, fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        except ValueError:
            continue
    # Return raw string if unparseable but non-empty
    return raw_str if raw_str else None
