# Phase 7 — Baseline Model & Evaluation Specification

This document details the training, evaluation, normalization, and splitting methodology for the **Phase 3 / Phase 7 Baseline Model** of the **MoES Cyclone AI Predictor** (SIH26070).

---

## 1. Baseline Model Definition & Scope

> [!IMPORTANT]
> **This is a coordinate-only proof-of-concept baseline.**
> - It maps: $[\text{Latitude}, \text{Longitude}] \to \text{Wind Speed (knots)}$
> - Architecture: `Linear(2, 16) -> ReLU -> Linear(16, 8) -> ReLU -> Linear(8, 1)` (233 parameters)
> - **It is NOT the final cyclone prediction model.**
> - It does **NOT** ingest ERA5 atmospheric/oceanic fields or INSAT-3D satellite imagery.
> - **Purpose:** Establish an initial quantitative reference benchmark against which subsequent multimodal sequence models (Phases 8–10) can be measured.

---

## 2. Dataset Splitting Strategies

| Strategy | When Used | Mechanism | Leakage Prevention |
|---|---|---|---|
| **`contiguous_temporal`** | Single-cyclone datasets (e.g. Cyclone Amphan, 44 points) | Chronological slicing: $[0 : N_{train}] \to \text{train}$, $[N_{train} : N_{train}+N_{val}] \to \text{val}$, remainder $\to \text{test}$ (Default: 70% / 15% / 15%). | Temporal correlation is strictly ordered; no future observations appear in the training set. |
| **`storm_level`** | Multi-cyclone datasets | Grouping by unique storm identifier (`storm_id`). All observations of a given cyclone belong entirely to train, validation, or test. | Zero cross-cyclone data leakage; models are evaluated on unseen storm systems. |

---

## 3. Normalization Strategy (Zero Leakage)

- **Computation:** Normalization statistics (mean $\mu_{train}$ and standard deviation $\sigma_{train}$) are computed **strictly from the training split**.
$$\mu_{lat}, \sigma_{lat} = \text{mean}(lat_{train}), \text{std}(lat_{train})$$
$$\mu_{wind}, \sigma_{wind} = \text{mean}(wind_{train}), \text{std}(wind_{train})$$
- **Application:** Validation and test splits are transformed using the exact $\mu_{train}, \sigma_{train}$. Validation/test data is never used to compute or adjust normalization parameters.
- **Packaging:** The exact $\mu_{train}, \sigma_{train}$ are packaged inside the model checkpoint dictionary under `"norm_stats"`, allowing the inference service to denormalize predictions without external configuration.

---

## 4. Evaluation Metrics (Reported in Knots)

Predictions are denormalized back to physical units (knots) before metric computation:

1. **Mean Absolute Error (MAE):**
   $$\text{MAE} = \frac{1}{N} \sum_{i=1}^N |y_i - \hat{y}_i| \quad (\text{knots})$$
2. **Root Mean Squared Error (RMSE):**
   $$\text{RMSE} = \sqrt{\frac{1}{N} \sum_{i=1}^N (y_i - \hat{y}_i)^2} \quad (\text{knots})$$
3. **Mean Squared Error (MSE):**
   $$\text{MSE} = \frac{1}{N} \sum_{i=1}^N (y_i - \hat{y}_i)^2 \quad (\text{knots}^2)$$
4. **Coefficient of Determination ($R^2$):**
   $$R^2 = 1 - \frac{\sum (y_i - \hat{y}_i)^2}{\sum (y_i - \bar{y})^2}$$

---

## 5. Checkpoint Structure

Checkpoints saved to `checkpoints/baseline/best.pt` adhere to this schema:

```python
{
    "epoch": 82,
    "model_state_dict": OrderedDict(...),
    "optimizer_state_dict": dict(...),
    "train_loss": 0.0412,
    "val_loss": 0.0581,
    "norm_stats": {
        "feature_mean": [15.2, 86.4],
        "feature_std": [2.8, 2.1],
        "target_mean": [75.0],
        "target_std": [25.5]
    },
    "config": dict(...),
    "model_type": "baseline_ffn",
    "architecture": "Linear(2,16) -> ReLU -> Linear(16,8) -> ReLU -> Linear(8,1)"
}
```

---

## 6. Execution Commands

```bash
# 1. Train baseline model (requires real data at data/raw/ibtracs/amphan.csv)
python scripts/train_baseline.py --config configs/baseline.yaml --data data/raw/ibtracs/amphan.csv

# 2. Standalone evaluation of saved checkpoint
python scripts/evaluate_baseline.py --checkpoint checkpoints/baseline/best.pt --data data/raw/ibtracs/amphan.csv
```
