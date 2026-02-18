"""Tests for the enhanced CoordinatorAgent."""

import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from abbh.agents.hierarchical.coordinator import CoordinatorAgent
from abbh.agents.hierarchical.types import AssessmentObjective, ApplicationContext
from abbh.core.storage.evidence_store import EvidenceStore
from abbh.integrations.llm.gemini_client import GeminiClient


@pytest.fixture
def mock_config():
    return {
        "validation": {
            "multi_layer": {"enabled": True}
        },
        "resource_management": {
            "adaptive": {"enabled": True},
            "thresholds": {"max_requests": 100, "max_time_seconds": 300}
        }
    }


@pytest.fixture
def mock_evidence_store():
    store = MagicMock(spec=EvidenceStore)
    store.emit_event = AsyncMock()
    store.compute_rate_metrics = MagicMock(return_value={})
    store.export_metrics_json = MagicMock()
    return store


@pytest.fixture
def mock_llm_client():
    client = MagicMock(spec=GeminiClient)
    client.generate_json = AsyncMock(return_value={
        "actions": [
            {"tool": "sqli", "priority": 0.8, "target": "https://example.com/api", "rationale": "High priority SQLi test"}
        ]
    })
    return client


@pytest.fixture
def coordinator_agent(mock_config, mock_evidence_store, mock_llm_client):
    return CoordinatorAgent(
        evidence_store=mock_evidence_store,
        llm_client=mock_llm_client,
        context_engine=None,
        config=mock_config
    )


@pytest.mark.asyncio
async def test_orchestrate_assessment_basic(coordinator_agent, mock_evidence_store):
    """Test basic assessment orchestration flow."""
    target = "https://example.com"
    
    with patch.object(coordinator_agent, 'build_application_context') as mock_build, \
         patch.object(coordinator_agent, 'generate_assessment_plan') as mock_plan, \
         patch.object(coordinator_agent, '_execute_objectives') as mock_execute:
        
        # Mock context
        mock_context = ApplicationContext(target=target, endpoints=["https://example.com/api"])
        mock_build.return_value = mock_context
        
        # Mock plan
        mock_objectives = [
            AssessmentObjective(
                vulnerability_type="injection.sql",
                target_endpoint="https://example.com/api",
                priority=0.8
            )
        ]
        mock_plan.return_value = mock_objectives
        
        # Mock execution
        mock_execute.return_value = []
        
        # Run assessment
        result = await coordinator_agent.orchestrate_assessment(target)
        
        # Verify calls
        mock_build.assert_called_once_with(target)
        mock_plan.assert_called_once_with(mock_context)
        mock_execute.assert_called_once_with(mock_objectives, mock_context)
        
        # Verify result
        assert result.target == target
        assert result.objectives_planned == 1
        assert result.objectives_executed == 0


@pytest.mark.asyncio
async def test_build_application_context_fallback(coordinator_agent):
    """Test context building with fallback to simple crawler."""
    target = "https://example.com"
    
    with patch('abbh.agents.hierarchical.coordinator.SimpleHttpCrawler') as mock_crawler_class, \
         patch('abbh.agents.hierarchical.coordinator.ResponseAnalyzer') as mock_analyzer_class:
        
        # Mock crawler
        mock_crawler = AsyncMock()
        mock_crawler.enumerate_get_samples.return_value = {"https://example.com": ["https://example.com/api"]}
        mock_crawler.enumerate_get_endpoints.return_value = {"https://example.com": ["id", "name"]}
        mock_crawler.crawl = AsyncMock()
        mock_crawler_class.return_value = mock_crawler
        
        # Mock analyzer
        mock_analyzer = MagicMock()
        mock_analyzer.tech_stack = ["json_api"]
        mock_analyzer.auth_type = "session_based"
        mock_analyzer.navigation_graph = {}
        mock_analyzer_class.return_value = mock_analyzer
        
        # Run context building
        context = await coordinator_agent.build_application_context(target)
        
        # Verify result
        assert context.target == target
        assert "https://example.com/api" in context.endpoints
        assert hasattr(context, "tech_stack")
        assert hasattr(context, "auth_type")


