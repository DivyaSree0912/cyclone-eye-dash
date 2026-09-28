# Live Data Ingestion — Phase 12B

## Overview

This document describes the **live data ingestion layer** added in Phase 12B of the
MoES Cyclone AI Predictor (SIH26070).

**Scope of this phase:**
- A new isolated backend module that fetches real-time cyclone advisory data from
  IMD/RSMC New Delhi and near-real-time environmental data from NOAA GFS open data.
- A new FastAPI endpoint: `GET /api/live/latest`
- Robust error handling, in-memory caching, and graceful degradation.

**Explicitly out of scope for this phase:**
- Connecting live data to the baseline ML model for live inference.
- WebSocket streaming or server-sent events.
- Frontend live data widgets (React components).
- INSAT-3D NRT satellite data ingestion.
- IMD institutional API authentication (requires official credentials).
- ECMWF Open Data NWP (future provider option).

---

## Architecture

```
GET /api/live/latest
        │
        ▼
  backend/api/live.py          ← FastAPI router
        │
        ▼
  backend/services/live/live_service.py   ← Orchestrator + cache
       ├── backend/services/live/imd_rsmc.py    ← IMD/RSMC bulletin adapter
       └── backend/services/live/nwp.py         ← NOAA GFS NWP adapter
        │
        ▼
  backend/schemas/live.py       ← Pydantic v2 response schemas
```

### Data Sources

| Source | Type | Auth | URL |
|--------|------|------|-----|
| WMO TC Programme | JSON list | None | `https://severeweather.wmo.int/v2/list.json` |
| JTWC RSS | XML RSS | None | `https://www.metoc.navy.mil/jtwc/rss/jtwc.rss` |
| RSMC New Delhi HTML | HTML scrape | None | `https://rsmcnewdelhi.imd.gov.in/report.php?internal_menu=MjA=` |
| NOAA GFS NOMADS | GRIB2 filter | None | `https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl` |

All sources are public and require no authentication.

---

## Endpoint

### `GET /api/live/latest`

Returns the most recent live cyclone advisory and near-real-time environmental fields.

**Response schema:** `LiveDataResponse`

```json
{
  "status": "no_active_cyclone",
  "retrieved_at": "2026-09-28T12:00:00Z",
  "cache_ttl_seconds": 1800,
  "cyclone": null,
  "environment": {
    "status": "degraded",
    "gfs_run_utc": null,
    "sample_lat": null,
    "sample_lon": null,
    "u10": null,
    "v10": null,
    "t2m": null,
    "d2m": null,
    "msl": null,
    "sst": null,
    "source": "noaa_gfs",
    "unavailable_fields": ["u10", "v10", "t2m", "d2m", "msl", "sst"],
    "error_detail": "Cyclone center location unknown — cannot sample environmental fields."
  }
}
```

**Status values:**

| `status` | Meaning |
|----------|---------|
| `live` | Fresh data from both IMD/RSMC and NWP sources |
| `no_active_cyclone` | No active NIO basin cyclone found (inter-season or none current) |
| `degraded` | One or more upstream sources failed; partial or no data returned |
| `stale` | Fresh fetch failed; stale cached data returned |
| `disabled` | `LIVE_DATA_ENABLED=false` in server configuration |
| `error` | Unexpected internal error (should be rare) |

**This endpoint never returns 5xx.** All upstream failures result in a 200 response
with an appropriate `status` value and `error_detail` fields.

---

## IMD/RSMC Adapter (`imd_rsmc.py`)

Fetches North Indian Ocean (NIO) basin cyclone advisories from three public sources,
in priority order:

1. **WMO TC Programme JSON** (`https://severeweather.wmo.int/v2/list.json`) — most reliable
2. **JTWC RSS feed** (`https://www.metoc.navy.mil/jtwc/rss/jtwc.rss`) — NIO basin fallback
3. **RSMC New Delhi HTML** (advisory page) — last resort scrape

### No Active Cyclone

When no advisory is found in any source (typical during inter-season periods), returns:
```python
CycloneLiveData(status="no_active_cyclone", ...)
```

This maps to a `null` `cyclone` field in the API response.

### Limitations

- RSMC New Delhi does not publish a formal public JSON API. The HTML scraper may
  produce imprecise results if the advisory page HTML structure changes.
- When the official IMD institutional API credentials become available, replace
  `_try_rsmc_html()` with the authenticated endpoint call.

---

## NWP Adapter (`nwp.py`)

