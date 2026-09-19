"""Track prediction head forecasting future cyclone latitude and longitude coordinates."""

from __future__ import annotations

import torch
import torch.nn as nn


class TrackPredictionHead(nn.Module):
    """Predicts future latitude and longitude coordinate trajectory.

    Parameters
    ----------
    input_dim : int
        Dimension of incoming temporal / fused representation.
    num_forecast_steps : int
        Number of forward lead time steps to forecast (e.g. 3 steps for +24h, +48h, +72h).
    coords_per_step : int
        Coordinates to predict per step (default 2: latitude and longitude).
    hidden_dim : int
        Intermediate hidden layer dimension. Default is 64.
    """

    def __init__(
        self,
        input_dim: int = 128,
        num_forecast_steps: int = 3,
        coords_per_step: int = 2,
        hidden_dim: int = 64,
    ) -> None:
        super().__init__()
        self.input_dim = input_dim
        self.num_forecast_steps = num_forecast_steps
        self.coords_per_step = coords_per_step
        total_outputs = num_forecast_steps * coords_per_step

        self.head = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, total_outputs),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forecast trajectory coordinates.

        Parameters
        ----------
        x : torch.Tensor
            Temporal feature state of shape ``(batch, input_dim)``.

        Returns
        -------
        torch.Tensor
            Predicted coordinates of shape ``(batch, num_forecast_steps, coords_per_step)``.
        """
        out = self.head(x)
        return out.view(-1, self.num_forecast_steps, self.coords_per_step)
