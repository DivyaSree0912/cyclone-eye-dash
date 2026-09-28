# North Indian Ocean Storm Inventory & Multimodal Data Availability

**Generated**: 2026-09-28 09:59:50 UTC
**Source Archive**: `ibtracs.NI.list.v04r01.csv` (Official NOAA NCEI IBTrACS v04r01)

---

## 1. Executive Summary & Inventory Counts

- **Total North Indian Ocean Storms in Archive**: 1,858
- **Storms with Valid Wind Observations (> 0 kts)**: 531
- **Storms with Official Names**: 146
- **Modern Satellite Era Storms (2014–2025, INSAT-3D operational era)**: 141
- **Earliest Storm in Archive**: 1842-10-25 (Season 1842)
- **Latest Storm in Archive**: 2025-12-02 (Season 2025)

---

## 2. Multimodal Data Availability Classification

To prevent data leakage and false assumptions, every storm is classified based strictly on **real filesystem verification**:

| Availability Tier | Criteria | Storm Count | Percent of Total |
|---|---|---|---|
| `FULL_MULTIMODAL` | Verified IBTrACS track + local ERA5 GRIB + local INSAT-3D HDF5 patches | **1** | 0.054% |
| `IBTRACS_ERA5_ONLY` | Verified IBTrACS track + local ERA5 GRIB, no local satellite imagery | **0** | 0.000% |
| `IBTRACS_ONLY` | Verified IBTrACS track observations, neither ERA5 nor INSAT-3D locally stored | **1857** | 99.946% |
| `INSAT_AVAILABLE_BUT_ALIGNMENT_INCOMPLETE` | INSAT-3D files present but track/ERA5 missing or unaligned | **0** | 0.000% |

### Current FULL_MULTIMODAL Storms:
- **AMPHAN** (SID: `2020136N10088`, Season 2020):
  - IBTrACS observations: 51 (50 with valid wind)
  - Max observed wind: 145.0 kts | Min pressure: 901.0 hPa
  - ERA5 GRIB file: `data/raw/era5/amphan_single_levels.grib`
  - INSAT-3D directory: `data/raw/insat3d/amphan` (90 HDF5 files)
  - Alignment manifest: `data/processed/amphan_alignment_manifest.csv` (Status: `multimodal_ready=True`)

---

## 3. Modern Satellite Era Storms (2014–2025, Candidate Expansion Population)

The table below lists recent North Indian Ocean storms during the operational lifespan of INSAT-3D (launched 2013).
These represent the prioritized candidates for future satellite and ERA5 acquisition.

