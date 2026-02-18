from __future__ import annotations
import asyncio
import json
from pathlib import Path

import pytest

from abbh.exploits.chain_planner import ChainPlanner
from abbh.core.storage.evidence_store import EvidenceStore


@pytest.mark.asyncio
async def test_chain_planner_als_reorders_actions(tmp_path: Path):
    # Prepare temp output dir and config
    reports = tmp_path / "output"
    reports.mkdir(parents=True, exist_ok=True)
    cfg = {
        "output": {"directory": str(reports)},
        "target": {"primary_url": "http://t.local"},
        "learning": {"enabled": True},
    }

    # Write a chain.proposed finding with two steps (xss, sqli) in that order
    findings = reports / "findings.jsonl"
    chain_proposed = {
        "ts": "2025-01-01T00:00:00Z",
        "url": "http://t.local",
        "category": "chain.proposed",
        "title": "Proposed chain",
        "details": {
            "steps": [
                {"ref_category": "client.xss.reflected", "ref_title": "XSS check", "action": "test xss"},
                {"ref_category": "anomaly.server_error", "ref_title": "Sqli check", "action": "test sqli"},
            ],
            "impact": "low",
        },
        "severity": "info",
        "confidence": 50,
    }
    findings.write_text(json.dumps(chain_proposed) + "\n", encoding="utf-8")

    # Add a security_posture finding that increases missing headers -> favors XSS path
    sec_posture = {
        "ts": "2025-01-01T00:10:00Z",
        "url": "http://t.local",
        "category": "security_posture",
        "title": "Posture",
        "details": {"suspicions": ["missing security headers"]},
        "severity": "low",
        "confidence": 45,
    }
    with findings.open("a", encoding="utf-8") as f:
        f.write(json.dumps(sec_posture) + "\n")

    # Seed ALS state to favor XSS on feature key 'missing_headers'
    # File name derived from host: learning_state-<host>.json
    state_path = reports / "learning_state-t.local.json"
    state = {
        "version": 1,
        "arms": {
            "xss": {"weights": {"missing_headers": 2.0}, "count": 10},
            "sqli": {"weights": {"missing_headers": 0.0}, "count": 10},
        },
        "alpha": 0.4,
        "epsilon": 0.0,
        "epsilon_min": 0.0,
        "epsilon_decay": 1.0,
        "weight_decay": 1.0,
        "reward_clip": [-1.0, 5.0],
    }
    state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")

    evidence = EvidenceStore(cfg, None)
    planner = ChainPlanner(cfg, evidence)
    actions = await planner.plan()

    # Should produce two actions and reorder so that XSS (favored) comes first
    assert isinstance(actions, list) and len(actions) == 2
    tools = [a.get("tool") for a in actions]
    assert tools[0] == "xss"
    assert set(tools) == {"xss", "sqli"}
