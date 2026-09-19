# Multimodal Cyclone Architecture Specification (Phase 8 Scaffolding)

This document specifies the modular neural architecture scaffolding designed for the future multimodal cyclone prediction model of the **MoES Cyclone AI Predictor** (SIH26070).

---

## 1. Purpose & Overview

The objective of the multimodal architecture is to jointly exploit complementary meteorological signals:
1. **Kinematics & History:** Numerical storm positions and intensity from **IBTrACS**.
2. **Atmospheric & Oceanic Environment:** Large-scale thermodynamic and dynamical drivers from **ERA5** reanalysis.
3. **Cloud Convection & Eye Morphology:** High-resolution multi-spectral cloud imagery from **INSAT-3D**.

```
IBTrACS track features  ───> TrackEncoder (MLP)
                                   │
                                   ▼
ERA5 weather features   ───> EnvironmentEncoder (MLP) ───> MultimodalFusion ───> TemporalModel (TBD) ──┬──> TrackPredictionHead (lat, lon)
                                   │                                                                   │
                                   ▼                                                                   └──> IntensityPredictionHead (wind)
INSAT-3D satellite scan ───> SatelliteEncoder (CNN)
```

---

## 2. Baseline Model vs. Multimodal Model

| Dimension | Phase 3 / 7 Baseline (`BaselineFFN`) | Future Multimodal Model (`CycloneMultimodalModel`) |
|---|---|---|
| **Inputs** | 2 features: $[\text{Latitude}, \text{Longitude}]$ | Multimodal: Trajectory history + ERA5 weather + INSAT-3D imagery |
| **Model Type** | 3-layer Feed-Forward Network | Hybrid CNN + Multi-MLP + Cross-Modal Fusion + Temporal Sequence Model |
| **Parameters** | 233 parameters | Modular, scalable backbone |
| **Output** | Single scalar: current wind speed | Multi-horizon trajectory $[(lat, lon)_{t+1}, \dots]$ & intensity $[wind_{t+1}, \dots]$ |
| **Role in Project** | Benchmark reference point | Target operational prediction system |
| **Current Status** | Fully implemented and structured | **Architectural scaffolding only** (data approval pending) |

---

## 3. Data Roles

- **IBTrACS:** Provides the fundamental sequence of storm center coordinates, forward velocity vector, central atmospheric pressure, and maximum sustained wind speeds.
- **ERA5 Reanalysis:** Provides environmental steering flow, vertical wind shear ($200\text{ hPa} - 850\text{ hPa}$), low-level relative vorticity, mid-tropospheric moisture, and Sea Surface Temperature (SST).
- **INSAT-3D Satellite:** Captures deep convection, eye formation/decay, cloud top temperatures (via Thermal Infrared TIR1/TIR2), water vapor transport (WV), and visible reflectivity (VIS).

---

## 4. Architectural Modules

### 4.1 Track Encoder (`ml/models/encoders/track_encoder.py`)
- **Type:** Multi-layer Perceptron (Linear $\to$ ReLU $\to$ Dropout $\to$ Linear $\to$ LayerNorm)
- **Input:** Numerical vector of shape `(batch, input_dim)` or `(batch, seq_len, input_dim)`
- **Output:** Latent track embedding of shape `(batch, seq_len, embed_dim)`

### 4.2 Environment Encoder (`ml/models/encoders/environment_encoder.py`)
- **Type:** Multi-layer Perceptron with Layer Normalization
- **Input:** Environmental vector of shape `(batch, input_dim)` or `(batch, seq_len, input_dim)`
- **Output:** Latent environment embedding of shape `(batch, seq_len, embed_dim)`

### 4.3 Satellite CNN Encoder (`ml/models/encoders/satellite_encoder.py`)
- **Type:** 2D Convolutional Neural Network (3 Conv2D blocks with BatchNorm, ReLU, and MaxPool + Adaptive Average Pooling + LayerNorm projection)
- **Input:** Multi-spectral image patch of shape `(batch, C, H, W)` or `(batch, seq_len, C, H, W)`
- **Output:** Spatial visual embedding of shape `(batch, seq_len, embed_dim)`
- **XAI Extensibility:** Convolutional feature maps are preserved before global pooling, enabling future **Grad-CAM** saliency visualization.

### 4.4 Multimodal Fusion (`ml/models/fusion/multimodal_fusion.py`)
- **Type:** Concatenation followed by joint projection (Linear $\to$ LayerNorm $\to$ ReLU $\to$ Dropout)
- **Input:** $[emb_{track}, emb_{env}, emb_{sat}]$
- **Output:** Shared multimodal representation of shape `(batch, seq_len, fused_dim)`

### 4.5 Temporal Modeling Interface (`ml/models/temporal/temporal_model.py`)
- **Contract:** Abstract Base Class `TemporalModelBase(nn.Module)` accepting sequence tensor `(batch, seq_len, fused_dim)` and outputting unified temporal state `(batch, temporal_dim)`.
- **Why the final temporal architecture is intentionally TBD:**
  The decision between **ConvLSTM**, **recurrent backbones (GRU/LSTM)**, and **Spatio-Temporal Transformers** requires empirical evaluation on real multi-temporal INSAT-3D imagery (sampling frequency, missing frame distribution, and sequence length). Making a premature selection without empirical data would compromise architecture design.
- **Testing Placeholder:** `TemporalModelPlaceholder` provides a minimal 1-layer GRU sequence aggregator to verify end-to-end data flow and tensor shape integrity.

### 4.6 Forecast Heads (`ml/models/heads/`)
- **TrackPredictionHead:** Projects temporal state to future coordinates `(batch, num_forecast_steps, 2)`.
- **IntensityPredictionHead:** Projects temporal state to future wind speeds `(batch, num_forecast_steps, 1)`.

---

## 5. Implementation Status

### IMPLEMENTED NOW (Phase 8):
- Modular component classes: `TrackEncoder`, `EnvironmentEncoder`, `SatelliteEncoder`, `MultimodalFusion`, `TemporalModelBase`, `TemporalModelPlaceholder`, `TrackPredictionHead`, `IntensityPredictionHead`, `CycloneMultimodalModel`.
- Architecture configuration template: `configs/multimodal_template.yaml`.
- Shape verification unit tests: `tests/test_multimodal_architecture.py`.
- Interface documentation and tensor contracts.

### NOT IMPLEMENTED (Pending Dataset Approval & Next Phases):
- Real INSAT-3D dataset ingestion (pending MOSDAC / government access).
- Multimodal aligned dataset generation.
- Model training or checkpoint creation.
- Final temporal backbone selection (ConvLSTM vs. Transformer).
- Operational 24/48/72-hour forecast execution.
- Grad-CAM explainability heatmaps.
- Physics-informed loss functions.
- Quantitative multimodal performance benchmarking.
