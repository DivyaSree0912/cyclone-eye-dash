#!/usr/bin/env python3
"""Evaluate a saved baseline cyclone model checkpoint on real evaluation data.

Usage:
    python scripts/evaluate_baseline.py --checkpoint checkpoints/baseline/best.pt --data data/raw/ibtracs/amphan.csv
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
import torch

# Ensure project root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from ml.data.datasets import build_dataloaders
from ml.evaluation.metrics import evaluate_model, format_metrics_report
from ml.models.baseline_ffn import BaselineFFN


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate Baseline Cyclone Model Checkpoint")
    parser.add_argument("--checkpoint", type=str, default="checkpoints/baseline/best.pt", help="Path to checkpoint .pt file")
    parser.add_argument("--data", type=str, default="data/raw/ibtracs/amphan.csv", help="Path to evaluation cyclone track CSV")
    args = parser.parse_args()

    ckpt_path = Path(args.checkpoint)
    data_path = Path(args.data)

    if not ckpt_path.exists():
        print(f"STATUS: Model checkpoint not found at '{ckpt_path}'.")
        print("Evaluation cannot proceed without a trained model checkpoint.")
        sys.exit(1)

    if not data_path.exists():
        print(f"STATUS: Evaluation dataset not found at '{data_path}'.")
        print("Evaluation cannot proceed without real test data.")
        sys.exit(1)

    # 1. Load checkpoint
    checkpoint = torch.load(ckpt_path, map_location="cpu")
    norm_stats = checkpoint.get("norm_stats")
    cfg = checkpoint.get("config", {})

    model = BaselineFFN(input_dim=2, hidden_dims=[16, 8], output_dim=1)
    if "model_state_dict" in checkpoint:
        model.load_state_dict(checkpoint["model_state_dict"])
    else:
        model.load_state_dict(checkpoint)
    model.eval()

    # 2. Build test loader using saved split settings
    data_cfg = cfg.get("data", {})
    _, _, test_loader, _, split_info = build_dataloaders(
        csv_path=data_path,
        batch_size=4,
        train_ratio=data_cfg.get("train_ratio", 0.70),
        val_ratio=data_cfg.get("val_ratio", 0.15),
        test_ratio=data_cfg.get("test_ratio", 0.15),
        split_strategy=data_cfg.get("split_strategy", "contiguous_temporal"),
        normalize=True,
    )

    # 3. Evaluate
    metrics, _, _ = evaluate_model(
        model=model,
        loader=test_loader,
        norm_stats=norm_stats,
        target_unit="knots",
    )

    print("════════════════════════════════════════════════════════════")
    print("           BASELINE MODEL EVALUATION REPORT                 ")
    print("════════════════════════════════════════════════════════════")
    print(f"  Checkpoint Path : {ckpt_path}")
    print(f"  Model Type      : {checkpoint.get('model_type', 'baseline_ffn')}")
    print(f"  Architecture    : Linear(2,16) -> ReLU -> Linear(16,8) -> ReLU -> Linear(8,1)")
    print(f"  Split Strategy  : {split_info.get('split_strategy')}")
    print(f"  Train Samples   : {split_info.get('train_samples')}")
    print(f"  Val Samples     : {split_info.get('val_samples')}")
    print(f"  Test Samples    : {split_info.get('test_samples')}")
    print("────────────────────────────────────────────────────────────")
    print(format_metrics_report(metrics, split_name="Test Set"))
    print("════════════════════════════════════════════════════════════")


if __name__ == "__main__":
    main()
