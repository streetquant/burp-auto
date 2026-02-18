import asyncio
from pathlib import Path
from typing import Any, Dict, List, Tuple
import json
import pytest

from abbh.analyzers.hypothesis_refinement import HypothesisRefinement
from abbh.core.intelligence.vulnerability_inference import VulnerabilityHypothesisGenerator


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


@pytest.mark.asyncio
async def test_hypothesis_refinement_recommends_tools(monkeypatch, tmp_path):
    out_dir = tmp_path / "output"
    cfg: Dict[str, Any] = {"output": {"directory": str(out_dir)}}

    # Seed an inference finding with initial hyps
    findings_path = out_dir / "findings.jsonl"
    _write_jsonl(findings_path, [
        {
            "type": "finding",
            "category": "analysis.vulnerability_inference",
            "title": "Inference: hypotheses and plan",
            "details": {
                "hypotheses": [
                    {"vector": "injection.sql", "rationale": "many params", "confidence": 0.3},
                    {"vector": "client.xss", "rationale": "weak headers", "confidence": 0.4},
                ],
                "plan": ["sqli", "xss"],
            },
            "severity": "info",
            "confidence": 50,
        }
    ])

    # Write anomalies that shouldn't matter because we mock the loop
    anomalies_path = out_dir / "anomalies.jsonl"
    _write_jsonl(anomalies_path, [
        {"type": "anomaly", "category": "anomaly.temporal.duplicate_page", "details": {"hash": "abc"}},
    ])

    async def fake_feedback(self, old_hypotheses: List[Dict[str, Any]] | None, anomalies: List[Dict[str, Any]] | None, new_text: str | None = None):
        refined = [
            {"vector": "injection.sql", "rationale": "signals", "confidence": 0.7},
            {"vector": "client.xss", "rationale": "headers", "confidence": 0.8},
        ]
        changes = [
            {"vector": "injection.sql", "delta": 0.4},
            {"vector": "client.xss", "delta": 0.4},
        ]
        return refined, changes

    monkeypatch.setattr(VulnerabilityHypothesisGenerator, "feedback_loop", fake_feedback, raising=True)

    hr = HypothesisRefinement(cfg)
    res = await hr.run()
    assert isinstance(res, dict)
    rec = res.get("recommend") or []
    assert "sqli" in rec and "xss" in rec
