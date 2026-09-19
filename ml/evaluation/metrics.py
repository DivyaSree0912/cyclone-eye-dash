"""Evaluation metrics for cyclone track prediction."""

from __future__ import annotations

import math
from typing import Dict

import torch
import torch.nn as nn
from torch.utils.data import DataLoader


@torch.no_grad()
def evaluate(
    model: nn.Module,
    loader: DataLoader,
    device: torch.device | None = None,
) -> Dict[str, float]:
    """Evaluate model on a DataLoader.

    Returns
    -------
    dict with keys ``mse``, ``mae``, ``rmse``.
    """
    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model = model.to(device)
    model.eval()

    sum_se = 0.0
    sum_ae = 0.0
    n = 0

    for x, y in loader:
        x, y = x.to(device), y.to(device)
        pred = model(x)
        diff = pred - y
        sum_se += (diff ** 2).sum().item()
        sum_ae += diff.abs().sum().item()
        n += y.numel()

    mse = sum_se / max(n, 1)
    mae = sum_ae / max(n, 1)
    rmse = math.sqrt(mse)

    return {"mse": mse, "mae": mae, "rmse": rmse}


def print_metrics(metrics: Dict[str, float]) -> None:
    """Pretty-print evaluation metrics."""
    print("─── Evaluation Metrics ───")
    for k, v in metrics.items():
        print(f"  {k.upper():>6s}: {v:.6f}")