Downloads a small geographic subset of the NOAA GFS 0.25° global forecast (f000 = analysis)
from the NOMADS filter API. Parses the GRIB2 file using `cfgrib` + `eccodes`.

### Fields

| Field | Description | Unit |
|-------|-------------|------|
| `u10` | 10-m U-wind component | m/s |
| `v10` | 10-m V-wind component | m/s |
| `t2m` | 2-m air temperature | K |
| `d2m` | 2-m dew point temperature | K |
| `msl` | Mean sea level pressure | Pa |
| `sst` | Sea surface temperature | K |

> **Note:** Units match the ERA5 training feature set used in Phase 10 multimodal alignment.
> A GFS→ERA5 bias correction step will be required before plugging live GFS fields into
> the trained model (future work).

### GFS Cycle Latency

GFS runs at 00, 06, 12, 18 UTC. Data publication takes ~3.5h after cycle start.
The adapter applies a 4-hour lag when selecting the "latest available" cycle to
avoid requesting data that is not yet published.

### Unavailable Fields

If a field cannot be retrieved (e.g. SST over a land-adjacent grid point), it is
set to `null` in the response rather than a fabricated value. The `unavailable_fields`
array lists all missing fields explicitly.

---

## Orchestrator + Cache (`live_service.py`)

`LiveService` coordinates both adapters and maintains a module-level in-memory cache.

**Cache behaviour:**

| Condition | Behaviour |
|-----------|-----------|
| Cache valid (within TTL) | Return cached data, no upstream request |
| Cache expired, fresh fetch succeeds | Update cache, return fresh data |
| Cache expired, fresh fetch degraded, old cache exists | Return stale cache with `status="stale"` |
| Cache expired, fresh fetch fails, no cache | Return `status="degraded"` with error details |

**Thread safety:** The module-level `_cache` dict is protected by Python's GIL. Adequate
for single-process FastAPI with synchronous handlers. Upgrade to `asyncio.Lock` if
async handlers are introduced.

---

## Configuration

All settings are in `backend/config.py` and can be overridden with environment variables
or a `.env` file. No secrets are required for public data access.

| Environment Variable | Default | Description |
|---------------------|---------|-------------|
| `LIVE_DATA_ENABLED` | `true` | Master switch for the live data layer |
| `IMD_RSMC_ENABLED` | `true` | Enable/disable the IMD/RSMC adapter |
| `NWP_ENABLED` | `true` | Enable/disable the NWP adapter |
| `NWP_PROVIDER` | `noaa_gfs` | NWP provider (only `noaa_gfs` implemented) |
| `LIVE_CACHE_TTL_SECONDS` | `1800` | Cache TTL in seconds (default: 30 min) |
| `LIVE_REQUEST_TIMEOUT_SECONDS` | `30` | HTTP request timeout in seconds |

### Example `.env` override

```env
LIVE_DATA_ENABLED=true
IMD_RSMC_ENABLED=true
NWP_ENABLED=true
NWP_PROVIDER=noaa_gfs
LIVE_CACHE_TTL_SECONDS=900
LIVE_REQUEST_TIMEOUT_SECONDS=20
```

---

## Testing

```bash
# Run all tests (133 original + new live ingest tests)
python -m pytest

# Run only live ingest tests
python -m pytest tests/test_live_ingest.py -v

# TypeScript check (frontend not affected)
npx tsc --noEmit

# Build check
npm run build
```

Tests are fully mocked — no real HTTP requests, no real GRIB2 files, no internet required.

---

## Isolation Guarantees

This phase strictly does NOT:

- Modify `ml/`, `checkpoints/best/model.pt`, or any existing ML pipeline code.
- Modify `POST /api/predict` behaviour.
- Modify any React/frontend component.
- Use historical Amphan data as live data.
- Fabricate meteorological values.
- Connect live data to the existing baseline model.
- Commit or push changes automatically.

---

## Future Integration Path

When the baseline model is replaced with a multimodal model that accepts ERA5-aligned
NWP fields as input, the integration path is:

1. Add a `GFS→ERA5` bias correction step in `nwp.py` or a new `nwp_correction.py`.
2. In `live_service.py`, add a `predict_from_live()` method that calls:
   - `imd_rsmc.fetch_latest_cyclone()` → position
   - `nwp.fetch_environment()` → environmental features
   - `prediction_service.predict()` → model inference
3. Add `GET /api/live/prediction` endpoint returning live model output.
4. Clearly label the live prediction as a model output with stated uncertainty.

The existing `GET /api/live/latest` endpoint (data only, no model inference) remains
unchanged as a raw data layer.
