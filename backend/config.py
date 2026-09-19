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


settings = Settings()
