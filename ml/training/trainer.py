"""Training loop and checkpointing infrastructure for cyclone prediction models."""

from __future__ import annotations

import random
from pathlib import Path
from typing import Any, Dict, Optional, Union

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader


def set_seed(seed: int = 42) -> None:
    """Set global random seeds for full experiment reproducibility."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def train_one_epoch(
    model: nn.Module,
    loader: DataLoader,
    optimizer: torch.optim.Optimizer,
    criterion: nn.Module,
    device: torch.device,
) -> float:
    """Train for one epoch. Returns average batch loss."""
    model.train()
    total_loss = 0.0
    n_batches = 0
    for x, y in loader:
        x, y = x.to(device), y.to(device)
        optimizer.zero_grad()
        pred = model(x)
        loss = criterion(pred, y)
        loss.backward()
        optimizer.step()
        total_loss += loss.item()
        n_batches += 1
    return total_loss / max(n_batches, 1)


@torch.no_grad()
def validate(
    model: nn.Module,
    loader: DataLoader,
    criterion: nn.Module,
    device: torch.device,
) -> float:
    """Validate model. Returns average validation loss."""
    model.eval()
    total_loss = 0.0
    n_batches = 0
    for x, y in loader:
        x, y = x.to(device), y.to(device)
        pred = model(x)
        loss = criterion(pred, y)
        total_loss += loss.item()
        n_batches += 1
    return total_loss / max(n_batches, 1)


def train(
    model: nn.Module,
    train_loader: DataLoader,
    val_loader: DataLoader,
    epochs: int = 100,
    lr: float = 1e-3,
    weight_decay: float = 1e-4,
    device: Optional[torch.device] = None,
    checkpoint_dir: Optional[Union[str, Path]] = None,
    norm_stats: Optional[Dict[str, Any]] = None,
    config: Optional[Dict[str, Any]] = None,
    seed: int = 42,
    verbose: bool = True,
) -> Dict[str, Any]:
    """Full training loop with deterministic seed and rich checkpoint packaging.

    Returns
    -------
    dict with keys ``train_loss``, ``val_loss``, ``best_val_loss``, ``best_epoch``.
    """
    set_seed(seed)

    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model = model.to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=weight_decay)
    criterion = nn.MSELoss()

    history: Dict[str, list] = {"train_loss": [], "val_loss": []}
    best_val = float("inf")
    best_epoch = 0

    for epoch in range(1, epochs + 1):
        t_loss = train_one_epoch(model, train_loader, optimizer, criterion, device)
        v_loss = validate(model, val_loader, criterion, device)

        history["train_loss"].append(t_loss)
        history["val_loss"].append(v_loss)

        if verbose and (epoch % 10 == 0 or epoch == 1 or epoch == epochs):
            print(f"Epoch {epoch:>4d}/{epochs}  train_loss={t_loss:.6f}  val_loss={v_loss:.6f}")

        if checkpoint_dir and v_loss < best_val:
            best_val = v_loss
            best_epoch = epoch
            ckpt_path = Path(checkpoint_dir)
            ckpt_path.mkdir(parents=True, exist_ok=True)
            torch.save(
                {
                    "epoch": epoch,
                    "model_state_dict": model.state_dict(),
                    "optimizer_state_dict": optimizer.state_dict(),
                    "train_loss": t_loss,
                    "val_loss": v_loss,
                    "norm_stats": norm_stats,
                    "config": config or {},
                    "model_type": "baseline_ffn",
                    "architecture": "Linear(2,16) -> ReLU -> Linear(16,8) -> ReLU -> Linear(8,1)",
                },
                ckpt_path / "best.pt",
            )

    return {
        "train_loss": history["train_loss"],
        "val_loss": history["val_loss"],
        "best_val_loss": best_val,
        "best_epoch": best_epoch,
    }
