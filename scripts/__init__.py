# Scripts
#
# CLI entry points for data download, preprocessing, training, and evaluation.
# These scripts import from the `ml` package — they are thin wrappers, not
# standalone programs.
#
# Usage examples:
#   python scripts/download_ibtracs.py
#   python scripts/train.py --config configs/baseline.yaml
#   python scripts/evaluate.py --checkpoint checkpoints/baseline/best.pt
