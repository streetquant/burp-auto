import asyncio
from typing import Any, Dict

import pytest

from abbh.core.validation.simple_validators import SimpleValidators


@pytest.mark.asyncio
async def test_validate_ssrf_oob_confirmed(tmp_path):
    cfg: Dict[str, Any] = {"output": {"directory": str(tmp_path / "output")}}
    v = SimpleValidators(cfg)
    res = await v.validate_ssrf({"oob_event": {"hit": True}, "oob_token": "t"})
    assert res.valid is True
    assert res.confidence >= 0.85


@pytest.mark.asyncio
async def test_validate_ssrf_anomaly(tmp_path, monkeypatch):
    cfg: Dict[str, Any] = {"output": {"directory": str(tmp_path / "output")}}
    v = SimpleValidators(cfg)
    # Ensure LLM path is not used
    async def bad_llm(self, vuln_type: str, payload: Dict[str, Any]):
        return None
    monkeypatch.setattr(SimpleValidators, "_llm_validate", bad_llm, raising=True)

    res = await v.validate_ssrf({"status": 0, "elapsed": 0.1})
    assert res.valid is True
    assert 0.5 <= res.confidence <= 0.7


@pytest.mark.asyncio
async def test_validate_xss_reflected(tmp_path, monkeypatch):
    cfg: Dict[str, Any] = {"output": {"directory": str(tmp_path / "output")}}
    v = SimpleValidators(cfg)

    async def bad_llm(self, vuln_type: str, payload: Dict[str, Any]):
        return None
    monkeypatch.setattr(SimpleValidators, "_llm_validate", bad_llm, raising=True)

    res = await v.validate_xss({"token": "abc123", "status": 200})
    assert res.valid is True
    assert res.confidence >= 0.5


@pytest.mark.asyncio
async def test_validate_sqli_error(tmp_path, monkeypatch):
    cfg: Dict[str, Any] = {"output": {"directory": str(tmp_path / "output")}}
    v = SimpleValidators(cfg)

    async def bad_llm(self, vuln_type: str, payload: Dict[str, Any]):
        return None
    monkeypatch.setattr(SimpleValidators, "_llm_validate", bad_llm, raising=True)

    res = await v.validate_sqli({"pattern": "SQL syntax error"})
    assert res.valid is True
    assert res.confidence >= 0.6
