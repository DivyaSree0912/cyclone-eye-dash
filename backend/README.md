# Backend Architecture & Inference Flow

This document outlines the API design and data communication flow for the **MoES Cyclone AI Predictor** (SIH26070).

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
│    - Preprocessing: maps (lat, lon, env) to model tensors   │
│    - If checkpoint missing: rejects request (HTTP 503)      │
└──────────────────────────────┬──────────────────────────────┘
                               │ Normalized Tensor Input
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. ML Model Layer (PyTorch)                                 │
│    - ml/models/baseline_ffn.py (or future sequence/fusion)  │
│    - Executes forward pass in torch.no_grad() eval mode     │
│    - Returns raw output tensor                              │
└──────────────────────────────┬──────────────────────────────┘
                               │ Raw Output Tensor
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ 5. Postprocessing & Response Formatter                      │
│    - Denormalizes output using training statistics          │
│    - Assembles PredictionResponse with forecast points      │
│    - Returns JSON response to React dashboard               │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Model Readiness & No-Fake-Prediction Policy

- If no verified checkpoint exists at `checkpoints/best/model.pt`, `prediction_service.is_model_loaded` is `False`.
- The `/api/predict` endpoint returns **HTTP 503 Service Unavailable** with clear details.
- No synthetic, mock, or randomized predictions are ever returned by the API.

---

## 3. Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Service status, timestamp, and `model_loaded` readiness boolean |
| `POST` | `/api/predict` | Executes cyclone prediction when trained weights are loaded |
| `GET` | `/docs` | Interactive Swagger / OpenAPI documentation |

---

## 4. How to Start the Server

Once Python dependencies are installed in your virtual environment:

```bash
# From project root:
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

Interactive API documentation will be accessible at:
- `http://localhost:8000/docs`
- `http://localhost:8000/health`
