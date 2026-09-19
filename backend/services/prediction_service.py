"""Inference service abstraction for cyclone prediction.

Defines the complete input -> preprocess -> inference -> postprocess lifecycle.
Enforces strict model readiness: rejects inference if no approved checkpoint is loaded.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Dict, Any
import logging

from backend.config import settings
from backend.schemas.prediction import PredictionRequest, PredictionResponse

logger = logging.getLogger(__name__)


class ModelNotLoadedError(Exception):
    """Raised when an inference request is received but no trained PyTorch model is loaded."""
    pass


class PredictionService:
    """Inference lifecycle manager for cyclone intensity and track models.

    Lifecycle:
        1. Preprocessing: Validate input coordinates and format feature vectors.
        2. Inference: Execute forward pass on PyTorch model in eval mode.
        3. Postprocessing: Denormalize outputs and assemble structured PredictionResponse.
    """

    def __init__(self, checkpoint_path: Optional[Path] = None) -> None:
        self.checkpoint_path = checkpoint_path or settings.model_checkpoint_path
        self._model = None
        self._is_loaded = False
        self._load_checkpoint()

    @property
    def is_model_loaded(self) -> bool:
        """Check if the model checkpoint is loaded into memory and ready for inference."""
        return self._is_loaded

    def _load_checkpoint(self) -> bool:
        """Attempt to load real PyTorch model weights if present on disk.

        Does NOT create or initialize un-trained weights.
        """
        if not self.checkpoint_path.exists() or self.checkpoint_path.is_dir():
            logger.info(
                f"No model checkpoint found at {self.checkpoint_path}. Prediction service will remain in standby."
            )
            self._model = None
            self._is_loaded = False
            return False

        try:
            import torch
            checkpoint = torch.load(self.checkpoint_path, map_location=settings.device)
            # Future Phase: instantiate model class and load_state_dict
            self._model = checkpoint
            self._is_loaded = True
            logger.info(f"Successfully loaded model checkpoint from {self.checkpoint_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to load checkpoint at {self.checkpoint_path}: {e}")
            self._model = None
            self._is_loaded = False
            return False

    def preprocess(self, request: PredictionRequest) -> Any:
        """Step 1: Convert raw API request schema into model input tensors."""
        # For baseline row-wise model: input is [latitude, longitude]
        lat = request.current_observation.latitude
        lon = request.current_observation.longitude
        return [lat, lon]

    def infer(self, features: Any) -> Any:
        """Step 2: Forward pass through PyTorch model."""
        if not self._is_loaded or self._model is None:
            raise ModelNotLoadedError(
                f"Prediction service is unavailable: No trained model checkpoint loaded at '{self.checkpoint_path}'. "
                f"Please train and save model weights before requesting predictions."
            )
        # Real PyTorch forward pass will execute here once checkpoint is supplied.
        raise NotImplementedError("Model execution logic requires trained PyTorch checkpoint.")

    def postprocess(self, raw_output: Any, request: PredictionRequest) -> PredictionResponse:
        """Step 3: Convert raw model output tensor into structured PredictionResponse."""
        raise NotImplementedError("Postprocessing requires valid model output.")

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
