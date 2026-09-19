#!/usr/bin/env python3
"""Train the Phase 3 / Phase 7 baseline cyclone wind predictor.

Usage:
    python scripts/train_baseline.py --config configs/baseline.yaml --data data/raw/ibtracs/amphan.csv
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
import yaml

# Ensure project root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from ml.data.datasets import build_dataloaders
from ml.evaluation.metrics import evaluate_model, format_metrics_report
from ml.models.baseline_ffn import BaselineFFN
from ml.training.trainer import train, set_seed


def main() -> None:
    parser = argparse.ArgumentParser(description="Train Phase 3 / Phase 7 Baseline Cyclone Predictor")
    parser.add_argument("--config", type=str, default="configs/baseline.yaml", help="Path to YAML training configuration")
    parser.add_argument("--data", type=str, default="data/raw/ibtracs/amphan.csv", help="Path to cyclone track CSV")
    args = parser.parse_args()

    # 1. Load configuration
    config_path = Path(args.config)
    if not config_path.exists():
        print(f"ERROR: Configuration file not found: {config_path}")
        sys.exit(1)

    with open(config_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    data_path = Path(args.data)
    if not data_path.exists():
        print("────────────────────────────────────────────────────────────────────────")
        print(f"STATUS: Real cyclone dataset not found at '{data_path}'.")
        print("Training cannot be executed without approved source data.")
        print("To run training, place the cyclone CSV file at the expected path.")
        print("See data/README.md and data/DATA_PIPELINE.md for format details.")
        print("────────────────────────────────────────────────────────────────────────")
        sys.exit(1)

    # 2. Set deterministic seed
    seed = cfg.get("training", {}).get("seed", 42)
    set_seed(seed)

    # 3. Build DataLoaders
    data_cfg = cfg.get("data", {})
    train_loader, val_loader, test_loader, norm_stats, split_info = build_dataloaders(
        csv_path=data_path,
        batch_size=cfg.get("training", {}).get("batch_size", 4),
        train_ratio=data_cfg.get("train_ratio", 0.70),
        val_ratio=data_cfg.get("val_ratio", 0.15),
        test_ratio=data_cfg.get("test_ratio", 0.15),
        split_strategy=data_cfg.get("split_strategy", "contiguous_temporal"),
        normalize=data_cfg.get("normalize", True),
        seed=seed,
    )

    print("─── Dataset Splitting & Normalization Summary ───")
    print(f"  Total samples    : {split_info['total_samples']}")
    print(f"  Train samples    : {split_info['train_samples']}")
    print(f"  Val samples      : {split_info['val_samples']}")
    print(f"  Test samples     : {split_info['test_samples']}")
    print(f"  Split strategy   : {split_info['split_strategy']}")
    print(f"  Normalized (train): {split_info['normalized']}")

    # 4. Instantiate Model
    model_cfg = cfg.get("model", {})
    model = BaselineFFN(
        input_dim=model_cfg.get("input_dim", 2),
        hidden_dims=model_cfg.get("hidden_dims", [16, 8]),
        output_dim=model_cfg.get("output_dim", 1),
        dropout=model_cfg.get("dropout", 0.0),
    )
    print(f"\nModel: {model}")
    print(f"Parameters: {sum(p.numel() for p in model.parameters()):,}")

    # 5. Train Model
    train_cfg = cfg.get("training", {})
    checkpoint_dir = train_cfg.get("checkpoint_dir", "./checkpoints/baseline")
    epochs = train_cfg.get("epochs", 100)

    print(f"\nTraining for {epochs} epochs (seed={seed}, lr={train_cfg.get('learning_rate', 0.001)})...")
    history = train(
        model=model,
        train_loader=train_loader,
        val_loader=val_loader,
        epochs=epochs,
        lr=train_cfg.get("learning_rate", 0.001),
        weight_decay=train_cfg.get("weight_decay", 0.0001),
        checkpoint_dir=checkpoint_dir,
        norm_stats=norm_stats,
        config=cfg,
        seed=seed,
    )

    print(f"\nTraining Complete. Best epoch: {history['best_epoch']}, Best Val Loss: {history['best_val_loss']:.6f}")

    # 6. Evaluate on Test Set
    test_metrics, _, _ = evaluate_model(
        model=model,
        loader=test_loader,
        norm_stats=norm_stats,
        target_unit=cfg.get("evaluation", {}).get("target_unit", "knots"),
    )
    print("\n" + format_metrics_report(test_metrics, split_name="Test Set"))
    print(f"\nTrained checkpoint saved to: {checkpoint_dir}/best.pt")


if __name__ == "__main__":
    main()
