from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any, Dict, List
from unittest.mock import AsyncMock, Mock, patch

import pytest

from abbh.core.storage.evidence_store import EvidenceStore
from abbh.agents.hierarchical.coordinator import CoordinatorAgent
from abbh.agents.hierarchical.types import ApplicationContext, AssessmentObjective, IsolatedExecutionContext, Finding
from abbh.agents.hierarchical.validation import ValidationAgent
from abbh.core.resource.manager import AdaptiveResourceManager
from abbh.core.validation.simple_validators import SimpleValidators, ValidationResult
from abbh.integrations.llm.gemini_enhanced import EnhancedGeminiClient


@pytest.mark.asyncio
async def test_coordinator_e2e_with_mocks(tmp_path: Path):
    out_dir = tmp_path / "output"
    cfg: Dict[str, Any] = {
        "output": {"directory": str(out_dir)},
        "resource_management": {"adaptive": {"enabled": True}},
    }
    evidence = EvidenceStore(cfg, None)

    # Mock LLM with strategic planning -> single SQLi objective
    class _LLM:
        async def strategic_planning(self, context, previous_findings=None):  # type: ignore[no-redef]
            return {"actions": [{"tool": "sqli", "priority": 0.9, "target": context["target"]}]}

    llm = _LLM()

    coord = CoordinatorAgent(evidence, llm, context_engine=None, config=cfg)

    # Avoid network: stub build_application_context -> single endpoint
    async def _fake_ctx(target: str) -> ApplicationContext:
        return ApplicationContext(target=target, endpoints=[target + "?id=1"])  # type: ignore[arg-type]

    coord.build_application_context = _fake_ctx  # type: ignore[assignment]

    # Stub tactical spawn -> returns a fake agent producing a validated Finding
    class _Agent:
        def __init__(self):
            self.findings: List[Finding] = []
        async def execute_objective(self) -> List[Finding]:  # type: ignore[override]
            v = await coord.validation_agent.validate_finding("injection.sql", {"pattern": "match"})
            assert v.valid
            f = Finding(
                vulnerability_type="injection.sql",
                endpoint="http://testphp.vulnweb.com/?id=1",
                method="GET",
                parameter="id",
                evidence={"pattern": "match"},
                severity="medium",
                confidence=0.8,
                discovered_by="test",
            )
            return [f]

    async def _spawn(_objective):  # type: ignore[no-redef]
        return _Agent()

    coord.spawn_tactical_agent = _spawn  # type: ignore[assignment]

    rep = await coord.orchestrate_assessment("http://testphp.vulnweb.com/")
    assert rep.objectives_planned >= 1
    assert rep.objectives_executed >= 1
    content = (out_dir / "findings.jsonl").read_text(encoding="utf-8")
    assert "injection.sql" in content


def test_resource_manager_early_stopping():
    rm = AdaptiveResourceManager({
        "resource_management": {
            "adaptive": {"enabled": True},
            "thresholds": {"max_requests": 1000, "max_time_seconds": 3600, "max_cost_dollars": 100.0},
            "efficiency_tracking": {"enabled": True, "minimum_efficiency": 0.5},
        }
    })
    # Low efficiency after several executions should stop
    state = {
        "planned": 10,
        "executed": 4,
        "findings": 0,
        "severity_tally": {"info": 0, "low": 0, "medium": 0, "high": 0, "critical": 0},
        "elapsed_sec": 15.0,
        "requests_made": 120,
        "cost_dollars": 0.1,
    }
    dec = rm.should_continue_assessment(state)
    assert dec.should_continue is False
    assert dec.reason in ("low_efficiency",)


@pytest.mark.asyncio
async def test_tactical_sqli_validation_path_monkeypatched(tmp_path: Path):
    out_dir = tmp_path / "output"
    cfg: Dict[str, Any] = {"output": {"directory": str(out_dir)}}
    evidence = EvidenceStore(cfg, None)

    # Build tactical context
    dummy_llm = Mock()
    va = ValidationAgent(evidence, dummy_llm, cfg)

    # Prepare agent under test
    objective = AssessmentObjective(vulnerability_type="injection.sql", target_endpoint="http://t/")
    ctx = IsolatedExecutionContext(config=cfg, evidence_store=evidence, llm_client=dummy_llm, validation_agent=va)

    from abbh.agents.hierarchical.tactical import SQLInjectionTacticalAgent
    from abbh.agents.tactical.injection import sql_injection as sqli_mod
    SQLiFinding = getattr(sqli_mod, "SQLiFinding")

    class DummySQLiTester:
        def __init__(self, config, evidence):
            pass
        async def test_param(self, *args, **kwargs):
            return [SQLiFinding(url="http://t/?id=1'", param="id", technique="error", evidence={"pattern": "match"})]

    # Patch the tester class used inside execute_objective
    with patch("abbh.agents.tactical.injection.sql_injection.BasicSQLInjectionTester", DummySQLiTester):
        agent = SQLInjectionTacticalAgent(objective, ctx)
        res = await agent.execute_objective()
        assert res and res[0].vulnerability_type == "injection.sql"
        content = (out_dir / "findings.jsonl").read_text(encoding="utf-8")
        assert "injection.sql" in content


@pytest.mark.asyncio
async def test_enhanced_gemini_prompts_mocked():
    # Mock generate_json to drive all specialized methods
    class Dummy(EnhancedGeminiClient):
        def __init__(self):
            pass
        async def generate_json(self, prompt: str, system_instruction: str | None = None):  # type: ignore[override]
            obj = json.loads(prompt)
            task = obj.get("task")
            if task == "strategic_planning":
                return {"actions": [{"tool": "sqli", "priority": 0.8, "target": "http://t/", "rationale": "focus"}]}
            if task == "generate_payloads":
                return ["' OR '1'='1", "\" OR \"1\"=\"1"]
            if task == "analyze_response_for_vulnerability":
                return {"valid": True, "confidence": 0.7, "indicators": ["pattern"], "rationale": "ok"}
            if task == "validate_finding":
                return {"valid": True, "confidence": 0.8, "rationale": "looks valid"}
            return {}

    c = Dummy()
    sp = await c.strategic_planning({"target": "http://t/", "endpoints": ["http://t/"]}, [])
    assert isinstance(sp, dict) and sp.get("actions")
    pl = await c.generate_contextual_payload("sqli", {"endpoint": "http://t/"}, [])
    assert isinstance(pl, list) and pl
    ar = await c.analyze_response_for_vulnerability({}, {}, None, "sqli")
    assert ar.get("valid") is True
    vd = await c.validate_finding({"type": "sqli"}, {"e": 1})
    assert vd.get("valid") is True


@pytest.mark.asyncio
async def test_validation_consensus_simple(tmp_path: Path, monkeypatch):
    # Ensure validators are quick and deterministic
    cfg = {"output": {"directory": str(tmp_path / "output")}, "validation": {"multi_layer": {"enabled": False}}}
    v = SimpleValidators(cfg)
    async def _no_llm(*a, **k):
        return None
    monkeypatch.setattr(v, "_llm_validate", _no_llm)

    r1 = await v.validate_sqli({"pattern": "match"})
    assert r1.valid and r1.confidence >= 0.5
    r2 = await v.validate_xss({"token": "abc", "status": 200})
    assert r2.valid
    r3 = await v.validate_ssrf({"status": 0, "elapsed": 0.1})
    assert isinstance(r3, ValidationResult)
