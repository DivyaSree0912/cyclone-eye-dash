"""Inference service connecting FastAPI to the Phase 3 baseline PyTorch model.

Defines the complete input -> preprocess -> inference -> postprocess lifecycle.
Enforces strict model readiness: rejects inference if no approved checkpoint is loaded.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
import logging

import numpy as np

from backend.config import settings
from backend.schemas.prediction import (
    ForecastPoint,
    PredictionRequest,
    PredictionResponse,
)

logger = logging.getLogger(__name__)


class ModelNotLoadedError(Exception):
    """Raised when an inference request is received but no trained PyTorch model is loaded."""
    pass


class PredictionService:
    """Inference lifecycle manager for the Phase 3 baseline cyclone prediction model.

    Model Architecture:
        Linear(2, 16) -> ReLU -> Linear(16, 8) -> ReLU -> Linear(8, 1)
        Input:  [latitude, longitude] -> shape (1, 2)
        Output: [predicted_wind]      -> shape (1, 1)

    Lifecycle:
        1. Preprocessing: Format (lat, lon) into tensor (1, 2), apply normalization if packaged.
        2. Inference: Execute forward pass on PyTorch model in eval() mode with torch.no_grad().
        3. Postprocessing: Denormalize outputs and assemble structured PredictionResponse.
    """

    def __init__(self, checkpoint_path: Optional[Path] = None) -> None:
        self.checkpoint_path = checkpoint_path or settings.model_checkpoint_path
        self._model = None
        self._norm_stats: Optional[Dict[str, Any]] = None
        self._is_loaded = False
        self._load_checkpoint()

    @property
    def is_model_loaded(self) -> bool:
        """Check if the model checkpoint is loaded into memory and ready for inference."""
        return self._is_loaded

    def _load_checkpoint(self) -> bool:
        """Attempt to load real PyTorch model weights if present on disk.

        Does NOT create or initialize synthetic/fake weights.
        """
        if not self.checkpoint_path.exists() or not self.checkpoint_path.is_file():
            logger.info(
                f"No model checkpoint found at {self.checkpoint_path}. Prediction service will remain in standby."
            )
            self._model = None
            self._norm_stats = None
            self._is_loaded = False
            return False

        try:
            import torch
            from ml.models.baseline_ffn import BaselineFFN

            model = BaselineFFN(input_dim=2, hidden_dims=[16, 8], output_dim=1)
            target_device = torch.device(settings.device if torch.cuda.is_available() and settings.device != "cpu" else "cpu")

            checkpoint = torch.load(self.checkpoint_path, map_location=target_device)

            if isinstance(checkpoint, dict) and "model_state_dict" in checkpoint:
                model.load_state_dict(checkpoint["model_state_dict"])
                self._norm_stats = checkpoint.get("norm_stats", None)
            elif isinstance(checkpoint, dict):
                model.load_state_dict(checkpoint)
                self._norm_stats = None
            else:
                raise ValueError(f"Unsupported checkpoint structure in {self.checkpoint_path}")

            model.to(target_device)
            model.eval()

            self._model = model
            self._is_loaded = True
            logger.info(f"Successfully loaded baseline model checkpoint from {self.checkpoint_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to load checkpoint at {self.checkpoint_path}: {e}")
            self._model = None
            self._norm_stats = None
            self._is_loaded = False
            return False

    def preprocess(self, request: PredictionRequest) -> Any:
        """Step 1: Convert raw API request schema into model input tensor.

        Input shape: (1, 2) representing [[latitude, longitude]]
        """
        import torch

        lat = float(request.current_observation.latitude)
        lon = float(request.current_observation.longitude)

        features = np.array([[lat, lon]], dtype=np.float32)

        # Apply normalization if packaged with model checkpoint
        if self._norm_stats is not None:
            f_mean = self._norm_stats.get("feature_mean")
            f_std = self._norm_stats.get("feature_std")
            if f_mean is not None and f_std is not None:
                features = (features - f_mean) / f_std

        target_device = torch.device(settings.device if torch.cuda.is_available() and settings.device != "cpu" else "cpu")
        return torch.tensor(features, dtype=torch.float32, device=target_device)

    def infer(self, features: Any) -> Any:
        """Step 2: Forward pass through PyTorch baseline model in eval mode.

        Output shape: (1, 1) representing [[predicted_wind]]
        """
        if not self._is_loaded or self._model is None:
            raise ModelNotLoadedError(
                f"Prediction service is unavailable: No trained model checkpoint loaded at '{self.checkpoint_path}'. "
                f"Please train and place approved model weights before requesting predictions."
            )

        import torch

        with torch.no_grad():
            output = self._model(features)
        return output

    def postprocess(self, raw_output: Any, request: PredictionRequest) -> PredictionResponse:
        """Step 3: Convert raw model output tensor into structured PredictionResponse."""
        raw_val = float(raw_output.squeeze().item())

        # Denormalize target if normalization stats are present
        if self._norm_stats is not None:
            t_mean = self._norm_stats.get("target_mean")
            t_std = self._norm_stats.get("target_std")
            if t_mean is not None and t_std is not None:
                t_m = float(np.squeeze(t_mean))
                t_s = float(np.squeeze(t_std))
                raw_val = raw_val * t_s + t_m

        # Wind speed cannot be negative
        predicted_wind = max(0.0, raw_val)

        forecast_points: List[ForecastPoint] = [
            ForecastPoint(
                lead_time_hours=h,
                predicted_latitude=request.current_observation.latitude,
                predicted_longitude=request.current_observation.longitude,
                predicted_wind_knots=round(predicted_wind, 2),
                confidence_score=None,
            )
            for h in request.forecast_lead_hours
        ]

        return PredictionResponse(
            storm_id=request.storm_id,
            model_version="baseline_ffn_2_16_8_1",
            prediction_timestamp_utc=datetime.now(timezone.utc),
            forecast=forecast_points,
            metadata={
                "architecture": "Linear(2,16) -> ReLU -> Linear(16,8) -> ReLU -> Linear(8,1)",
                "model_type": "baseline_ffn",
                "parameters": 233,
                "input_features": ["latitude", "longitude"],
                "target_feature": "wind_knots",
                "status": "baseline_proof_of_concept",
                "note": "Development baseline only. Not the final operational cyclone prediction model.",
            },
        )

    def predict(self, request: PredictionRequest) -> PredictionResponse:
        """Orchestrate end-to-end inference request."""
        if not self.is_model_loaded:
            raise ModelNotLoadedError(
                f"Prediction service is unavailable: No trained model checkpoint loaded at '{self.checkpoint_path}'."
            )

        features = self.preprocess(request)
        raw_output = self.infer(features)
        return self.postprocess(raw_output, request)


# Global singleton instance
prediction_service = PredictionService()
