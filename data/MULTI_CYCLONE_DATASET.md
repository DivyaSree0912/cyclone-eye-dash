# Multi-Cyclone Dataset Architecture & Expansion Foundation

## Executive Summary

This document specifies the architectural foundation for multi-cyclone data ingestion, spatiotemporal alignment, and zero-leakage dataset partitioning for the **SIH26070 MoES Cyclone AI Predictor**.

In Phases 9 and 10, Super Cyclonic Storm **Amphan** (May 2020, SID: `2020136N10088`) served as the single-storm proof-of-concept pipeline validation case study. Phase 11 transitions the system from a single-storm Amphan pipeline to a **generalized multi-storm dataset architecture** without training any models prematurely or manufacturing unverified data.

---

## 1. Why Cyclone Amphan Is Only a Case Study

Evaluating a machine learning model on observations from the same storm used for training produces severely inflated, non-generalizable performance metrics due to high spatiotemporal auto-correlation. Even chronological splitting on a single storm yields an evaluation of *interpolation across a specific storm lifecycle*, not *forecasting unseen cyclones*.

Amphan's verified role:
- **Case Study & Pipeline Validation**: Proves the mathematical and computational mechanics of aligning three disparate real data streams:
  1. **IBTrACS best-track points** (spatio-temporal anchor, wind target)
  2. **ERA5 atmospheric reanalysis** (causal atmospheric and ocean state)
  3. **INSAT-3D satellite imagery** (6-channel calibrated Mercator patches)
- **Not Model Definition**: The predictor's production architecture must accept arbitrary storm IDs, arbitrary seasons, and varying data availability across the North Indian Ocean basin.

---

## 2. Supported Storm Representation

