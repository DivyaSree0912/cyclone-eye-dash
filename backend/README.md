# Backend Architecture & Inference Flow

This document outlines the API design, inference service, and data communication flow for the **MoES Cyclone AI Predictor** (SIH26070).

---

## 1. System Communication Flow

```
┌─────────────────────────────────────────────────────────────┐
│ 1. Presentation Layer (React 19 / Leaflet Dashboard)        │
│    - User views cyclone map or triggers forecast request    │
│    - TanStack Query hook makes HTTP request to /api/predict │
└──────────────────────────────┬──────────────────────────────┘
                               │ HTTP POST (JSON)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. API Layer (FastAPI)                                      │
│    - backend/main.py & backend/api/predictions.py           │
│    - CORS validation (localhost:5173 -> localhost:8000)      │
│    - Validates request payload against Pydantic schemas     │
└──────────────────────────────┬──────────────────────────────┘
                               │ Structured PredictionRequest
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. Inference Service Layer                                  │
│    - backend/services/prediction_service.py                 │
│    - Readiness check: verifies genuine PyTorch weights      │
│    - Preprocessing: maps (lat, lon) -> tensor (1, 2)        │
│    - If checkpoint missing: rejects request (HTTP 503)      │
└──────────────────────────────┬──────────────────────────────┘
                               │ Normalized Tensor Input (1, 2)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. ML Model Layer (Phase 3 Baseline PyTorch)                │
│    - ml/models/baseline_ffn.py: BaselineFFN                 │
│    - Linear(2,16) -> ReLU -> Linear(16,8) -> ReLU -> (8,1)  │
│    - Executes forward pass in torch.no_grad() eval() mode   │
│    - Returns raw output tensor of shape (1, 1)              │
└──────────────────────────────┬──────────────────────────────┘
                               │ Raw Output Tensor (1, 1)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ 5. Postprocessing & Response Formatter                      │
│    - Denormalizes output using training statistics          │
│    - Assembles PredictionResponse with forecast points      │
│    - Returns JSON response to React dashboard               │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Model Checkpoints & Loading

- **Expected Checkpoint Path:** `checkpoints/best/model.pt` (configured via `MODEL_CHECKPOINT_PATH` in `.env`).
- **Loading Mechanism:**
  - `PredictionService` inspects the path on startup.
  - If a `.pt` file exists, it safely loads the state dictionary onto the configured device (CPU by default) and puts the model in `eval()` mode.
  - If no checkpoint is present, `is_model_loaded` remains `False`, and `GET /health` reports `model_loaded: false`.
- **Phase 3 Baseline Notice:**
  - The current model is the **233-parameter development baseline** ($[lat, lon] \to wind$).
  - It is a development proof-of-concept, not the final operational prediction system.
  - In later phases, this inference service will be updated to load the multimodal sequence model (IBTrACS + ERA5 + INSAT-3D).

---

## 3. No-Fake-Prediction Policy

- When no verified checkpoint is present, the API strictly returns **HTTP 503 Service Unavailable**.
- No synthetic, mock, heuristic, or randomized predictions are ever returned by production inference code.

---

## 4. Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Service status, timestamp, and real `model_loaded` readiness boolean |
| `POST` | `/api/predict` | Executes real PyTorch inference (HTTP 503 if checkpoint missing) |
| `GET` | `/docs` | Interactive Swagger / OpenAPI documentation |

---

## 5. How to Start the Server

Once Python dependencies are installed in your virtual environment:

```bash
# From project root:
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

Interactive API documentation will be accessible at:
- `http://localhost:8000/docs`
- `http://localhost:8000/health`
