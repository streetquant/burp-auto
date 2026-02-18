import pytest

from abbh.core.validation.simple_validators import SimpleValidators


@pytest.mark.asyncio
async def test_validate_sqli_heuristic_true():
    cfg = {}
    v = SimpleValidators(cfg)
    res = await v.validate_sqli({"pattern": "SQL syntax error"})
    assert res.valid is True
    assert res.confidence >= 0.6


@pytest.mark.asyncio
async def test_validate_xss_reflection_true():
    cfg = {}
    v = SimpleValidators(cfg)
    res = await v.validate_xss({"token": "abc123", "status": 200})
    assert res.valid is True
    assert res.confidence >= 0.5


@pytest.mark.asyncio
async def test_validate_ssrf_oob_true():
    cfg = {}
    v = SimpleValidators(cfg)
    res = await v.validate_ssrf({"oob_event": {"hit": True}, "status": 0, "elapsed": 0.1})
    assert res.valid is True
    assert res.confidence >= 0.8


@pytest.mark.asyncio
async def test_validate_ssrf_anomaly_true():
    cfg = {}
    v = SimpleValidators(cfg)
    res = await v.validate_ssrf({"status": 0, "elapsed": 0.1})
    assert res.valid is True
    assert res.confidence >= 0.3
