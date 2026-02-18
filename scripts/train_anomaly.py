#!/usr/bin/env python3
"""Train ML anomaly detection models on findings.jsonl data.

Usage:
    python scripts/train_anomaly.py --output-dir ./output --max-lines 1200

Requires: hmmlearn, scikit-learn (from requirements-optional.txt).
Saves: output/models/hmm.pkl (HMM + KMeans models).

Integrates with MLAnomalyAnalyzer; run post-scan to update models from new evidence.
"""
import argparse
import logging
import sys
from pathlib import Path

from abbh.core.config import load_config
from abbh.analyzers.anomaly.ml_anomaly import MLAnomalyAnalyzer

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Train ML anomaly models from output/findings.jsonl")
    parser.add_argument("--config", default="config/default.yaml", help="Config path")
    parser.add_argument("--output-dir", default="./output", help="Output directory with findings.jsonl")
    parser.add_argument("--max-lines", type=int, default=1200, help="Max lines from jsonl to use for training")
    parser.add_argument("--model-path", default="output/models/hmm.pkl", help="Path to save model pickle")
    args = parser.parse_args()

    config = load_config(args.config)
    out_dir = Path(args.output_dir)
    if not (out_dir / "findings.jsonl").exists():
        logger.error("findings.jsonl not found in %s; run a scan first.", out_dir)
        sys.exit(1)

    logger.info("Initializing MLAnomalyAnalyzer...")
    analyzer = MLAnomalyAnalyzer(
        config_path=args.config,
        model_path=args.model_path,
        random_state=42  # Fixed for reproducibility
    )

    if not analyzer.enabled:
        logger.error("ML deps missing (hmmlearn, scikit-learn); install from requirements-optional.txt")
        sys.exit(1)

    logger.info("Extracting features and fitting models...")
    success = analyzer.fit(str(out_dir), max_lines=args.max_lines)

    if success:
        logger.info("Training completed successfully. Model saved to %s", args.model_path)
        logger.info("Usage: Set analyzers.ml_anomaly.enabled: true in config to use in scans.")
    else:
        logger.error("Training failed; check logs for details (e.g., insufficient data).")
        sys.exit(1)


if __name__ == "__main__":
    main()