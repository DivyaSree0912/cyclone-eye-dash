"""Top-level multimodal architecture composing track, environmental, and satellite models.

Architecture:
    IBTrACS track features  --> TrackEncoder
    ERA5 weather features   --> EnvironmentEncoder  --> MultimodalFusion --> TemporalModel --> TrackPredictionHead (lat, lon)
    INSAT-3D satellite scan --> SatelliteEncoder                                          --> IntensityPredictionHead (wind)

NOTE: This module provides the modular architecture scaffolding for future multimodal training.
No satellite dataset or trained weights are bundled in this phase.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
import torch
import torch.nn as nn

from ml.models.encoders.track_encoder import TrackEncoder
from ml.models.encoders.environment_encoder import EnvironmentEncoder
from ml.models.encoders.satellite_encoder import SatelliteEncoder
from ml.models.fusion.multimodal_fusion import MultimodalFusion
from ml.models.temporal.temporal_model import TemporalModelBase, TemporalModelPlaceholder
from ml.models.heads.track_head import TrackPredictionHead
from ml.models.heads.intensity_head import IntensityPredictionHead


class CycloneMultimodalModel(nn.Module):
    """Modular multimodal neural network for tropical cyclone track and intensity forecasting.

    Parameters
    ----------
    track_input_dim : int
        Number of numerical track features (e.g., lat, lon, wind, pressure). Default 4.
    env_input_dim : int
        Number of gridded ERA5 atmospheric/oceanic features. Default 6.
    sat_in_channels : int
        Number of spectral channels in INSAT-3D image patches. Default 4.
    track_embed_dim : int
        Track embedding dimension. Default 64.
    env_embed_dim : int
        Environment embedding dimension. Default 64.
    sat_embed_dim : int
        Satellite CNN embedding dimension. Default 128.
    fused_dim : int
        Shared fused representation dimension. Default 128.
    temporal_dim : int
        Temporal sequence state dimension. Default 128.
    num_forecast_steps : int
        Number of forward lead steps to predict (e.g. 3 for +24h, +48h, +72h). Default 3.
    temporal_model : Optional[TemporalModelBase]
        Pluggable temporal backbone. Defaults to TemporalModelPlaceholder.
    """

    def __init__(
        self,
        track_input_dim: int = 4,
        env_input_dim: int = 6,
        sat_in_channels: int = 4,
        track_embed_dim: int = 64,
        env_embed_dim: int = 64,
        sat_embed_dim: int = 128,
        fused_dim: int = 128,
        temporal_dim: int = 128,
        num_forecast_steps: int = 3,
        temporal_model: Optional[TemporalModelBase] = None,
        dropout: float = 0.1,
    ) -> None:
        super().__init__()

        # 1. Modality Encoders
        self.track_encoder = TrackEncoder(
            input_dim=track_input_dim,
            embed_dim=track_embed_dim,
            dropout=dropout,
        )
        self.environment_encoder = EnvironmentEncoder(
            input_dim=env_input_dim,
            embed_dim=env_embed_dim,
            dropout=dropout,
        )
        self.satellite_encoder = SatelliteEncoder(
            in_channels=sat_in_channels,
            embed_dim=sat_embed_dim,
            dropout=dropout,
        )

        # 2. Multimodal Fusion Layer
        self.fusion = MultimodalFusion(
            track_dim=track_embed_dim,
            env_dim=env_embed_dim,
            sat_dim=sat_embed_dim,
            fused_dim=fused_dim,
            dropout=dropout,
        )

        # 3. Temporal Model (Pluggable backbone)
        if temporal_model is not None:
            self.temporal_model = temporal_model
        else:
            self.temporal_model = TemporalModelPlaceholder(
                fused_dim=fused_dim,
                temporal_dim=temporal_dim,
            )

        # 4. Multi-Task Forecast Heads
        self.track_head = TrackPredictionHead(
            input_dim=temporal_dim,
            num_forecast_steps=num_forecast_steps,
            coords_per_step=2,
        )
        self.intensity_head = IntensityPredictionHead(
            input_dim=temporal_dim,
            num_forecast_steps=num_forecast_steps,
        )

    def forward(
        self,
        track_x: torch.Tensor,
        env_x: torch.Tensor,
        sat_x: torch.Tensor,
    ) -> Dict[str, torch.Tensor]:
        """Execute multimodal forward pass.

        Parameters
        ----------
        track_x : torch.Tensor
            Track features of shape ``(batch, seq_len, track_input_dim)`` or
            ``(batch, track_input_dim)``.
        env_x : torch.Tensor
            Environmental features of shape ``(batch, seq_len, env_input_dim)`` or
            ``(batch, env_input_dim)``.
        sat_x : torch.Tensor
            Satellite images of shape ``(batch, seq_len, C, H, W)`` or
            ``(batch, C, H, W)``.

        Returns
        -------
        dict with keys:
            - ``"track"``: Future trajectory coordinates ``(batch, num_forecast_steps, 2)``
            - ``"intensity"``: Future wind speeds ``(batch, num_forecast_steps, 1)``
        """
        # Step 1: Feature encoding per modality
        track_emb = self.track_encoder(track_x)
        env_emb = self.environment_encoder(env_x)
        sat_emb = self.satellite_encoder(sat_x)

        # Step 2: Cross-modal fusion
        fused = self.fusion(track_emb, env_emb, sat_emb)

        # Step 3: Temporal sequence aggregation
        temporal_state = self.temporal_model(fused)

        # Step 4: Multi-task forecast heads
        pred_track = self.track_head(temporal_state)
        pred_intensity = self.intensity_head(temporal_state)

        return {
            "track": pred_track,
            "intensity": pred_intensity,
        }
