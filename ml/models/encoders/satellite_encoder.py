"""CNN-based image encoder interface for multi-spectral satellite imagery (INSAT-3D).

Note: This encoder is a structural scaffold for future INSAT-3D integration.
It contains no pretrained weights and has not been trained on any satellite dataset.
"""

from __future__ import annotations

import torch
import torch.nn as nn


class SatelliteEncoder(nn.Module):
    """Configurable 2D CNN encoder for multi-spectral satellite imagery patches.

    Extracts spatial meteorological features from multi-channel satellite scans
    (e.g., Thermal IR1, Thermal IR2, Water Vapor, Visible).

    Parameters
    ----------
    in_channels : int
        Number of spectral channels. Default is 4 (e.g. VIS, TIR1, TIR2, WV).
    embed_dim : int
        Output embedding dimension. Default is 128.
    base_channels : int
        Number of filters in the initial convolution layer. Default is 32.
    dropout : float
        Dropout rate before the final projection. Default is 0.1.
    """

    def __init__(
        self,
        in_channels: int = 4,
        embed_dim: int = 128,
        base_channels: int = 32,
        dropout: float = 0.1,
    ) -> None:
        super().__init__()
        self.in_channels = in_channels
        self.embed_dim = embed_dim

        # Feature extraction backbone (3 convolutional blocks)
        self.features = nn.Sequential(
            # Block 1
            nn.Conv2d(in_channels, base_channels, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(base_channels),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),
            # Block 2
            nn.Conv2d(base_channels, base_channels * 2, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(base_channels * 2),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),
            # Block 3
            nn.Conv2d(base_channels * 2, base_channels * 4, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(base_channels * 4),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),
        )

        self.global_pool = nn.AdaptiveAvgPool2d((1, 1))
        self.projection = nn.Sequential(
            nn.Flatten(),
            nn.Dropout(dropout) if dropout > 0 else nn.Identity(),
            nn.Linear(base_channels * 4, embed_dim),
            nn.LayerNorm(embed_dim),
        )

    def forward_single_frame(self, x: torch.Tensor) -> torch.Tensor:
        """Encode a 4D batch of single-frame images: (B, C, H, W) -> (B, embed_dim)."""
        feat_map = self.features(x)
        pooled = self.global_pool(feat_map)
        return self.projection(pooled)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Encode satellite imagery input.

        Parameters
        ----------
        x : torch.Tensor
            Single frame batch of shape ``(batch, in_channels, H, W)`` or
            temporal sequence batch of shape ``(batch, seq_len, in_channels, H, W)``.

        Returns
        -------
        torch.Tensor
            Image embeddings of shape ``(batch, embed_dim)`` or
            ``(batch, seq_len, embed_dim)``.
        """
        if x.dim() == 4:
            # Shape: (batch, in_channels, H, W)
            return self.forward_single_frame(x)
        elif x.dim() == 5:
            # Shape: (batch, seq_len, in_channels, H, W)
            b, s, c, h, w = x.shape
            x_reshaped = x.view(b * s, c, h, w)
            emb = self.forward_single_frame(x_reshaped)
            return emb.view(b, s, self.embed_dim)
        else:
            raise ValueError(f"Expected 4D or 5D tensor for satellite input, got shape: {x.shape}")
