from __future__ import annotations

import asyncio
import json
import pytest
from unittest.mock import AsyncMock

from abbh.integrations.llm.gemini_enhanced import EnhancedGeminiClient


@pytest.mark.asyncio
async def test_generate_json_retry_and_degrade(monkeypatch):
    client = EnhancedGeminiClient({"gemini": {"api_key": "dummy"}})

    # Force generate_json to fail twice
    async def _fail(*a, **k):
        raise RuntimeError("rate limited")

    monkeypatch.setattr(client, "generate_json", _fail, raising=True)

    # Call a method that uses _retry_generate_json path
    res = await client.validate_finding({"k": 1}, {"e": 1})
    # Should degrade with fallback structure and not raise
    assert isinstance(res, dict)
    assert "valid" in res


@pytest.mark.asyncio
async def test_generate_contextual_payload_degrade_to_text(monkeypatch):
    client = EnhancedGeminiClient({"gemini": {"api_key": "dummy"}})

    # generate_json fails, text path returns invalid then parsed to []
    async def _fail(*a, **k):
        raise RuntimeError("fail json")

    async def _text(*a, **k):
        # Return something non-JSON; client should parse and result in []/items
        return "not json"

    monkeypatch.setattr(client, "generate_json", _fail, raising=True)
    monkeypatch.setattr(client, "generate_text", _text, raising=True)

    out = await client.generate_contextual_payload("xss", {"endpoint": "http://t/"}, [])
    assert isinstance(out, list)
    # May be empty due to unparsable payloads, but should not raise
    assert out == [] or isinstance(out[0], (str, client.PayloadItem))
