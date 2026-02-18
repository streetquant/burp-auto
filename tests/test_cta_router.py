from __future__ import annotations
import asyncio
from pathlib import Path
from typing import Any, Dict

import pytest

from abbh.agents.graph.graph_orchestrator import GraphOrchestrator


@pytest.mark.asyncio
async def test_router_cta_hint_blending_prioritizes_cta(tmp_path):
    # Prepare findings.jsonl with strong XSS signal so CTA favors xss
    out_dir = tmp_path / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    findings = out_dir / "findings.jsonl"
    findings.write_text(
        '{"type":"finding","ts":"2025-01-01T00:00:00+00:00","url":"http://t","category":"client.xss","title":"XSS","details":{},"severity":"high","confidence":80}\n',
        encoding="utf-8",
    )

    cfg: Dict[str, Any] = {
        "output": {"directory": str(out_dir)},
        "target": {"primary_url": "http://testphp.vulnweb.com/"},
        "testing_strategy": {"time_budget": "10m"},
        "orchestrator": {
            "router": {"weights": {"als": 0.0, "bias": 0.0, "llm": 0.0, "cta": 1.0}},
            "enable": {
                # enable only a minimal subset
                "xss": True,
                "sqli": True,
            },
        },
        # Ensure learning enabled but has no effect due to weight 0
        "learning": {"enabled": True},
    }

    orch = GraphOrchestrator(cfg)
    state: Dict[str, Any] = {"memory": {}, "findings_count": 0, "discovered_params": {}}
    res = await orch._router(state)
    assert res.get("next") == "xss"
