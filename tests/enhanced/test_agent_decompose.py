import pytest
from unittest.mock import AsyncMock

from abbh.agents.autonomy.decomposition import DecompositionHelper


@pytest.mark.asyncio
async def test_decompose_with_llm_success(monkeypatch):
    cfg = {"gemini": {}}
    helper = DecompositionHelper(cfg)
    # Mock LLM to return list
    async def fake_generate_json(prompt, *args, **kwargs):
        return [
            {"goal": "recon parameters", "tool": "sqli", "expected_output": "param list"},
            {"goal": "inject boolean-based", "tool": "sqli", "expected_output": "length delta"},
        ]
    monkeypatch.setattr(helper.llm, "generate_json", fake_generate_json)
    subs = await helper.decompose("sqli", "http://testphp.vulnweb.com/api", None, max_subgoals=5)
    assert subs and subs[0].goal.startswith("recon")


@pytest.mark.asyncio
async def test_decompose_fallback_when_llm_fails(monkeypatch):
    cfg = {"gemini": {}, "agents": {"autonomy": {"decomposition": {"sqli": ["recon", "inject", "validate"]}}}}
    helper = DecompositionHelper(cfg)
    async def bad_generate_json(*_a, **_k):
        raise RuntimeError("rate limited")
    monkeypatch.setattr(helper.llm, "generate_json", bad_generate_json)
    subs = await helper.decompose("sqli", "http://testphp.vulnweb.com/", None, max_subgoals=3)
    assert len(subs) >= 1
