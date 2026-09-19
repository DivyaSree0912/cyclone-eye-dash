"""Prediction heads for cyclone trajectory track and wind intensity."""

from ml.models.heads.track_head import TrackPredictionHead
from ml.models.heads.intensity_head import IntensityPredictionHead

__all__ = ["TrackPredictionHead", "IntensityPredictionHead"]
