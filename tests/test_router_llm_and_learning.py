from __future__ import annotations
import asyncio
from typing import Any, Dict

import pytest

from abbh.agents.graph.graph_orchestrator import GraphOrchestrator
from abbh.learning.als import AdaptiveLearningSystem


@pytest.mark.asyncio
async def test_router_llm_hint_blending_prioritizes_llm(tmp_path, monkeypatch):
    cfg: Dict[str, Any] = {
        "output": {"directory": str(tmp_path)},
        "target": {"primary_url": "http://testphp.vulnweb.com/"},
        "testing_strategy": {"time_budget": "10m"},
        "orchestrator": {
            "router": {"weights": {"als": 0.0, "bias": 0.0, "llm": 1.0}},
            "enable": {
                # enable only a tiny subset to keep routing simple
                "xss": True,
                "sqli": True,
                # everything else disabled by default
            },
        },
        # Ensure learning enabled but has no effect due to weight 0
        "learning": {"enabled": True},
    }
    orch = GraphOrchestrator(cfg)

    async def fake_rank(ctx: Dict[str, Any]) -> Dict[str, Any]:
        # Strongly prefer xss over sqli
        return {"scores": {"xss": 0.9, "sqli": 0.1}}

    monkeypatch.setattr(orch.llm, "analyze_vulnerability", fake_rank)

    state: Dict[str, Any] = {"memory": {}, "findings_count": 0, "discovered_params": {}}
    res = await orch._router(state)
    assert res.get("next") == "xss"


def test_als_persistence_and_namespacing(tmp_path):
    out = str(tmp_path)
    cfg_a = {"output": {"directory": out}, "target": {"primary_url": "http://a.example"}, "learning": {"enabled": True}}
    cfg_b = {"output": {"directory": out}, "target": {"primary_url": "http://b.example"}, "learning": {"enabled": True}}

    als_a = AdaptiveLearningSystem(cfg_a)
    als_b = AdaptiveLearningSystem(cfg_b)

    # Update A only
    als_a.update("xss", {"feat": 1.0}, 1.0)
    assert als_a.state_path.exists()
    assert als_b.state_path.exists()
    assert als_a.state_path != als_b.state_path

    # Load fresh instances to ensure persisted separation
    als_a2 = AdaptiveLearningSystem(cfg_a)
    als_b2 = AdaptiveLearningSystem(cfg_b)
    sa = als_a2.summary()
    sb = als_b2.summary()
    assert "xss" in sa.get("arms", {})
    # B should have no xss updates yet
    assert "xss" not in sb.get("arms", {})

    # Update B and ensure it remains isolated
    als_b.update("sqli", {"feat": 2.0}, 2.0)
    sb2 = AdaptiveLearningSystem(cfg_b).summary()
    assert "sqli" in sb2.get("arms", {})
    # A's summary remains unchanged with respect to sqli
    sa2 = AdaptiveLearningSystem(cfg_a).summary()
    assert "sqli" not in sa2.get("arms", {})


def test_als_epsilon_decay_and_reward_clipping(tmp_path):
    cfg = {
        "output": {"directory": str(tmp_path)},
        "target": {"primary_url": "http://decay.example"},
        "learning": {
            "enabled": True,
            "alpha": 0.5,
            "epsilon": 0.5,
            "epsilon_min": 0.1,
            "epsilon_decay": 0.9,
            "reward_clip": [-0.2, 0.3],
            "weight_decay": 1.0,
        },
    }
    als = AdaptiveLearningSystem(cfg)
    e0 = als.epsilon
    # Very large reward should be clipped to 0.3
    als.update("tool", {"a": 1.0}, 10.0)
    # Weight must reflect clipped reward (alpha * reward * feat)
    w = als.state["arms"]["tool"]["weights"]["a"]
    assert 0.14 <= w <= 0.16  # 0.5 * 0.3 * 1.0 = 0.15
    # Epsilon should have decayed but not below epsilon_min
    assert als.epsilon <= e0
    assert als.epsilon >= cfg["learning"]["epsilon_min"]
