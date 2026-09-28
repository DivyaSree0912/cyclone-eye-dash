"""FastAPI backend application configuration using Pydantic Settings."""

from __future__ import annotations

from pathlib import Path
from typing import List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment or .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "MoES Cyclone AI Predictor API"
    app_version: str = "0.1.0"
    environment: str = Field(default="development", description="Current runtime environment (development, production)")

    # Server binding
    host: str = Field(default="0.0.0.0", alias="BACKEND_HOST")
    port: int = Field(default=8000, alias="BACKEND_PORT")
    reload: bool = Field(default=True, alias="BACKEND_RELOAD")

    # Model and Data paths
    data_dir: Path = Field(default=Path("./data"), alias="DATA_DIR")
    checkpoints_dir: Path = Field(default=Path("./checkpoints"), alias="CHECKPOINTS_DIR")
    model_checkpoint_path: Path = Field(
        default=Path("./checkpoints/best/model.pt"),
        alias="MODEL_CHECKPOINT_PATH",
        description="Path to production PyTorch checkpoint",
    )
    device: str = Field(default="cpu", alias="DEVICE")

    # CORS origins
    cors_origins: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    # ── Live Data Ingestion (Phase 12B) ──────────────────────────────────────
    # Master switch for the live data ingestion layer.
    live_data_enabled: bool = Field(
        default=True,
        alias="LIVE_DATA_ENABLED",
        description="Enable/disable the entire live data ingestion layer.",
    )
    # IMD/RSMC New Delhi public advisory adapter
    imd_rsmc_enabled: bool = Field(
        default=True,
        alias="IMD_RSMC_ENABLED",
        description="Enable/disable the IMD/RSMC cyclone bulletin adapter.",
    )
    # NWP environmental data adapter
    nwp_enabled: bool = Field(
        default=True,
        alias="NWP_ENABLED",
        description="Enable/disable the NWP environmental data adapter.",
    )
    nwp_provider: str = Field(
        default="noaa_gfs",
        alias="NWP_PROVIDER",
        description="NWP data provider. Currently only 'noaa_gfs' is implemented.",
    )
    # Cache TTL in seconds (default 30 minutes)
    live_cache_ttl_seconds: int = Field(
        default=1800,
        alias="LIVE_CACHE_TTL_SECONDS",
        description="In-memory cache TTL for live data responses, in seconds.",
    )
    # HTTP request timeout for upstream live data sources
    live_request_timeout_seconds: int = Field(
        default=30,
        alias="LIVE_REQUEST_TIMEOUT_SECONDS",
        description="HTTP request timeout for live upstream data sources, in seconds.",
    )


settings = Settings()
