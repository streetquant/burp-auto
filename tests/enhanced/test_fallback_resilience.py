import pytest
from unittest.mock import AsyncMock, patch

from abbh.agents.graph.graph_orchestrator import GraphOrchestrator


@pytest.mark.asyncio
async def test_llm_health_degrade_disables_llm_weight(tmp_path, monkeypatch):
    cfg = {
        "output": {"directory": str(tmp_path)},
        "target": {"primary_url": "http://testphp.vulnweb.com/"},
        "orchestrator": {"router": {"weights": {"als": 0.6, "bias": 0.3, "llm": 0.5}}},
    }
    orch = GraphOrchestrator(cfg)

    # Make LLM analyze_vulnerability return non-dict to count as failure
    async def bad_analyze(_ctx):
        return "not a dict"

    monkeypatch.setattr(orch.llm, "analyze_vulnerability", bad_analyze)

    # Call _llm_hint_scores >=5 times to trigger degrade
    allowed = ["sqli", "xss"]
    state = {"findings_count": 0}
    for _ in range(5):
        res = await orch._llm_hint_scores(allowed, state)
        assert res == {}

    # Degraded flag should be true and subsequent hint scores remain empty
    assert orch._llm_degraded is True
    res2 = await orch._llm_hint_scores(allowed, state)
    assert res2 == {}


@pytest.mark.asyncio
async def test_router_uses_scorer_bias(tmp_path, monkeypatch):
    cfg = {
        "output": {"directory": str(tmp_path)},
        "target": {"primary_url": "http://testphp.vulnweb.com/"},
        "xbow": {"enabled": True},
        "orchestrator": {"router": {"weights": {"als": 0.0, "bias": 0.0, "llm": 0.0, "cta": 0.0, "scorer_bias": 1.0}}},
    }
    orch = GraphOrchestrator(cfg)

    # Allowed tools are sqli and xss; bias should make sqli top
    monkeypatch.setattr(orch, "_allowed_tools", lambda: ["sqli", "xss"])  # noqa

    async def fake_score(state):
        return [], {"sqli": 1.0, "xss": 0.1}

    monkeypatch.setattr(orch.endpoint_scorer, "score", fake_score)

    state = {"target_url": cfg["target"]["primary_url"]}
    nxt = await orch._router(state)
    assert nxt.get("next") in ("sqli", "xss")
    assert nxt.get("next") == "sqli"
