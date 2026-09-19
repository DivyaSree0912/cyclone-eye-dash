"""Track feature encoder for numerical cyclone trajectory data."""

from __future__ import annotations

from typing import List, Optional
import torch
import torch.nn as nn


class TrackEncoder(nn.Module):
    """Configurable MLP encoder for numerical cyclone track observations (IBTrACS).

    Parameters
    ----------
    input_dim : int
        Number of input features per time step (e.g., latitude, longitude,
        current wind speed, central pressure, translational velocity).
    embed_dim : int
        Output embedding dimension.
    hidden_dims : list[int], optional
        Hidden layer dimensions. Default is [32, 64].
    dropout : float
        Dropout probability. Default is 0.1.
    """

    def __init__(
        self,
        input_dim: int = 4,
        embed_dim: int = 64,
        hidden_dims: Optional[List[int]] = None,
        dropout: float = 0.1,
    ) -> None:
        super().__init__()
        self.input_dim = input_dim
        self.embed_dim = embed_dim

        if hidden_dims is None:
            hidden_dims = [32, 64]

        layers: List[nn.Module] = []
        prev_dim = input_dim
        for h_dim in hidden_dims:
            layers.append(nn.Linear(prev_dim, h_dim))
            layers.append(nn.ReLU())
            if dropout > 0:
                layers.append(nn.Dropout(dropout))
            prev_dim = h_dim

        layers.append(nn.Linear(prev_dim, embed_dim))
        layers.append(nn.LayerNorm(embed_dim))
        self.encoder = nn.Sequential(*layers)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Encode track features.

        Parameters
        ----------
        x : torch.Tensor
            Input tensor of shape ``(batch, input_dim)`` or
            ``(batch, seq_len, input_dim)``.

        Returns
        -------
        torch.Tensor
            Encoded embeddings of shape ``(batch, embed_dim)`` or
            ``(batch, seq_len, embed_dim)``.
        """
        return self.encoder(x)
