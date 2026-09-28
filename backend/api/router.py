"""Central API router grouping all domain-specific endpoints."""

from __future__ import annotations

from fastapi import APIRouter
from backend.api.predictions import router as predictions_router
from backend.api.live import router as live_router

api_router = APIRouter(prefix="/api")
api_router.include_router(predictions_router)
api_router.include_router(live_router)
