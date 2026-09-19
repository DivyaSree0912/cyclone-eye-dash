"""Minimal API tests for Phase 4 FastAPI endpoints."""

import pytest
from fastapi.testclient import TestClient
from backend.main import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def test_health_endpoint(client: TestClient):
    """GET /health must return status ok, service identity, and model_loaded=False."""
    response = client.get("/health")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "moes-cyclone-ai-predictor"
    assert "version" in data
    assert "timestamp_utc" in data
    # Real weights are not present in the repo, so model_loaded must be False
    assert data["model_loaded"] is False


def test_prediction_endpoint_model_not_loaded(client: TestClient):
    """POST /api/predict must return HTTP 503 and not return any fake predictions when model is not loaded."""
    payload = {
        "storm_id": "AMPHAN_2020",
        "current_observation": {
            "latitude": 15.0,
            "longitude": 86.6,
            "wind_knots": 115.0,
            "timestamp": "2020-05-18T00:00:00Z",
        },
        "forecast_lead_hours": [12, 24, 36],
    }

    response = client.post("/api/predict", json=payload)
    # Must fail with 503 Service Unavailable since weights are not present
    assert response.status_code == 503

    err = response.json()
    assert "detail" in err
    # Confirm error detail states model is not loaded and does not invent predictions
    detail_str = str(err["detail"])
    assert "No trained model checkpoint loaded" in detail_str or "unavailable" in detail_str.lower()
