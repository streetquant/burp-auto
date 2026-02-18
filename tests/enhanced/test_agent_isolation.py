import asyncio
import json
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from abbh.agents.graph.graph_orchestrator import GraphOrchestrator


@pytest.mark.asyncio
async def test_isolation_runs_and_logs(tmp_path, monkeypatch):
    cfg = {
        "output": {"directory": str(tmp_path)},
        "xbow": {"enabled": True, "isolation": {"enabled": True}},
        "orchestrator": {"router": {"weights": {"als": 0.6, "bias": 0.3}}},
        "policy": {"require_consent_for_safe_tools": False},
        "reliability": {"streaming": {"enabled": True}},
        "target": {"primary_url": "http://testphp.vulnweb.com/"},
        "runtime": {"config_path": str(tmp_path / "dummy.yaml")},
    }

    orch = GraphOrchestrator(cfg)

    # Allow policy decisions for risky tools
    with patch("abbh.core.policy.llm_policy.LLMPolicyController.decide", new_callable=lambda: AsyncMock(return_value={"allow": True, "rationale": "ok"})):
        # Mock isolation helper to simulate findings
        async def fake_iso(tool, budgets):
            if tool == "sqli":
                return 2, "iso-sqli"
            if tool == "xss":
                return 0, "iso-xss"
            if tool == "ssrf":
                return 1, "iso-ssrf"
            return -1, ""

        monkeypatch.setattr(orch, "_run_tool_isolated_cli", fake_iso)

        state = {"target_url": cfg["target"]["primary_url"], "findings_count": 0}
        state = await orch._node_sqli(state)
        state = await orch._node_xss(state)
        state = await orch._node_ssrf(state)

        # Findings aggregated
        assert state["findings_count"] >= 3

        # State log should contain isolation ids
        state_file = Path(cfg["output"]["directory"]) / "orchestrator_state.jsonl"
        assert state_file.exists()
        tail = state_file.read_text(encoding="utf-8").strip().splitlines()
        # Look for any step having isolation_id
        found_iso = any("isolation_id" in line for line in tail[-10:])
        assert found_iso


@pytest.mark.asyncio
async def test_parallel_failure_circuit_breaker(tmp_path, monkeypatch):
    cfg = {
        "output": {"directory": str(tmp_path)},
        "xbow": {"enabled": True},
        "reliability": {"circuit_breaker": {"enabled": True, "recovery_time_sec": 0.01}},
        "target": {"primary_url": "http://testphp.vulnweb.com/"},
    }
    orch = GraphOrchestrator(cfg)

    # Force recon/fingerprint/inference mapping in _run_parallel_tools
    async def bad_recon(state):
        raise RuntimeError("boom")

    async def bad_fingerprint(state):
        raise RuntimeError("boom")

    async def good_inference(state):
        return state

    monkeypatch.setattr(orch, "_node_recon", bad_recon)
    monkeypatch.setattr(orch, "_node_fingerprint", bad_fingerprint)
    monkeypatch.setattr(orch, "_node_sqli", good_inference)

    slept = {"count": 0}

    async def fake_sleep(secs):
        slept["count"] += 1
        # do not actually sleep
        return None

    with patch("asyncio.sleep", new=fake_sleep):
        state = {"target_url": cfg["target"]["primary_url"], "findings_count": 0}
        merged = await orch._run_parallel_tools(["recon", "fingerprint", "inference"], state)
        # Should still return a state, not raise
        assert isinstance(merged, dict)
        # Circuit breaker triggered sleep once
        assert slept["count"] >= 1
