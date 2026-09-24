# Phase 2 — Data Pipeline & Alignment Specification

This document details the data ingestion, preprocessing, and spatio-temporal alignment pipeline for the **MoES Cyclone AI Predictor** (SIH26070).

---

## 1. Input Data Formats

### 1.1 IBTrACS Tropical Cyclone Tracks
- **Location:** `data/raw/ibtracs/` (e.g. `amphan.csv` or official IBTrACS `.csv`)
- **Required Columns:**
  - `ISO_TIME` (or `time` / `timestamp`): UTC timestamp string (e.g. `2020-05-16 06:00:00`)
  - `LAT` (or `latitude` / `lat`): Cyclone center latitude in decimal degrees
  - `LON` (or `longitude` / `lon`): Cyclone center longitude in decimal degrees
  - `WMO_WIND` (or `USA_WIND` / `wind`): Maximum sustained wind speed in knots
- **Optional Columns:** `NAME` / `STORM_NAME`, `PRES` / `WMO_PRES` (central pressure in hPa)

### 1.2 ERA5 Atmospheric & Oceanic Reanalysis
- **Location:** `data/raw/era5/` (NetCDF `.nc` or `.nc4` files)
- **Coordinates:**
  - `time` (or `valid_time`): Regular temporal series (e.g. 1-hourly, 3-hourly, or 6-hourly in UTC)
  - `latitude`: Regular grid (typically 0.25° resolution, 90°N to -90°S)
  - `longitude`: Regular grid (0.25° resolution, -180° to 180° or 0° to 360°)
- **Environmental Variables dynamically inspected:**
  - `sst`: Sea Surface Temperature (K)
  - `u10`, `v10`: 10m atmospheric wind components (m/s)
  - `msl`: Mean sea level pressure (Pa)
  - `z`, `u`, `v`, `r`: Pressure-level geopotential, wind, relative humidity (if downloaded)

---

## 2. Output Data Format

The pipeline outputs `AlignedCycloneSample` structures (or serialized tabular DataFrames) with the following standardized fields:

| Field | Type | Description |
|---|---|---|
| `timestamp` | `datetime64[ns, UTC]` | Original observation time from IBTrACS |
| `latitude` | `float32` | Original cyclone center latitude (-90° to +90°) |
| `longitude` | `float32` | Original cyclone center longitude (-180° to +180°) |
| `wind` | `float32` | Observed maximum sustained wind speed (knots) |
| `era5_matched_time` | `datetime64[ns, UTC]` | Exact matched ERA5 slice timestamp |
| `time_diff_hours` | `float32` | $|t_{obs} - t_{era5}|$ in hours |
| `era5_<var_name>` | `float32` | Extracted environmental variable (e.g. `era5_sst`) |
| `satellite_features` | `Optional[Any]` | Future INSAT-3D patch tensor (Phase 9 hook) |

---

## 3. Temporal Alignment Rules

- **Timezone:** Strictly normalized to **UTC** across all sources.
- **Matching Rule:** `nearest_within_threshold`
  - For each cyclone observation at $t_{obs}$, the pipeline locates the closest ERA5 grid slice $t_{era5}$.
  - The sample is considered valid **if and only if**:
    $$|t_{obs} - t_{era5}| \le \Delta t_{max}$$
  - Default $\Delta t_{max} = 3.0 \text{ hours}$ (or $1.0\text{ hr}$ when 1-hourly ERA5 is used).
  - If no ERA5 slice exists within this threshold, the observation is discarded with an explicit audit log.

---

## 4. Spatial Alignment Rules

- **Cyclone Center Coordinates:** The original observed $(lat, lon)$ is **strictly preserved**.
- **ERA5 Point Sampling:**
  - `nearest`: Samples the closest 0.25° ERA5 grid cell node.
  - `linear`: Performs 2D bilinear interpolation from surrounding grid nodes.
- **Boundary Verification:** Coordinates must lie within the bounding box of the ERA5 NetCDF domain. Observations outside the geographical grid domain are discarded with an error log.

---

## 5. Missing Data & Validation Rules

Observations are validated and rejected if any of the following conditions occur:
1. **Missing or Malformed Timestamp:** Dropped.
2. **Invalid Geographic Coordinates:** $|lat| > 90$ or $|lon| > 180$.
3. **Negative or Missing Wind:** Wind $< 0$ or NaN is flagged.
4. **Duplicate Timestamps:** Dropped (the first observation is retained).
5. **Non-Chronological Order:** Sorted chronologically.
6. **Missing Environmental Values:** When `drop_nan_environmental=True`, any point where an ERA5 variable yields NaN (e.g. SST over inland coordinates after landfall) is dropped from training.

---

## 6. Real Dataset Status

