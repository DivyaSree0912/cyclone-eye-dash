"""API and inference integration tests for Phase 4 & Phase 6."""

from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.schemas.prediction import PredictionRequest, CycloneObservationInput
from backend.services.prediction_service import PredictionService, ModelNotLoadedError


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def test_health_endpoint(client: TestClient):
    """GET /health must return status ok, service identity, and current model_loaded state."""
    response = client.get("/health")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "moes-cyclone-ai-predictor"
    assert "version" in data
    assert "timestamp_utc" in data
    assert data["model_loaded"] is True


def test_prediction_endpoint_with_model_loaded(client: TestClient):
    """POST /api/predict must execute real model inference and return 200 when checkpoint is loaded."""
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
    assert response.status_code == 200
    res = response.json()
    assert res["storm_id"] == "AMPHAN_2020"
    assert res["model_version"] == "baseline_ffn_2_16_8_1"
    assert len(res["forecast"]) == 3
    for fc in res["forecast"]:
        assert fc["predicted_wind_knots"] > 0.0


def test_prediction_endpoint_model_not_loaded(client: TestClient, monkeypatch):
    """POST /api/predict must return HTTP 503 without fake predictions when model is not loaded."""
    from backend.services.prediction_service import prediction_service
    monkeypatch.setattr(prediction_service, "_is_loaded", False)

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
    assert response.status_code == 503

    err = response.json()
    assert "detail" in err
    detail_str = str(err["detail"])
    assert "No trained model checkpoint loaded" in detail_str or "unavailable" in detail_str.lower()


def test_prediction_request_validation_error(client: TestClient):
    """POST /api/predict must reject invalid latitude / longitude with 422."""
    bad_payload = {
        "current_observation": {
            "latitude": 105.0,  # Invalid: > 90
            "longitude": 86.6,
        },
    }
    response = client.post("/api/predict", json=bad_payload)
    assert response.status_code == 422


def test_prediction_service_lifecycle_with_test_fixture(tmp_path: Path):
    """Test full PredictionService lifecycle using an isolated temporary checkpoint fixture."""
    import torch
    from ml.models.baseline_ffn import BaselineFFN

    # 1. Create a dummy model and save state_dict to a temporary test directory
    test_model = BaselineFFN(input_dim=2, hidden_dims=[16, 8], output_dim=1)
    test_ckpt_path = tmp_path / "test_model.pt"

    torch.save(
        {
            "epoch": 1,
            "model_state_dict": test_model.state_dict(),
            "norm_stats": {
                "feature_mean": [15.0, 86.0],
                "feature_std": [2.0, 2.0],
                "target_mean": [60.0],
                "target_std": [20.0],
            },
        },
        test_ckpt_path,
    )

    # 2. Instantiate PredictionService targeting this test checkpoint
    service = PredictionService(checkpoint_path=test_ckpt_path)
    assert service.is_model_loaded is True

    # 3. Test end-to-end prediction execution
    req = PredictionRequest(
        storm_id="TEST_STORM",
        current_observation=CycloneObservationInput(latitude=15.0, longitude=86.0),
        forecast_lead_hours=[12, 24],
    )

    resp = service.predict(req)
    assert resp.storm_id == "TEST_STORM"
    assert resp.model_version == "baseline_ffn_2_16_8_1"
    assert len(resp.forecast) == 2
    assert resp.forecast[0].lead_time_hours == 12
    assert resp.forecast[1].lead_time_hours == 24
    assert resp.forecast[0].predicted_wind_knots >= 0.0
    assert resp.metadata["parameters"] == 233
