from __future__ import annotations
import json
from pathlib import Path
from typing import Any, Dict

import pytest

from abbh.exploits.chain_planner import ChainPlanner
from abbh.core.storage.evidence_store import EvidenceStore


@pytest.mark.asyncio
async def test_chain_planner_normalizes_actions(tmp_path: Path):
    out_dir = tmp_path / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    findings_path = out_dir / "findings.jsonl"
    # Seed a proposed chain
    chain_proposed = {
        "type": "finding",
        "ts": "t",
        "url": "http://t/",
        "category": "chain.proposed",
        "title": "Proposed attack chain",
        "details": {
            "rationale": "Combine web and recon",
            "impact": "data exposure",
            "steps": [
                {"ref_category": "client.xss.reflected", "ref_title": "Reflected XSS", "action": "craft polyglot payload"},
                {"ref_category": "recon.fingerprint", "ref_title": "Tech stack", "action": "confirm versions"},
                {"ref_category": "injection.ssrf", "ref_title": "SSRF hint", "action": "map internal"},
            ],
        },
        "severity": "medium",
        "confidence": 55,
    }
    findings_path.write_text(json.dumps(chain_proposed) + "\n", encoding="utf-8")

    cfg: Dict[str, Any] = {"output": {"directory": str(out_dir)}, "target": {"primary_url": "http://t/"}}
    evidence = EvidenceStore(cfg, None)

    planner = ChainPlanner(cfg, evidence)

    actions = await planner.plan()

    # Expect 3 normalized actions with mapped tools
    assert isinstance(actions, list)
    tools = [a.get("tool") for a in actions]
    assert "xss" in tools
    assert "fingerprint" in tools
    assert "ssrf" in tools

    # Ensure a chain.plan finding was persisted
    text = findings_path.read_text(encoding="utf-8")
    assert "chain.plan" in text
