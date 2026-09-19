"""Temporal sequence modeling interface and placeholder for cyclone prediction.

NOTE ON TEMPORAL ARCHITECTURE SELECTION:
The final decision between ConvLSTM, standard recurrent networks (LSTM/GRU),
and Spatio-Temporal Transformers is intentionally TBD pending formal acquisition
and empirical inspection of the INSAT-3D multi-temporal satellite dataset.

This module provides the abstract base class `TemporalModelBase` and a minimal
testing placeholder `TemporalModelPlaceholder` to enable architectural verification
without pre-empting the empirical modeling decision.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
import torch
import torch.nn as nn


class TemporalModelBase(nn.Module, ABC):
    """Abstract base class defining the contract for temporal sequence modeling.

    Any future temporal backbone (e.g. GRU, LSTM, ConvLSTM, or Transformer)
    must implement this interface.

    Parameters
    ----------
    fused_dim : int
        Feature dimensionality of the input fused embedding at each time step.
    temporal_dim : int
        Dimensionality of the output temporal state vector.
    """

    def __init__(self, fused_dim: int, temporal_dim: int) -> None:
        super().__init__()
        self.fused_dim = fused_dim
        self.temporal_dim = temporal_dim

    @abstractmethod
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Process sequence of fused multimodal features across time steps.

        Parameters
        ----------
        x : torch.Tensor
            Temporal sequence of shape ``(batch, seq_len, fused_dim)`` or
            single observation vector of shape ``(batch, fused_dim)``.

        Returns
        -------
        torch.Tensor
            Summarized temporal state vector of shape ``(batch, temporal_dim)``.
        """
        pass


class TemporalModelPlaceholder(TemporalModelBase):
    """Minimal placeholder implementation of `TemporalModelBase`.

    STATUS: PLACEHOLDER ONLY.
    Not the final operational temporal model. Used solely to verify modularity,
    data flow, and tensor shapes in architecture tests.

    Applies a lightweight gated recurrent projection across the sequence dimension
    and returns the final hidden state.
    """

    def __init__(self, fused_dim: int = 128, temporal_dim: int = 128) -> None:
        super().__init__(fused_dim=fused_dim, temporal_dim=temporal_dim)
        # 1-layer lightweight GRU strictly as a structural placeholder
        self.rnn = nn.GRU(
            input_size=fused_dim,
            hidden_size=temporal_dim,
            num_layers=1,
            batch_first=True,
        )
        self.norm = nn.LayerNorm(temporal_dim)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Process sequence and return the latest hidden state representation."""
        if x.dim() == 2:
            # Expand static observation (B, D) -> (B, 1, D) for sequence processing
            x = x.unsqueeze(1)

        # Forward pass through placeholder RNN
        out, h_n = self.rnn(x)  # out: (B, seq_len, temporal_dim), h_n: (1, B, temporal_dim)
        # Take the final time-step representation
        last_step = out[:, -1, :]
        return self.norm(last_step)