@pytest.mark.asyncio
async def test_generate_assessment_plan_with_scorer(coordinator_agent):
    """Test plan generation using EndpointScorer."""
    context = ApplicationContext(
        target="https://example.com",
        endpoints=["https://example.com/api"]
    )
    setattr(context, "_discovered_params", {"https://example.com/api": ["id", "name"]})
    
    with patch('abbh.agents.hierarchical.coordinator.EndpointScorer') as mock_scorer_class:
        # Mock scorer
        mock_scorer = AsyncMock()
        mock_scorer.score.return_value = (
            [MagicMock(url="https://example.com/api", score=0.8, risk_factors=["user_input"])],
            {"ssrf": 0.1}
        )
        mock_scorer_class.return_value = mock_scorer
        
        # Run plan generation
        objectives = await coordinator_agent.generate_assessment_plan(context)
        
        # Verify result
        assert len(objectives) >= 2  # Should have SQLi and XSS objectives
        assert any(obj.vulnerability_type == "injection.sql" for obj in objectives)
        assert any(obj.vulnerability_type == "client.xss" for obj in objectives)


@pytest.mark.asyncio
async def test_spawn_tactical_agent(coordinator_agent):
    """Test tactical agent spawning."""
    objective = AssessmentObjective(
        vulnerability_type="injection.sql",
        target_endpoint="https://example.com/api",
        priority=0.8
    )
    
    with patch('abbh.agents.hierarchical.coordinator.SQLInjectionTacticalAgent') as mock_agent_class:
        mock_agent = MagicMock()
        mock_agent_class.return_value = mock_agent
        
        # Spawn agent
        agent = await coordinator_agent.spawn_tactical_agent(objective)
        
        # Verify agent creation
        assert agent == mock_agent
        mock_agent_class.assert_called_once()


@pytest.mark.asyncio
async def test_resource_management_early_stop(coordinator_agent):
    """Test early stopping due to resource limits."""
    target = "https://example.com"
    
    with patch.object(coordinator_agent, 'build_application_context') as mock_build, \
         patch.object(coordinator_agent, 'generate_assessment_plan') as mock_plan, \
         patch.object(coordinator_agent, '_execute_objectives') as mock_execute:
        
        # Mock context and plan
        mock_context = ApplicationContext(target=target, endpoints=[])
        mock_build.return_value = mock_context
        mock_plan.return_value = []
        
        # Mock execution that triggers early stop
        mock_execute.return_value = []
        
        # Mock resource manager to return early stop
        with patch.object(coordinator_agent.resource_manager, 'should_continue_assessment') as mock_continue:
            mock_continue.return_value = MagicMock(should_continue=False, reason="time_budget_exceeded")
            
            # Run assessment
            result = await coordinator_agent.orchestrate_assessment(target)
            
            # Verify early stop was handled
            assert result.target == target


def test_normalize_vuln(coordinator_agent):
    """Test vulnerability type normalization."""
    assert coordinator_agent._normalize_vuln("sql_injection") == "injection.sql"
    assert coordinator_agent._normalize_vuln("xss") == "client.xss"
    assert coordinator_agent._normalize_vuln("ssrf") == "injection.ssrf"
    assert coordinator_agent._normalize_vuln("business_logic") == "business.logic"
    assert coordinator_agent._normalize_vuln("unknown") == "injection.sql"


def test_objective_manifest(coordinator_agent):
    """Test objective manifest generation."""
    objective = AssessmentObjective(
        vulnerability_type="injection.sql",
        target_endpoint="https://example.com/api",
        priority=0.8
    )
    
    manifest = coordinator_agent._objective_manifest(objective)
    
    assert manifest["type"] == "injection.sql"
    assert manifest["target"] == "https://example.com/api"
    assert manifest["priority"] == 0.8


def test_severity_tally(coordinator_agent):
    """Test severity tally calculation."""
    from abbh.agents.hierarchical.types import Finding
    
    findings = [
        Finding("sqli", "https://example.com/api", "GET", "id", {}, "high", 0.8, "test"),
        Finding("xss", "https://example.com/api", "GET", "name", {}, "medium", 0.6, "test"),
        Finding("ssrf", "https://example.com/api", "GET", None, {}, "low", 0.4, "test"),
    ]
    
    tally = coordinator_agent._severity_tally(findings)
    
    assert tally["high"] == 1
    assert tally["medium"] == 1
    assert tally["low"] == 1
    assert tally["info"] == 0
    assert tally["critical"] == 0