As required by the project protocol, **no synthetic or placeholder data has been fabricated**, and no external downloads were initiated.

---

### 6.1 INSAT-3D Imager Level-1C (ON DISK — not yet integrated into training)

| Attribute | Value |
|---|---|
| **Source** | MOSDAC / ISRO (via approved data sharing) |
| **Product** | 3DIMG Level-1C Asia Mercator (`L1C_ASIA_MER_V01R00`) |
| **Event** | Cyclone Amphan (SID: 2020136N10088) |
| **Date range** | 15 May 2020 06:00 UTC — 21 May 2020 12:00 UTC |
| **Interval** | 30 minutes |
| **File count** | **90 HDF5 files** |
| **Directory** | `data/raw/insat3d/amphan/` |
| **Filename pattern** | `3DIMG_<DDMMMYYYY>_<HHMM>_L1C_ASIA_MER_V01R00.h5` |
| **File format** | HDF5 (h5py-readable) |

#### Primary Image Channels (from real inspection of first file)

| Logical name | HDF5 dataset | Shape | Dtype | Count range (slice) | Fill value | Notes |
|---|---|---|---|---|---|---|
| VIS | `IMG_VIS` | (1, 1616, 1618) | uint16 | 64–406 | 35552 | 0.65 µm visible; 4 km resolution |
| SWIR | `IMG_SWIR` | (1, 1616, 1618) | uint16 | — | 35552 | 1.625 µm shortwave IR |
| MIR | `IMG_MIR` | (1, 1616, 1618) | uint16 | — | 35552 | 3.9 µm mid-IR |
| TIR1 | `IMG_TIR1` | (1, 1616, 1618) | uint16 | — | 35552 | 10.8 µm thermal IR |
| TIR2 | `IMG_TIR2` | (1, 1616, 1618) | uint16 | — | 35552 | 12.0 µm thermal IR |
| WV | `IMG_WV` | (1, 1616, 1618) | uint16 | 820–957 | 35552 | 6.9 µm water vapour |

> **Note:** Shape `(1, H, W)` is the on-disk format. The processor squeezes the leading dim → `(1616, 1618)` float32 before returning.
> Fill value `35552 (uint16)` is replaced with `np.nan` when `apply_fill=True`.

#### Coordinate System (from `Projection_Information`)

| Attribute | Value |
|---|---|
| Projection | Mercator (`grid_mapping_name: mercator`) |
| Longitude of origin | 75.0° E |
| Standard parallel | 17.75° N |
| Semi-major axis | 6 378 137.0 m (WGS-84) |
| Bounding box (lat/lon) | 45.5°N–10°S, 44.5°E–105.5°E |
| `X` dataset | (1618,) float64, metres, range −3 234 623 m … +3 234 623 m |
| `Y` dataset | (1616,) float64, metres, range −1 058 894 m … +5 401 854 m |

#### Timestamp Encoding

- **Dataset:** `time`, shape (1,), dtype float64
- **Units attribute:** `"minutes since 2000-01-01 00:00:00"`
- **Example:** `10 713 960.0` → 2020-05-15 06:00:00 UTC ✓

#### Preprocessing status

| Step | Status |
|---|---|
| Physical file inspection | ✅ Complete (`data/INSAT3D_INSPECTION.md`) |
| `INSAT3DProcessor` class | ✅ Implemented (`ml/data/insat3d_processor.py`) |
| Unit + real-data tests | ✅ 41/41 passed |
| Satellite encoder CNN | ⏳ Architecture selection deferred — pending ERA5 alignment |
| Training integration | ⏳ Deferred — awaiting IBTrACS + ERA5 data on disk |

---

### 6.2 IBTrACS (ON LOCAL DISK — not yet moved to project)

| File | Records | Notes |
|---|---|---|
| `C:\Users\dadid\Downloads\ibtracs.NI.list.v04r01.csv` | 62 848 rows, 1 858 NI storms | Contains Amphan (51 rows, 44 with WMO_WIND) |
| `C:\Users\dadid\Downloads\ibtracs.ALL.list.v04r01.csv` | 726 979 rows | Global archive 1842–2026 |
| `C:\Users\dadid\Downloads\ibtracs.last3years.list.v04r01.csv` | 22 047 rows | Recent storms 2023–2026 |

> Files are present locally but **have not been copied** into `data/raw/ibtracs/`.
> Once placed there, the existing `IBTrACSProcessor` will run without code changes.

---

### 6.3 ERA5 (ABSENT)

- Expected path: `data/raw/era5/`
- Status: **Not yet downloaded.** Requires CDS API credentials and an approved CDS request.

---

*Once ERA5 and IBTrACS files are placed in their respective folders, the full pipeline can be executed without modifying any code.*
