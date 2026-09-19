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

### Missing Real Files Required for Cyclone Amphan:

1. **IBTrACS Amphan File:**
   - Expected Path: `data/raw/ibtracs/amphan.csv`
   - Content: 44 6-hourly track points for Cyclone Amphan (May 2020) containing `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`.
2. **ERA5 NetCDF File:**
   - Expected Path: `data/raw/era5/amphan_era5.nc` (or similar `.nc` file in `data/raw/era5/`)
   - Content: NetCDF dataset covering May 16–21, 2020 over the Bay of Bengal (5°N–25°N, 80°E–95°E).

*Once these files are placed in their respective folders, the pipeline can be executed directly without modifying any code.*