The system provides a reusable, storm-agnostic representation in [`ml/data/ibtracs_dataset.py`](file:///D:/Projects/cyclone-eye-dash/ml/data/ibtracs_dataset.py) via the `StormMetadata` dataclass:

```python
@dataclass(frozen=True)
class StormMetadata:
    storm_id: str                          # IBTrACS unique SID (e.g., "2020136N10088")
    storm_name: Optional[str]              # Clean uppercase name or None (if NOT_NAMED / UNNAMED)
    basin: str                             # Basin code (e.g., "NI" = North Indian Ocean)
    subbasin: Optional[str]                # Subbasin code ("BB" = Bay of Bengal, "AS" = Arabian Sea)
    season: int                            # Cyclone season / calendar year
    start_time: datetime                   # First observation timestamp (UTC)
    end_time: datetime                     # Final observation timestamp (UTC)
    num_observations: int                  # Total track points in IBTrACS
    num_wind_observations: int             # Points with at least one valid wind value (> 0)
    max_wind_kts: Optional[float]          # Maximum observed wind in knots
    min_pressure_hpa: Optional[float]      # Minimum observed central pressure in hPa
    has_wmo_wind: bool                     # True if WMO_WIND > 0 is present for >= 1 observation
    has_usa_wind: bool                     # True if USA_WIND > 0 is present for >= 1 observation
```

Every sample throughout the multi-modal pipeline preserves:
- `storm_id`: IBTrACS unique identifier
- `timestamp`: UTC observation time
- `track`: 1D best-track features (lat, lon, wind, motion deltas, elapsed hours)
- `environment`: 1D ERA5 atmospheric features (u10, v10, t2m, d2m, msl, sst)
- `satellite`: 3D tensor `(6, 129, 129)` centered on the cyclone eye (when available)
- `target`: `wind_kts_target`
- `metadata`: Provenance indicators, coverage flags, and time offsets

---

## 3. IBTrACS Wind-Source Provenance Policy

### The Multi-Agency Conflict
In the North Indian Ocean basin, track wind observations originate from multiple agencies with different averaging standards:
- **WMO / RSMC New Delhi**: 3-minute sustained wind speed (`WMO_WIND`). Often unpopulated in early depression stages, low-pressure areas, or older archive records.
- **USA / JTWC (Joint Typhoon Warning Center)**: 1-minute sustained wind speed (`USA_WIND`). Frequently available when `WMO_WIND` is empty.

### Explicit Reconciled Policy (`wmo_first`)
To avoid silent data blending while maximizing valid training samples, `IBTrACSReader` implements an explicit provenance policy:
1. **Primary**: Check `WMO_WIND`. If non-null and $> 0$, assign as `wind_kts` with `wind_source = "WMO"`.
2. **Fallback**: If `WMO_WIND` is missing or $0$, check `USA_WIND`. If non-null and $> 0$, assign as `wind_kts` with `wind_source = "USA"`.
3. **Missing**: If neither agency reported valid wind, the target is `NaN` and `wind_source = None`.
4. **Mandatory Provenance**: Every observation in the alignment manifest explicitly retains its `wind_source` provenance column (`"WMO"`, `"USA"`, or `None`).

**Empirical Validation on Cyclone Amphan (`2020136N10088`)**:
- Total observations: 51
- Valid wind targets: 50
- Derived from `WMO_WIND`: **44 observations**
- Derived from `USA_WIND` fallback: **6 observations** (observations where RSMC was empty)

---

## 4. ERA5 Data Availability & Bounds

### Current Available Real Data
- **File**: `data/raw/era5/amphan_single_levels.grib` (69.6 MB)
- **Temporal Span**: May 10, 2020 to May 23, 2020 (336 hourly slices)
- **Spatial Grid**: $0.25^\circ \times 0.25^\circ$ grid covering $0^\circ\text{N} - 30^\circ\text{N}$, $70^\circ\text{E} - 110^\circ\text{E}$
- **Variables**:
  - `u10`: 10m U-component of wind ($\text{m/s}$)
  - `v10`: 10m V-component of wind ($\text{m/s}$)
  - `t2m`: 2m air temperature ($\text{K}$)
  - `d2m`: 2m dewpoint temperature ($\text{K}$)
  - `msl`: Mean sea level pressure ($\text{Pa}$)
  - `sst`: Sea surface temperature ($\text{K}$)

### Causal Anti-Leakage Guarantee
For any cyclone observation at time $T$, only ERA5 time slices satisfying $T_{\text{ERA5}} \le T$ are retrieved. The maximum backward lookback is capped at $\Delta T_{\text{tol}} \le 3.0$ hours. Future slices ($T_{\text{ERA5}} > T$) are strictly excluded.

---

## 5. INSAT-3D Satellite Data Availability

### Current Available Real Data
- **Directory**: `data/raw/insat3d/amphan/` (90 real HDF5 files)
- **Temporal Span**: May 15, 2020 to May 21, 2020 (30-minute cadence)
- **Projection**: Ellipsoidal Mercator, origin $75^\circ\text{E}$, standard parallel $17.75^\circ\text{N}$
- **Channels**: 6 spectral channels:
  1. `VIS` (Visible, $0.65\,\mu\text{m}$, 1 km nadir)
  2. `SWIR` (Shortwave Infrared, $1.625\,\mu\text{m}$, 1 km)
  3. `MIR` (Medium Infrared, $3.9\,\mu\text{m}$, 4 km)
  4. `TIR1` (Thermal Infrared 1, $10.8\,\mu\text{m}$, 4 km)
  5. `TIR2` (Thermal Infrared 2, $12.0\,\mu\text{m}$, 4 km)
  6. `WV` (Water Vapor, $6.8\,\mu\text{m}$, 8 km)
- **Extracted Patch**: $129 \times 129$ pixels centered on the cyclone center ($\pm 64$ pixels, $\approx 516\,\text{km}$ radius).

---

## 6. Multimodal Data Availability Classification

Every storm in the archive is categorized into one of four mutually exclusive availability tiers grounded in **actual local filesystem existence**:

| Availability Tier | Criteria | Storm Count | Percentage | Real Storms Currently in Tier |
|---|---|---|---|---|
| `FULL_MULTIMODAL` | Verified IBTrACS track + local ERA5 GRIB + local INSAT-3D HDF5 patches | **1** | 0.054% | **Cyclone Amphan** (`2020136N10088`) |
| `IBTRACS_ERA5_ONLY` | Verified IBTrACS track + local ERA5 GRIB, no local satellite imagery | **0** | 0.000% | *(None currently on disk)* |
| `IBTRACS_ONLY` | Verified IBTrACS track observations, neither ERA5 nor INSAT-3D present locally | **1,857** | 99.946% | Historical NIO archive (1842–2025) |
| `INSAT_AVAILABLE_BUT_ALIGNMENT_INCOMPLETE` | INSAT-3D files present locally but missing track or alignment failed | **0** | 0.000% | *(None)* |

The machine-readable manifest is stored at [`data/multimodal_manifest.json`](file:///D:/Projects/cyclone-eye-dash/data/multimodal_manifest.json).

---

## 7. Storm-Level Disjoint Splitting Strategy

### The Mathematical Requirement
To evaluate real-world generalization, storm samples must be partitioned strictly by **storm identifier**:

$$\text{Train}_{\text{storms}} \cap \text{Test}_{\text{storms}} = \emptyset$$
$$\text{Train}_{\text{storms}} \cap \text{Val}_{\text{storms}} = \emptyset$$
$$\text{Val}_{\text{storms}} \cap \text{Test}_{\text{storms}} = \emptyset$$

Randomly shuffling individual observation timesteps across train and test sets is **strictly prohibited**, as observations 3 hours apart from the same cyclone share identical background thermodynamics and eye structure.

### Implementation: `split_storms_disjoint`
Located in [`ml/data/multistorm_dataset.py`](file:///D:/Projects/cyclone-eye-dash/ml/data/multistorm_dataset.py):
```python
def split_storms_disjoint(
    data: Union[pd.DataFrame, MultiStormDataset, Sequence[str]],
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
    seed: int = 42,
    shuffle: bool = True,
) -> StormSplitResult:
```
Enforces assertions:
```python
assert train_set.isdisjoint(val_set)
assert train_set.isdisjoint(test_set)
assert val_set.isdisjoint(test_set)
```

---

## 8. Data Leakage Prevention Matrix

| Leakage Vector | Prevention Mechanism | Enforced At |
|---|---|---|
| **Cross-Storm Leakage** | Storm ID partition isolation (`train_storms.isdisjoint(test_storms)`) | `ml/data/multistorm_dataset.py` |
| **Future Atmospheric State** | Strict causal filter: $T_{\text{ERA5}} \le T_{\text{obs}}$ | `ml/data/multimodal_alignment.py` |
| **Future Storm Trajectory** | Track delta features computed strictly backward: $(T_k - T_{k-1})$ | `ml/data/multimodal_alignment.py` |
| **Normalizer Leakage** | `FeatureNormalizer` fitted strictly on training split; applied out-of-sample | `ml/data/multistorm_dataset.py` |
| **Spatial Bounds Edge Overflows** | Coordinate clipping and explicit `within_bounds` boundary validation | `ml/data/insat3d_geo.py` |

---

## 9. How to Ingest a New Storm

To expand the dataset with a new candidate cyclone (e.g. Cyclone Fani `2019116N02090` or Cyclone Tauktae `2021134N10073`):

1. **Verify IBTrACS Record**:
   ```bash
   python -c "from ml.data.ibtracs_dataset import IBTrACSReader; r = IBTrACSReader(); print(r.get_storm_metadata('2019116N02090'))"
   ```
2. **Download ERA5 Hourly Fields**:
   Save single-level GRIB file to:
   `data/raw/era5/2019116N02090_single_levels.grib` (or `fani_single_levels.grib`)
3. **Place INSAT-3D Satellite Files**:
   Save HDF5 files to:
   `data/raw/insat3d/2019116N02090/` (or `data/raw/insat3d/fani/`)
4. **Execute Generalized Alignment CLI**:
   ```bash
   python scripts/build_multimodal_dataset.py --storm-id 2019116N02090
   ```
   Outputs:
   - `data/processed/fani_alignment_manifest.csv`
   - `data/processed/fani_rejected.csv`
5. **Update Inventory & Manifest**:
   ```bash
   python scripts/build_storm_inventory.py
   ```
   Automatically updates `data/STORM_INVENTORY.md` and `data/multimodal_manifest.json`.

---

## 10. Current Limitations & Roadmap

### Current Limitations
1. **Single Confirmed Full Multimodal Storm**: Only Cyclone Amphan currently possesses verified local INSAT-3D HDF5 files and ERA5 GRIB reanalysis.
2. **Satellite Volume**: The remaining 140 modern INSAT-3D era cyclones (2014–2025) currently reside in `IBTRACS_ONLY` status pending raw data acquisition.
3. **No Training in Phase 11**: By design, no model training was executed during this phase. Training on Amphan alone would contradict the multi-storm mandate.

### Phase 12+ Roadmap
- **Data Ingestion**: Acquire INSAT-3D and ERA5 data for candidate expansion storms (e.g. Fani, Tauktae, Biparjoy, Mocha).
- **Multi-Storm Training**: Train unified multi-modal fusion architecture across disjoint storm splits.
- **Out-of-Sample Evaluation**: Report MAE/RMSE and lead-time curves evaluated strictly on held-out cyclones.
