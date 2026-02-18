from __future__ import annotations

import asyncio
import time
import tracemalloc
from pathlib import Path
from typing import Any, Dict

import pytest

from abbh.core.validation.simple_validators import SimpleValidators
from abbh.learning.als import AdaptiveLearningSystem


@pytest.mark.asyncio
async def test_validation_perf_and_memory(tmp_path: Path, monkeypatch):
    cfg: Dict[str, Any] = {"output": {"directory": str(tmp_path / "output")}, "validation": {"multi_layer": {"enabled": False}}}
    v = SimpleValidators(cfg)

    async def _no_llm(*a, **k):
        return None
    monkeypatch.setattr(v, "_llm_validate", _no_llm)

    tracemalloc.start()
    t0 = time.perf_counter()
    for _ in range(500):
        r1 = await v.validate_sqli({"pattern": "error"})
        r2 = await v.validate_xss({"token": "tk", "status": 200})
        r3 = await v.validate_ssrf({"status": 0, "elapsed": 0.05})
        assert r1 is not None and r2 is not None and r3 is not None
    elapsed = time.perf_counter() - t0
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    # Soft performance guard: should comfortably run under a few seconds on CI
    assert elapsed < 5.0
    # Memory guard: peak extra allocation should be below ~10MB for this test
    assert peak < 10 * 1024 * 1024


def test_learning_system_update_perf(tmp_path: Path):
    out_dir = tmp_path / "output"
    cfg: Dict[str, Any] = {"output": {"directory": str(out_dir)}, "learning": {"enabled": True, "epsilon": 0.0}}
    als = AdaptiveLearningSystem(cfg)

    features = {"feat1": 1.0, "feat2": 0.5, "feat3": -0.25}
    t0 = time.perf_counter()
    for i in range(2000):
        arm = "toolA" if (i % 2 == 0) else "toolB"
        reward = 1.0 if (i % 5 == 0) else 0.0
        als.update(arm, features, reward)
    elapsed = time.perf_counter() - t0
    s = als.summary()
    assert "arms" in s and isinstance(s["arms"], dict)
    # Soft performance guard
    assert elapsed < 5.0


@pytest.mark.asyncio
async def test_many_validator_instances_memory(tmp_path: Path, monkeypatch):
    cfg: Dict[str, Any] = {"output": {"directory": str(tmp_path / "output")}, "validation": {"multi_layer": {"enabled": False}}}
    tracemalloc.start()
    validators = [SimpleValidators(cfg) for _ in range(200)]
    # Ensure their LLM path is disabled
    async def _no_llm(*a, **k):
        return None
    for v in validators:
        monkeypatch.setattr(v, "_llm_validate", _no_llm)
    # Run a quick validation on first/last
    r1 = await validators[0].validate_sqli({"pattern": "p"})
    r2 = await validators[-1].validate_xss({"token": "t", "status": 200})
    assert r1 is not None and r2 is not None
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    # Memory guard: creating many validators should not exceed ~20MB extra peak
    assert peak < 20 * 1024 * 1024
