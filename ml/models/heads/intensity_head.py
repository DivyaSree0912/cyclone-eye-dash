"""Intensity prediction head forecasting future maximum sustained wind speeds."""

from __future__ import annotations

import torch
import torch.nn as nn


class IntensityPredictionHead(nn.Module):
    """Predicts future cyclone intensity (maximum sustained wind speed in knots).

    Parameters
    ----------
    input_dim : int
        Dimension of incoming temporal / fused representation.
    num_forecast_steps : int
        Number of forward lead time steps to forecast (e.g. 3 steps for +24h, +48h, +72h).
    hidden_dim : int
        Intermediate hidden layer dimension. Default is 64.
    """

    def __init__(
        self,
        input_dim: int = 128,
        num_forecast_steps: int = 3,
        hidden_dim: int = 64,
    ) -> None:
        super().__init__()
        self.input_dim = input_dim
        self.num_forecast_steps = num_forecast_steps

        self.head = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, num_forecast_steps),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forecast wind intensity.

        Parameters
        ----------
        x : torch.Tensor
            Temporal feature state of shape ``(batch, input_dim)``.

        Returns
        -------
        torch.Tensor
            Predicted wind speeds of shape ``(batch, num_forecast_steps, 1)``.
        """
        out = self.head(x)
        return out.unsqueeze(-1)
