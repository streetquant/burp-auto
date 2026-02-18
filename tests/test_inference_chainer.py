from __future__ import annotations
import json
from pathlib import Path
from typing import Any, Dict

import pytest

from abbh.analyzers.vulnerability_inference import VulnerabilityInference
from abbh.exploits.exploit_chainer import ExploitChainer
from abbh.core.storage.evidence_store import EvidenceStore
from abbh.integrations.llm.gemini_client import GeminiClient


@pytest.mark.asyncio
async def test_inference_and_planning(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    out_dir = tmp_path / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    # Seed minimal evidence
    (out_dir / "interactions.jsonl").write_text("\n".join([
        json.dumps({"type": "interaction", "ts": "t", "request": {"url": "http://x/"}, "response": {"status": 200}}),
    ]) + "\n", encoding="utf-8")
    (out_dir / "findings.jsonl").write_text("\n".join([
        json.dumps({"type": "finding", "ts": "t", "url": "http://x/", "category": "client.dom_signals", "title": "DOM risky", "details": {}, "severity": "info", "confidence": 40}),
    ]) + "\n", encoding="utf-8")
    (out_dir / "signals.jsonl").write_text("\n".join([
        json.dumps({"type": "signals", "ts": "t", "url": "http://x/", "signals": {"missing_headers": ["X-Frame-Options"]}}),
    ]) + "\n", encoding="utf-8")

    cfg: Dict[str, Any] = {"output": {"directory": str(out_dir)}, "target": {"primary_url": "http://x/"}, "gemini": {"api_key": "dummy"}}

    async def fake_generate_json(self, prompt: str, system_instruction: str | None):  # type: ignore[override]
        # Return a small plan and hypotheses regardless of prompt
        return {
            "hypotheses": [
                {"vector": "injection.sql", "rationale": "many params", "confidence": 0.6},
                {"vector": "client.xss", "rationale": "weak headers", "confidence": 0.5},
            ],
            "plan": ["sqli", "xss"]
        }

    monkeypatch.setattr(GeminiClient, "generate_json", fake_generate_json, raising=True)

    inf = VulnerabilityInference(cfg)
    res = await inf.run()
    assert isinstance(res, dict)
    assert res.get("plan") == ["sqli", "xss"]
    assert isinstance(res.get("hypotheses"), list) and len(res["hypotheses"]) >= 1


@pytest.mark.asyncio
async def test_exploit_chainer_creates_finding(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    out_dir = tmp_path / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    # Seed findings for chaining
    fpath = out_dir / "findings.jsonl"
    items = [
        {"type": "finding", "ts": "t", "url": "http://x/1", "category": "injection.nosql", "title": "NoSQL blip", "details": {}, "severity": "low", "confidence": 45},
        {"type": "finding", "ts": "t", "url": "http://x/2", "category": "client.dom_signals", "title": "DOM risky", "details": {}, "severity": "info", "confidence": 40},
    ]
    fpath.write_text("\n".join([json.dumps(i) for i in items]) + "\n", encoding="utf-8")

    cfg: Dict[str, Any] = {"output": {"directory": str(out_dir)}, "target": {"primary_url": "http://x/"}, "gemini": {"api_key": "dummy"}}
    evidence = EvidenceStore(cfg, None)

    async def fake_generate_json(self, prompt: str, system_instruction: str | None):  # type: ignore[override]
        return {
            "title": "Chained path to PII",
            "rationale": "Combine NoSQL + DOM risk",
            "steps": [
                {"ref_category": "injection.nosql", "ref_title": "NoSQL blip", "action": "craft payload"},
                {"ref_category": "client.dom_signals", "ref_title": "DOM risky", "action": "escalate"},
            ],
            "impact": "PII leak",
        }

    monkeypatch.setattr(GeminiClient, "generate_json", fake_generate_json, raising=True)

    ch = ExploitChainer(cfg, evidence)
    n = await ch.run()
    assert n == 1
    # Verify chain finding is written
    text = (out_dir / "findings.jsonl").read_text(encoding="utf-8")
    assert "chain.proposed" in text
