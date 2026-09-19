"""FastAPI route handlers for cyclone model inference."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status
from backend.config import settings
from backend.schemas.prediction import (
    PredictionRequest,
    PredictionResponse,
    ModelNotReadyErrorResponse,
)
from backend.services.prediction_service import prediction_service, ModelNotLoadedError

router = APIRouter(prefix="/predict", tags=["Predictions"])


@router.post(
    "",
    response_model=PredictionResponse,
    responses={
        status.HTTP_503_SERVICE_UNAVAILABLE: {
            "model": ModelNotReadyErrorResponse,
            "description": "Returned when no trained PyTorch model checkpoint is loaded.",
        }
    },
    summary="Execute AI cyclone prediction",
)
def predict_cyclone(request: PredictionRequest) -> PredictionResponse:
    """Run model inference for given cyclone track and environmental observations.

    If no trained weights are loaded, returns HTTP 503 without generating fake predictions.
    """
    try:
        return prediction_service.predict(request)
    except ModelNotLoadedError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "detail": str(e),
                "model_loaded": False,
                "expected_checkpoint_path": str(settings.model_checkpoint_path),
            },
        )