| Storm ID | Name | Season | Basin | Dates (UTC) | Obs | Wind Obs | Max Wind (kts) | WMO? | USA? | Classification |
|---|---|---|---|---|---|---|---|---|---|---|
| `2025331N06083` | **DITWAH** | 2025 | BB | 2025-11-26 to 2025-12-02 | 49 | 47 | 40 | Yes | Yes | `IBTRACS_ONLY` |
| `2025329N05100` | **SENYAR** | 2025 | BB | 2025-11-25 to 2025-11-30 | 42 | 41 | 45 | Yes | Yes | `IBTRACS_ONLY` |
| `2025298N11089` | **MONTHA** | 2025 | BB | 2025-10-25 to 2025-10-29 | 39 | 33 | 50 | Yes | Yes | `IBTRACS_ONLY` |
| `2025295N09068` | ***UNNAMED*** | 2025 | AS | 2025-10-22 to 2025-10-31 | 79 | 50 | 25 | Yes | No | `IBTRACS_ONLY` |
| `2025275N22068` | **SHAKHTI** | 2025 | AS | 2025-10-01 to 2025-10-07 | 47 | 41 | 74 | Yes | Yes | `IBTRACS_ONLY` |
| `2025274N16087` | ***UNNAMED*** | 2025 | BB | 2025-10-01 to 2025-10-03 | 17 | 15 | 35 | Yes | Yes | `IBTRACS_ONLY` |
| `2025270N19086` | ***UNNAMED*** | 2025 | BB | 2025-09-26 to 2025-09-28 | 13 | 8 | 25 | Yes | No | `IBTRACS_ONLY` |
| `2025266N11137` | **BUALOI** | 2025 | MM | 2025-09-22 to 2025-09-30 | 63 | 45 | 80 | Yes | Yes | `IBTRACS_ONLY` |
| `2025250N25073` | ***UNNAMED*** | 2025 | AS | 2025-09-06 to 2025-09-10 | 33 | 21 | 30 | Yes | No | `IBTRACS_ONLY` |
| `2025233N15126` | **KAJIKI** | 2025 | MM | 2025-08-21 to 2025-08-27 | 47 | 25 | 93 | Yes | Yes | `IBTRACS_ONLY` |
| `2025231N19085` | ***UNNAMED*** | 2025 | BB | 2025-08-18 to 2025-08-19 | 7 | 5 | 20 | Yes | No | `IBTRACS_ONLY` |
| `2025206N21090` | ***UNNAMED*** | 2025 | BB | 2025-07-25 to 2025-07-26 | 15 | 10 | 25 | Yes | No | `IBTRACS_ONLY` |
| `2025198N25082` | ***UNNAMED*** | 2025 | BB | 2025-07-17 to 2025-07-19 | 23 | 15 | 25 | Yes | No | `IBTRACS_ONLY` |
| `2025196N27075` | ***UNNAMED*** | 2025 | AS | 2025-07-15 to 2025-07-15 | 6 | 4 | 20 | Yes | No | `IBTRACS_ONLY` |
| `2025195N23089` | ***UNNAMED*** | 2025 | BB | 2025-07-14 to 2025-07-15 | 7 | 4 | 20 | Yes | No | `IBTRACS_ONLY` |
| `2025149N21088` | ***UNNAMED*** | 2025 | BB | 2025-05-29 to 2025-05-30 | 11 | 8 | 30 | Yes | No | `IBTRACS_ONLY` |
| `2025144N17073` | ***UNNAMED*** | 2025 | AS | 2025-05-24 to 2025-05-24 | 7 | 5 | 25 | Yes | No | `IBTRACS_ONLY` |
| `2024356N14084` | ***UNNAMED*** | 2024 | BB | 2024-12-20 to 2024-12-21 | 7 | 5 | 25 | Yes | No | `IBTRACS_ONLY` |
| `2024329N04089` | **FENGAL** | 2024 | BB | 2024-11-23 to 2024-12-04 | 87 | 87 | 45 | Yes | Yes | `IBTRACS_ONLY` |
| `2024295N15092` | **DANA** | 2024 | BB | 2024-10-21 to 2024-10-26 | 39 | 39 | 65 | Yes | Yes | `IBTRACS_ONLY` |
| `2024290N11084` | ***UNNAMED*** | 2024 | BB | 2024-10-15 to 2024-10-16 | 11 | 7 | 25 | Yes | No | `IBTRACS_ONLY` |
| `2024288N16065` | ***UNNAMED*** | 2024 | AS | 2024-10-13 to 2024-10-15 | 17 | 11 | 25 | Yes | No | `IBTRACS_ONLY` |
| `2024258N22091` | ***UNNAMED*** | 2024 | BB | 2024-09-13 to 2024-09-17 | 35 | 22 | 30 | Yes | No | `IBTRACS_ONLY` |
| `2024255N24080` | ***UNNAMED*** | 2024 | BB | 2024-09-11 to 2024-09-13 | 16 | 10 | 25 | Yes | No | `IBTRACS_ONLY` |
| `2024252N18087` | ***UNNAMED*** | 2024 | BB | 2024-09-08 to 2024-09-10 | 19 | 13 | 30 | Yes | No | `IBTRACS_ONLY` |
| `2024244N18085` | ***UNNAMED*** | 2024 | BB | 2024-08-31 to 2024-09-02 | 19 | 13 | 25 | Yes | No | `IBTRACS_ONLY` |
| `2024238N25077` | **ASNA** | 2024 | AS | 2024-08-25 to 2024-09-03 | 75 | 68 | 40 | Yes | Yes | `IBTRACS_ONLY` |
| `2024216N24085` | ***UNNAMED*** | 2024 | BB | 2024-08-02 to 2024-08-05 | 27 | 17 | 30 | Yes | No | `IBTRACS_ONLY` |
| `2024201N19086` | ***UNNAMED*** | 2024 | BB | 2024-07-19 to 2024-07-20 | 10 | 7 | 25 | Yes | No | `IBTRACS_ONLY` |
| `2024145N14087` | **REMAL** | 2024 | BB | 2024-05-23 to 2024-05-28 | 40 | 40 | 60 | Yes | Yes | `IBTRACS_ONLY` |
| `2023334N08088` | **MICHAUNG** | 2023 | BB | 2023-11-30 to 2023-12-06 | 49 | 49 | 65 | Yes | Yes | `IBTRACS_ONLY` |
| `2023317N10094` | **MIDHILI** | 2023 | BB | 2023-11-13 to 2023-11-18 | 39 | 38 | 50 | Yes | Yes | `IBTRACS_ONLY` |
| `2023293N12089` | **HAMOON** | 2023 | BB | 2023-10-20 to 2023-10-25 | 41 | 41 | 90 | Yes | Yes | `IBTRACS_ONLY` |
| `2023292N11063` | **TEJ** | 2023 | AS | 2023-10-19 to 2023-10-24 | 43 | 43 | 105 | Yes | Yes | `IBTRACS_ONLY` |
| `2023273N16073` | ***UNNAMED*** | 2023 | AS | 2023-09-30 to 2023-10-01 | 8 | 5 | 25 | Yes | No | `IBTRACS_ONLY` |
| `2023212N19090` | ***UNNAMED*** | 2023 | BB | 2023-07-30 to 2023-08-03 | 31 | 28 | 40 | Yes | Yes | `IBTRACS_ONLY` |
| `2023160N20092` | ***UNNAMED*** | 2023 | BB | 2023-06-08 to 2023-06-10 | 15 | 15 | 45 | No | Yes | `IBTRACS_ONLY` |
| `2023156N10067` | **BIPARJOY** | 2023 | AS | 2023-06-05 to 2023-06-19 | 113 | 107 | 110 | Yes | Yes | `IBTRACS_ONLY` |
| `2023129N08091` | **MOCHA** | 2023 | BB | 2023-05-08 to 2023-05-15 | 51 | 51 | 145 | Yes | Yes | `IBTRACS_ONLY` |
| `2023030N08087` | ***UNNAMED*** | 2023 | BB | 2023-01-30 to 2023-02-02 | 28 | 18 | 25 | Yes | No | `IBTRACS_ONLY` |
| ... | *(101 more modern storms in JSON manifest)* | ... | ... | ... | ... | ... | ... | ... | ... | ... |

---

## 4. IBTrACS Wind-Source Provenance Policy

In the North Indian Ocean basin, WMO/RSMC New Delhi winds (`WMO_WIND`, 3-minute sustained) are frequently unpopulated
during early depression stages or for historical storms where JTWC (`USA_WIND`, 1-minute sustained) provided records.

**Strict Reconciled Policy (`wmo_first`)**:
1. **Preferred**: `WMO_WIND` if non-null and > 0 (recorded as `wind_source = 'WMO'`).
2. **Fallback**: `USA_WIND` if `WMO_WIND` is missing or 0, and `USA_WIND` > 0 (recorded as `wind_source = 'USA'`).
3. **Missing**: If neither agency reported valid wind, the observation target is NaN (`wind_source = None`).
4. **No Silent Blending**: Every aligned observation explicitly retains its `wind_source` provenance.

---

## 5. Machine-Readable Manifest Reference

The full machine-readable inventory containing all 1858 storms is saved at:
`data\multimodal_manifest.json`
