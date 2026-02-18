from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any, Dict, List
import pytest

from abbh.core.policy.llm_policy import LLMPolicyController


@pytest.mark.asyncio
async def test_force_allow_all_with_payload_fallback(tmp_path: Path, monkeypatch):
    cfg: Dict[str, Any] = {
        "output": {"directory": str(tmp_path / "output")},
        "gemini": {"enhanced_client": {"enabled": True}},
        "policy": {
            "llm_gate": True,
            "gating": {"mode": "force_allow"},
            "force_allow_all": True,
            "force_allow_tools": [],
        },
    }
    pol = LLMPolicyController(cfg)

    # LLM denies and provides no payloads
    async def _deny_decision(prompt):
        return {"allow": False, "payloads": []}

    # Fallback contextual payloads provided by client
    async def _ctx_payload(tool, ctx, previous_attempts=None):  # type: ignore[override]
        return ["' OR '1'='1", "\" OR \"1\"=\"1"]

    monkeypatch.setattr(pol, "client", pol.client, raising=True)
    monkeypatch.setattr(pol.client, "analyze_vulnerability", _deny_decision, raising=True)
    monkeypatch.setattr(pol.client, "generate_contextual_payload", _ctx_payload, raising=True)

    dec = await pol.decide("sqli", {"target": "http://t"})
    assert dec["allow"] is True  # force-allow applied
    # For sqli, payloads should be structured dict with error_based
    assert isinstance(dec["payloads"], dict)
    assert dec["payloads"].get("error_based")


@pytest.mark.asyncio
async def test_strict_mode_denies_when_llm_denies(tmp_path: Path, monkeypatch):
    cfg: Dict[str, Any] = {
        "output": {"directory": str(tmp_path / "output")},
        "policy": {
            "llm_gate": True,
            "gating": {"mode": "strict"},
            "force_allow_all": False,
        },
    }
    pol = LLMPolicyController(cfg)

    async def _deny(prompt):
        return {"allow": False}

    monkeypatch.setattr(pol.client, "analyze_vulnerability", _deny, raising=True)
    dec = await pol.decide("xss", {"target": "http://t"})
    assert dec["allow"] is False


@pytest.mark.asyncio
async def test_payload_generation_when_llm_empty(tmp_path: Path, monkeypatch):
    cfg: Dict[str, Any] = {
        "output": {"directory": str(tmp_path / "output")},
        "gemini": {"enhanced_client": {"enabled": True}},
        "policy": {
            "llm_gate": True,
            "gating": {"mode": "force_allow"},
            "force_allow_all": True,
        },
    }
    pol = LLMPolicyController(cfg)

    async def _empty(prompt):
        return {}

    async def _ctx_payload(tool, ctx, previous_attempts=None):  # type: ignore[override]
        if tool == "xss":
            return ["'\"><{TOKEN}>", "<img src=x onerror=alert(1)>"]
        return []

    monkeypatch.setattr(pol.client, "analyze_vulnerability", _empty, raising=True)
    monkeypatch.setattr(pol.client, "generate_contextual_payload", _ctx_payload, raising=True)

    dec = await pol.decide("xss", {"target": "http://t"})
    assert dec["allow"] is True
    assert isinstance(dec["payloads"], list)
    assert len(dec["payloads"]) >= 1
