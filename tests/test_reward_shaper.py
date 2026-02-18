import asyncio
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Dict
import sys
import types

import pytest

from abbh.learning.reward import RewardShaper


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(__import__("json").dumps(r, ensure_ascii=False) + "\n")


def _since(minutes_ago: int = 10) -> str:
    return (datetime.now(timezone.utc) - timedelta(minutes=minutes_ago)).isoformat()


def test_reward_shaper_zero_day_bonus_with_rag_monkeypatch(tmp_path, monkeypatch):
    out_dir = tmp_path / "output"
    cfg: Dict[str, Any] = {
        "output": {"directory": str(out_dir)},
        "learning": {
            "reward_weights": {
                "zero_day_bonus": 3.5,
                "zero_day_threshold": 0.4,
                "confidence_min": 0.2,
            }
        },
    }
    findings_path = out_dir / "findings.jsonl"
    # Create two findings after since_ts: one without CVE (eligible), one with CVE (not eligible)
    rows = [
        {
            "ts": (datetime.now(timezone.utc)).isoformat(),
            "category": "injection.sql",
            "title": "Possible SQLi",
            "details": {"validation": {"confidence": 0.9}},
            "severity": "high",
            "confidence": 80,
        },
        {
            "ts": (datetime.now(timezone.utc)).isoformat(),
            "category": "client.xss",
            "title": "Reflected XSS",
            "details": {"cve": "CVE-2021-0001", "validation": {"confidence": 0.8}},
            "severity": "medium",
            "confidence": 70,
        },
    ]
    _write_jsonl(findings_path, rows)

    # Monkeypatch rag_system to avoid heavy deps and control similarity
    fake_mod = types.ModuleType("abbh.learning.rag_system")

    class _FakeRAG:
        def __init__(self, config: Dict[str, Any]) -> None:
            pass
        def retrieve_relevant_docs(self, text: str, top_k: int = 1):
            # Return a low score to trigger zero-day bonus for first finding
            return [{"score": 0.2}]

    setattr(fake_mod, "RAGSystem", _FakeRAG)
    sys.modules["abbh.learning.rag_system"] = fake_mod

    reward, params_total = RewardShaper.shape(cfg, since_ts=_since(20), state={"discovered_params": {}})
    # Should include base sev reward plus zero_day_bonus 3.5 for one finding
    assert reward >= 3.5, f"expected zero-day bonus included, got {reward}"


def test_reward_shaper_no_zero_day_when_similarity_high(tmp_path, monkeypatch):
    out_dir = tmp_path / "output"
    cfg: Dict[str, Any] = {
        "output": {"directory": str(out_dir)},
        "learning": {
            "reward_weights": {
                "zero_day_bonus": 5.0,
                "zero_day_threshold": 0.3,
            }
        },
    }
    findings_path = out_dir / "findings.jsonl"
    rows = [
        {
            "ts": (datetime.now(timezone.utc)).isoformat(),
            "category": "injection.sql",
            "title": "SQLi",
            "details": {},  # no CVE field, but similarity will be high
            "severity": "low",
            "confidence": 60,
        }
    ]
    _write_jsonl(findings_path, rows)

    # Monkeypatch rag_system to simulate HIGH similarity
    fake_mod = types.ModuleType("abbh.learning.rag_system")

    class _FakeRAG2:
        def __init__(self, config: Dict[str, Any]) -> None:
            pass
        def retrieve_relevant_docs(self, text: str, top_k: int = 1):
            return [{"score": 0.95}]

    setattr(fake_mod, "RAGSystem", _FakeRAG2)
    sys.modules["abbh.learning.rag_system"] = fake_mod

    reward, _ = RewardShaper.shape(cfg, since_ts=_since(20), state={"discovered_params": {}})
    # No zero-day bonus (only sev reward ~ 0.5*min(1.0, conf) baseline)
    assert reward < 5.0, f"unexpected zero-day bonus applied: reward={reward}"
