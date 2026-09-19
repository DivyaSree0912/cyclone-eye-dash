"""Baseline feed-forward neural network for cyclone wind prediction.

Architecture (default): 2 → 16 → 8 → 1
Activations: ReLU between hidden layers.

This is a development baseline only — not the final prediction model.
"""

from __future__ import annotations

from typing import List

import torch
import torch.nn as nn


class BaselineFFN(nn.Module):
    """Simple feed-forward network: (lat, lon) → wind.

    Parameters
    ----------
    input_dim : int
        Number of input features. Default ``2`` (lat, lon).
    hidden_dims : list[int]
        Sizes of hidden layers. Default ``[16, 8]``.
    output_dim : int
        Number of output values. Default ``1`` (wind speed).
    dropout : float
        Dropout probability between hidden layers. Default ``0.0``.
    """

    def __init__(
        self,
        input_dim: int = 2,
        hidden_dims: List[int] | None = None,
        output_dim: int = 1,
        dropout: float = 0.0,
    ) -> None:
        super().__init__()

        if hidden_dims is None:
            hidden_dims = [16, 8]

        layers: list[nn.Module] = []
        prev = input_dim
        for h in hidden_dims:
            layers.append(nn.Linear(prev, h))
            layers.append(nn.ReLU())
            if dropout > 0:
                layers.append(nn.Dropout(dropout))
            prev = h
        layers.append(nn.Linear(prev, output_dim))

        self.net = nn.Sequential(*layers)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)
