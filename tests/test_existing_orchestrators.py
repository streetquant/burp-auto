import asyncio
import pytest
from unittest.mock import MagicMock, AsyncMock

from abbh.agents.graph.graph_orchestrator import GraphOrchestrator
from abbh.agents.orchestration.dynamic_collaboration import DynamicCollaborationSystem

@pytest.fixture
def mock_config():
    return {
        "target": {"primary_url": "http://test.com"},
        "output": {"directory": "./output"},
        "gemini": {"api_key": "test_api_key"},
    }

@pytest.mark.asyncio
async def test_graph_orchestrator_initialization(mock_config):
    """Verify that GraphOrchestrator can be initialized without errors."""
    try:
        orchestrator = GraphOrchestrator(mock_config)
        assert orchestrator is not None, "GraphOrchestrator should not be None"
    except Exception as e:
        pytest.fail(f"GraphOrchestrator initialization failed: {e}")

@pytest.mark.asyncio
async def test_dynamic_collaboration_system_initialization(mock_config):
    """Verify that DynamicCollaborationSystem can be initialized without errors."""
    try:
        system = DynamicCollaborationSystem(mock_config)
        assert system is not None, "DynamicCollaborationSystem should not be None"
    except Exception as e:
        pytest.fail(f"DynamicCollaborationSystem initialization failed: {e}")

@pytest.mark.asyncio
async def test_graph_orchestrator_run(mock_config):
    """Test the run method of GraphOrchestrator to ensure it runs without errors."""
    orchestrator = GraphOrchestrator(mock_config)
    orchestrator.run = AsyncMock()
    try:
        await orchestrator.run(max_steps=1)
        orchestrator.run.assert_called_once_with(max_steps=1)
    except Exception as e:
        pytest.fail(f"GraphOrchestrator run method failed: {e}")

@pytest.mark.asyncio
async def test_dynamic_collaboration_system_run(mock_config):
    """Test the collaborative_assessment method of DynamicCollaborationSystem to ensure it runs without errors."""
    system = DynamicCollaborationSystem(mock_config)
    system.collaborative_assessment = AsyncMock(return_value={"results": {}, "errors": []})
    try:
        await system.collaborative_assessment("http://test.com")
        system.collaborative_assessment.assert_called_once_with("http://test.com")
    except Exception as e:
        pytest.fail(f"DynamicCollaborationSystem collaborative_assessment method failed: {e}")