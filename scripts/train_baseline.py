#!/usr/bin/env python3
"""Train the baseline feed-forward cyclone wind predictor.

Usage:
    python scripts/train_baseline.py --data data/raw/ibtracs/amphan.csv
    python scripts/train_baseline.py --data data/raw/ibtracs/amphan.csv --epochs 200 --lr 0.0005
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Ensure project root is on sys.path so ml/ is importable.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from ml.data.datasets import build_dataloaders
from ml.evaluation.metrics import evaluate, print_metrics
from ml.models.baseline_ffn import BaselineFFN
from ml.training.trainer import train


def main() -> None:
    parser = argparse.ArgumentParser(description="Train baseline cyclone wind predictor: (lat, lon) → wind")
    parser.add_argument("--data", type=str, required=True, help="Path to cyclone track CSV (lat, lon, wind)")
    parser.add_argument("--hidden", type=int, nargs="+", default=[16, 8], help="Hidden layer sizes (default: 16 8)")
    parser.add_argument("--epochs", type=int, default=100, help="Training epochs (default: 100)")
    parser.add_argument("--lr", type=float, default=1e-3, help="Learning rate (default: 0.001)")
    parser.add_argument("--batch-size", type=int, default=4, help="Batch size (default: 4)")
    parser.add_argument("--checkpoint-dir", type=str, default="checkpoints/baseline", help="Checkpoint directory")
    parser.add_argument("--no-normalize", action="store_true", help="Disable z-score normalization")
    args = parser.parse_args()

    data_path = Path(args.data)
    if not data_path.exists():
        print(f"ERROR: Data file not found: {data_path}")
        print("Please provide a CSV with columns: lat, lon, wind")
        print("See data/README.md for instructions on obtaining IBTrACS data.")
        sys.exit(1)

    print(f"Loading data from {data_path}")
    train_loader, val_loader, norm_stats = build_dataloaders(
        csv_path=data_path,
        batch_size=args.batch_size,
        normalize=not args.no_normalize,
    )
    print(f"  Train samples: {len(train_loader.dataset)}")
    print(f"  Val samples:   {len(val_loader.dataset)}")
    print(f"  Input shape:   (batch, 2)  — lat, lon")
    print(f"  Target shape:  (batch, 1)  — wind")

    model = BaselineFFN(input_dim=2, hidden_dims=args.hidden, output_dim=1)
    print(f"\nModel: {model}")
    print(f"Parameters: {sum(p.numel() for p in model.parameters()):,}")

    print(f"\nTraining for {args.epochs} epochs (lr={args.lr})...")
    history = train(
        model=model,
        train_loader=train_loader,
        val_loader=val_loader,
        epochs=args.epochs,
        lr=args.lr,
        checkpoint_dir=args.checkpoint_dir,
    )

    print(f"\nFinal train_loss={history['train_loss'][-1]:.6f}  val_loss={history['val_loss'][-1]:.6f}")

    print("\n── Validation Set ──")
    metrics = evaluate(model, val_loader)
    print_metrics(metrics)

    print(f"\nBest checkpoint saved to: {args.checkpoint_dir}/best.pt")


if __name__ == "__main__":
    main()
