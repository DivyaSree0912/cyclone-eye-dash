"""FastAPI application entry point for the MoES Cyclone AI Predictor backend."""

from __future__ import annotations

from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import settings
from backend.api.router import api_router
from backend.schemas.prediction import HealthResponse
from backend.services.prediction_service import prediction_service

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Backend API serving AI/ML-based cyclone tracking, intensity prediction, "
        "and environmental reanalysis data for the MoES Cyclone AI Predictor (SIH26070)."
    ),
)

# Configure CORS for local React / Vite frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["System"],
    summary="Service health check",
)
def health_check() -> HealthResponse:
    """Verify backend operational status and model readiness."""
    return HealthResponse(
        status="ok",
        service="moes-cyclone-ai-predictor",
        version=settings.app_version,
        timestamp_utc=datetime.now(timezone.utc),
        model_loaded=prediction_service.is_model_loaded,
        environment=settings.environment,
    )


# Include domain API routes under /api
app.include_router(api_router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "backend.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
    )
