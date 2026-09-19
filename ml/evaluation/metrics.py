"""Evaluation metrics for cyclone wind intensity prediction.

Calculates:
- MAE (Mean Absolute Error, knots)
- RMSE (Root Mean Squared Error, knots)
- MSE (Mean Squared Error, knots^2)
- R² (Coefficient of Determination)
"""

from __future__ import annotations

import math
from typing import Any, Dict, Optional, Tuple, Union

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader


def calculate_regression_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    target_unit: str = "knots",
) -> Dict[str, Any]:
    """Compute standard regression metrics given ground truth and prediction arrays.

    Parameters
    ----------
    y_true : np.ndarray
        Ground truth values.
    y_pred : np.ndarray
        Model predicted values.
    target_unit : str
        Physical unit of target (default "knots").

    Returns
    -------
    dict containing mae, rmse, mse, r2, num_samples, and target_unit.
    """
    y_true = np.asarray(y_true, dtype=np.float64).flatten()
    y_pred = np.asarray(y_pred, dtype=np.float64).flatten()

    if len(y_true) == 0:
        raise ValueError("Cannot compute metrics on empty arrays.")

    errors = y_pred - y_true
    mse = float(np.mean(errors ** 2))
    mae = float(np.mean(np.abs(errors)))
    rmse = float(math.sqrt(mse))

    # Calculate R²
    ss_tot = float(np.sum((y_true - np.mean(y_true)) ** 2))
    ss_res = float(np.sum(errors ** 2))
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 1e-8 else 0.0

    return {
        f"mae_{target_unit}": round(mae, 4),
        f"rmse_{target_unit}": round(rmse, 4),
        f"mse_{target_unit}": round(mse, 4),
        "r2_score": round(r2, 4),
        "num_samples": int(len(y_true)),
        "target_unit": target_unit,
    }


@torch.no_grad()
def evaluate_model(
    model: nn.Module,
    loader: DataLoader,
    device: Optional[torch.device] = None,
    norm_stats: Optional[Dict[str, Any]] = None,
    target_unit: str = "knots",
) -> Tuple[Dict[str, Any], np.ndarray, np.ndarray]:
    """Evaluate PyTorch model on a DataLoader, optionally denormalizing to physical units.

    Returns
    -------
    metrics_dict, y_true_all, y_pred_all
    """
    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model = model.to(device)
    model.eval()

    all_preds: list[np.ndarray] = []
    all_trues: list[np.ndarray] = []

    for x, y in loader:
        x = x.to(device)
        pred = model(x).cpu().numpy()
        true = y.numpy()

        all_preds.append(pred)
        all_trues.append(true)

    y_pred = np.concatenate(all_preds, axis=0)
    y_true = np.concatenate(all_trues, axis=0)

    # Denormalize if normalization statistics are supplied
    if norm_stats is not None:
        t_mean = norm_stats.get("target_mean")
        t_std = norm_stats.get("target_std")
        if t_mean is not None and t_std is not None:
            t_m = np.asarray(t_mean, dtype=np.float64)
            t_s = np.asarray(t_std, dtype=np.float64)
            y_pred = y_pred * t_s + t_m
            y_true = y_true * t_s + t_m

    metrics = calculate_regression_metrics(y_true, y_pred, target_unit=target_unit)
    return metrics, y_true, y_pred


def format_metrics_report(metrics: Dict[str, Any], split_name: str = "Evaluation") -> str:
    """Format evaluation metrics as a clean, aligned summary string."""
    lines = [
        f"─── {split_name} Metrics Report ({metrics.get('num_samples', 0)} samples) ───",
        f"  MAE  : {metrics.get(f'mae_{metrics.get(\"target_unit\", \"knots\")}', 0.0):.4f} {metrics.get('target_unit', 'knots')}",
        f"  RMSE : {metrics.get(f'rmse_{metrics.get(\"target_unit\", \"knots\")}', 0.0):.4f} {metrics.get('target_unit', 'knots')}",
        f"  MSE  : {metrics.get(f'mse_{metrics.get(\"target_unit\", \"knots\")}', 0.0):.4f} {metrics.get('target_unit', 'knots')}^2",
        f"  R²   : {metrics.get('r2_score', 0.0):.4f}",
    ]
    return "\n".join(lines)
