import asyncio
import pytest
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from abbh.analyzers.endpoint_scorer import EndpointScorer
from abbh.core.storage.evidence_store import EvidenceStore


@pytest.mark.asyncio
async def test_endpoint_scorer_with_llm_success(tmp_path, monkeypatch):
    cfg = {
        "output": {"directory": str(tmp_path)},
        "xbow": {"enabled": True},
        "orchestrator": {"router": {"weights": {"scorer_bias": 0.3}}},
    }
    # Mock LLM returns list of scores
    llm = SimpleNamespace()
    llm.generate_json = AsyncMock(return_value=[
        {"url": "https://a.com?q=1", "score": 9.0, "rationale": "many params"},
        {"url": "https://b.com", "score": 5.0, "rationale": "few"},
    ])
    evidence = EvidenceStore(cfg, None)

    scorer = EndpointScorer(cfg, llm, evidence)
    state = {
        "target_url": "https://a.com",
        "discovered_params": {
            "https://a.com?q=1": ["q", "page", "sort", "id", "debug"],
            "https://b.com": ["q"]
        },
        "allowed_tools": ["sqli", "xss", "ssrf"],
    }

    scores, bias = await scorer.score(state)
    assert scores and scores[0].url == "https://a.com?q=1"
    # Should bias SQLi due to many params (heuristic + top score normalization)
    assert "sqli" in bias or "xss" in bias


@pytest.mark.asyncio
async def test_endpoint_scorer_llm_failure_fallback(tmp_path):
    cfg = {
        "output": {"directory": str(tmp_path)},
        "xbow": {"enabled": True},
    }
    # LLM raises -> fallback to heuristics
    class BadLLM:
        async def generate_json(self, *_args, **_kwargs):
            raise RuntimeError("rate limit")

    evidence = EvidenceStore(cfg, None)
    scorer = EndpointScorer(cfg, BadLLM(), evidence)
    state = {
        "target_url": "https://a.com",
        "discovered_params": {
            "https://a.com?q=1": ["q", "page", "sort", "id", "debug"],
            "https://b.com": ["q"]
        },
        "allowed_tools": ["sqli", "xss", "ssrf"],
    }
    scores, bias = await scorer.score(state)
    assert scores and scores[0].url.startswith("https://a.com")
    assert isinstance(bias, dict)
