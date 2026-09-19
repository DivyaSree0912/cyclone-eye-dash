"""Pydantic schemas for cyclone prediction and health endpoints."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., example="ok")
    service: str = Field(..., example="moes-cyclone-ai-predictor")
    version: str = Field(..., example="0.1.0")
    timestamp_utc: datetime
    model_loaded: bool = Field(..., description="Indicates whether a trained PyTorch checkpoint is loaded and ready")
    environment: str = Field(..., example="development")


class CycloneObservationInput(BaseModel):
    """Single observation point representation."""
    latitude: float = Field(..., ge=-90.0, le=90.0, description="Latitude in decimal degrees (-90 to 90)")
    longitude: float = Field(..., ge=-180.0, le=180.0, description="Longitude in decimal degrees (-180 to 180)")
    timestamp: Optional[datetime] = Field(default=None, description="Observation timestamp in UTC")
    wind_knots: Optional[float] = Field(default=None, ge=0.0, description="Observed maximum sustained wind speed in knots")
    environmental_features: Optional[Dict[str, float]] = Field(
        default=None,
        description="Optional pre-extracted ERA5 environmental features (e.g. sst, u10, v10)",
    )
    satellite_features: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Extensibility slot for future INSAT-3D multi-spectral channel descriptors or patch paths",
    )


class PredictionRequest(BaseModel):
    """Prediction request schema supporting current observations and sequence history."""
    storm_id: Optional[str] = Field(default=None, example="AMPHAN_2020")
    current_observation: CycloneObservationInput
    track_history: Optional[List[CycloneObservationInput]] = Field(
        default=None,
        description="Optional historical observations along the track for sequence models",
    )
    forecast_lead_hours: List[int] = Field(default=[12, 24, 36], description="Desired forecast horizons in hours")


class ForecastPoint(BaseModel):
    """Predicted future cyclone state."""
    lead_time_hours: int = Field(..., example=12)
    predicted_latitude: Optional[float] = Field(default=None, ge=-90.0, le=90.0)
    predicted_longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0)
    predicted_wind_knots: float = Field(..., ge=0.0, description="Predicted maximum sustained wind in knots")
    confidence_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)


class PredictionResponse(BaseModel):
    """Structured response returned by model prediction endpoint."""
    storm_id: Optional[str] = None
    model_version: str
    prediction_timestamp_utc: datetime
    forecast: List[ForecastPoint]
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ModelNotReadyErrorResponse(BaseModel):
    """Error payload returned when model is queried before trained weights are loaded."""
    detail: str = Field(..., example="Prediction service is unavailable: No trained model checkpoint loaded.")
    model_loaded: bool = False
    expected_checkpoint_path: str
