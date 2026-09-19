"""Multimodal feature fusion module integrating track, weather, and satellite embeddings."""

from __future__ import annotations

import torch
import torch.nn as nn


class MultimodalFusion(nn.Module):
    """Fuses track, environmental, and satellite representations into a unified vector.

    Concatenates individual modality embeddings along the feature dimension and
    projects them into a shared latent space via a linear projection layer followed
    by normalization, non-linearity, and dropout.

    Parameters
    ----------
    track_dim : int
        Dimensionality of the track embedding (from TrackEncoder).
    env_dim : int
        Dimensionality of the environment embedding (from EnvironmentEncoder).
    sat_dim : int
        Dimensionality of the satellite embedding (from SatelliteEncoder).
    fused_dim : int
        Target output dimensionality of the fused multimodal representation. Default is 128.
    dropout : float
        Dropout probability. Default is 0.1.
    """

    def __init__(
        self,
        track_dim: int = 64,
        env_dim: int = 64,
        sat_dim: int = 128,
        fused_dim: int = 128,
        dropout: float = 0.1,
    ) -> None:
        super().__init__()
        self.track_dim = track_dim
        self.env_dim = env_dim
        self.sat_dim = sat_dim
        self.fused_dim = fused_dim

        total_input_dim = track_dim + env_dim + sat_dim

        self.projection = nn.Sequential(
            nn.Linear(total_input_dim, fused_dim),
            nn.LayerNorm(fused_dim),
            nn.ReLU(),
            nn.Dropout(dropout) if dropout > 0 else nn.Identity(),
        )

    def forward(
        self,
        track_emb: torch.Tensor,
        env_emb: torch.Tensor,
        sat_emb: torch.Tensor,
    ) -> torch.Tensor:
        """Fuse representations from all three modalities.

        Parameters
        ----------
        track_emb : torch.Tensor
            Track embedding of shape ``(batch, track_dim)`` or
            ``(batch, seq_len, track_dim)``.
        env_emb : torch.Tensor
            Environment embedding of shape ``(batch, env_dim)`` or
            ``(batch, seq_len, env_dim)``.
        sat_emb : torch.Tensor
            Satellite embedding of shape ``(batch, sat_dim)`` or
            ``(batch, seq_len, sat_dim)``.

        Returns
        -------
        torch.Tensor
            Unified multimodal representation of shape ``(batch, fused_dim)`` or
            ``(batch, seq_len, fused_dim)``.
        """
        # Concatenate along the final feature dimension
        concatenated = torch.cat([track_emb, env_emb, sat_emb], dim=-1)
        return self.projection(concatenated)
