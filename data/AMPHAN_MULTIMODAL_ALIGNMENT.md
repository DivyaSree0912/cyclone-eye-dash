# AMPHAN Multimodal Alignment Report

**Generated:** 2026-09-24T09:26:46.197053+00:00
**Storm SID:** 2020136N10088 (Cyclone Amphan)

## 1. Data Sources

| Source | File | Size |
|---|---|---|
| IBTrACS | `ibtracs.NI.list.v04r01.csv` | 27224 KB |
| ERA5 | `amphan_single_levels.grib` | 69 MB |
| INSAT-3D | `data/raw/insat3d/amphan/*.h5` | 90 files |

## 2. IBTrACS Observations

- **Total rows for Amphan:** 51
- **Rows with valid wind:** 50
- **Time range:** 2020-05-15 06:00:00+00:00 → 2020-05-21 12:00:00+00:00
- **Wind source:** `USA_WIND` (JTWC, knots) — WMO_WIND column is empty for Amphan

## 3. ERA5 Data

- **File:** `amphan_single_levels.grib` (69 MB)
- **Variables:** `['u10', 'v10', 't2m', 'd2m', 'msl', 'sst']`
- **Coverage:** 0.0°N–30.0°N, 70.0°E–110.0°E
- **Resolution:** 0.25° × 0.25°
- **Temporal resolution:** Hourly
- **Causal tolerance:** 3.0 hours (only past ERA5 slices used)

## 4. INSAT-3D Data

- **Files:** 90 HDF5 files
- **Coverage:** -10.0°–45.5°N, 44.5°–105.5°E
- **Image shape:** (1, 1616, 1618) → squeezed to (1616, 1618)
- **Channels:** VIS, SWIR, MIR, TIR1, TIR2, WV
- **Temporal resolution:** 30 minutes
- **Patch half-size:** 64 pixels → patch shape (6, 129, 129)

## 5. Alignment Results

- **Valid samples:** 51
- **Rejected samples:** 0
- **Total observations processed:** 51

- Inside INSAT-3D coverage: 51
- Inside ERA5 coverage: 51
- With ERA5 features: 51
- With satellite patch: 21
- ERA5 lag range: 0.00h – 0.00h (mean 0.00h)

### Causal ERA5 Alignment Confirmation

All ERA5 slices used satisfy: `era5_valid_time <= ibtracs_timestamp`

- Maximum ERA5 lag observed: **0.00 hours** (≤ 3.0h tolerance)
- Future ERA5 data used: **NO** (enforced by causal filter)

## 7. ERA5 Feature Names (real variable names from GRIB)

| GRIB short name | Description | Units |
|---|---|---|
| `u10` | 10m U-component of wind | m/s |
| `v10` | 10m V-component of wind | m/s |
| `t2m` | 2m temperature | K |
| `d2m` | 2m dewpoint temperature | K |
| `msl` | Mean sea level pressure | Pa |
| `sst` | Sea surface temperature | K |

## 8. Spatial Coverage Check

Bounds checks performed explicitly for every observation:

| Check | Method |
|---|---|
| ERA5 coverage | Geographic bounds: 0–30°N, 70–110°E |
| INSAT-3D coverage | Geographic bounds from `Projection_Information` attrs |
| Projection | Ellipsoidal Mercator (from real HDF5 attrs, see `ml/data/insat3d_geo.py`) |
