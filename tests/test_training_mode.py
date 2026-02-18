from __future__ import annotations
import json
from pathlib import Path
from typing import Any, Dict

from abbh.learning.train_runner import run_training


def _fake_executor(cfg: Dict[str, Any], sample: Dict[str, Any]) -> None:
    out_dir = (cfg.get("output", {}) or {}).get("directory", "./output")
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    findings_file = out_path / "findings.jsonl"
    # Simulate a single finding that matches the ground truth category
    cats = list(sample.get("ground_truth", []) or [])
    cat = cats[0] if cats else "info.test"
    entry = {
        "type": "finding",
        "url": sample.get("url", ""),
        "category": cat,
        "title": f"Synthetic finding {cat}",
        "details": {"validation": {"confidence": 0.8}},
        "severity": "medium",
        "confidence": 80,
    }
    with findings_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def test_run_training_offline(tmp_path: Path) -> None:
    config = {
        "output": {"directory": str(tmp_path / "output")},
        "learning": {
            "enabled": True,
            "alpha": 0.4,
            "epsilon": 0.15,
            "epsilon_min": 0.05,
            "epsilon_decay": 0.997,
            "weight_decay": 0.995,
            "reward_clip": [-0.2, 4.0],
            "reward_weights": {
                "severity": {"critical": 5.0, "high": 3.0, "medium": 2.0, "low": 1.0, "info": 0.5},
                "confidence_min": 0.25,
                "param_bonus": 0.05,
                "zero_penalty": -0.02,
                "zero_day_bonus": 2.0,
                "zero_day_threshold": 0.3,
            },
        },
    }
    # Prepare small dataset in temp dir
    ds_path = tmp_path / "vulns.jsonl"
    ds_path.write_text('{"url": "http://testphp.vulnweb.com/", "ground_truth": ["injection.sql"]}\n', encoding="utf-8")
    summary = run_training(config, ds_path, epochs=1, max_steps=1, executor=_fake_executor)
    assert summary["samples"] == 1
    assert 0.0 <= summary["accuracy"] <= 1.0
