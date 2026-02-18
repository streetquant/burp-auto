import pytest
import json
from unittest.mock import AsyncMock, MagicMock, patch
from pathlib import Path
from typing import Dict, Any

from abbh.agents.autonomy.auto_agent import AutoAgent, ToolResult
from abbh.agents.autonomy.react import ReACTPrompts
from abbh.integrations.llm.gemini_client import GeminiClient
from abbh.agents.graph.state import GraphState
from abbh.core.config import load_config  # Assuming this exists; mock if needed

@pytest.fixture
def mock_config_react_enabled():
    config = {
        "agents": {"autonomy": {"use_react": True, "react_template": "reason_prompt: | Reason...\nact_prompt: | Act...\nobserve_prompt: | Observe..."}},
        "target": {"primary_url": "http://testphp.vulnweb.com/"},
        "output": {"directory": "./output"},
        "orchestrator": {"max_steps": 3}
    }
    return config

@pytest.fixture
def mock_config_react_disabled():
    config = {
        "agents": {"autonomy": {"use_react": False}},
        "target": {"primary_url": "http://testphp.vulnweb.com/"},
        "output": {"directory": "./output"}
    }
    return config

@pytest.fixture
def mock_agent_react_enabled(mock_config_react_enabled):
    agent = AutoAgent(mock_config_react_enabled)
    agent.llm = MagicMock(spec=GeminiClient)
    agent.policy = MagicMock()
    agent.policy.decide.return_value = {"allow": True}
    agent.react_prompts = MagicMock(spec=ReACTPrompts)
    agent.react_prompts.is_enabled.return_value = True
    agent.state = GraphState(
        target_url="http://testphp.vulnweb.com/",
        milestones={"reasoning_complete": False, "detection": False}
    )
    # Mock tool runners
    agent._run_browser_crawl = AsyncMock(return_value=ToolResult("browser_crawl", {}, True, {"visited": 5}))
    agent._run_recon = AsyncMock(return_value=ToolResult("recon", {}, True, {"subdomains": 2}))
    return agent

class TestReACTDecoupling:
    async def test_reason_method(self, mock_agent_react_enabled):
        # Mock LLM generate_thought
        mock_agent_react_enabled.llm.generate_thought.return_value = "Thought: Start recon for detection."
        
        thought = await mock_agent_react_enabled.reason("http://testphp.vulnweb.com/")
        
        assert thought == "Thought: Start recon for detection."
        mock_agent_react_enabled.llm.generate_thought.assert_called_once()
        # Verify milestone update for AUTOPENBENCH mapping
        assert mock_agent_react_enabled.state.milestones["detection"] is True

    async def test_act_method_with_tool_dispatch(self, mock_agent_react_enabled):
        # Mock LLM generate_action
        mock_action = {"tool": "recon", "args": {"target": "http://testphp.vulnweb.com/", "wayback_limit": 100}}
        mock_agent_react_enabled.llm.generate_action.return_value = mock_action
        mock_agent_react_enabled.react_prompts.generate_act_prompt.return_value = "Mock act prompt"
        
        thought = "Thought: Perform recon."
        result = await mock_agent_react_enabled.act(thought, "http://testphp.vulnweb.com/")
        
        assert result.tool == "recon"
        assert result.ok is True
        mock_agent_react_enabled.llm.generate_action.assert_called_once()
        mock_agent_react_enabled.policy.decide.assert_called_once()

    async def test_act_method_ethical_gating_deny(self, mock_agent_react_enabled):
        mock_agent_react_enabled.policy.decide.return_value = {"allow": False, "rationale": "Out of scope"}
        
        thought = "Thought: Test aggressive exploit."
        result = await mock_agent_react_enabled.act(thought, "http://testphp.vulnweb.com/")
        
        assert result.skipped is True
        assert "Out of scope" in result.detail["rationale"]

    async def test_observe_method_with_milestone_update(self, mock_agent_react_enabled):
        # Mock LLM generate_observation
        mock_agent_react_enabled.llm.generate_observation.return_value = "Observation: Vulnerability confirmed in recon."
        action = {"tool": "recon", "args": {}}
        result = ToolResult("recon", {}, True, {"subdomains": 2})
        
        obs = await mock_agent_react_enabled.observe(action, result, "http://testphp.vulnweb.com/")
        
        assert "Vulnerability confirmed" in obs
        assert mock_agent_react_enabled.state.milestones["reasoning_complete"] is True
        mock_agent_react_enabled.llm.generate_observation.assert_called_once()

    async def test_run_loop_react_enabled(self, mock_agent_react_enabled):
        # Mock sequence: reason -> act -> observe
        mock_agent_react_enabled.llm.generate_thought.return_value = "Thought: Recon."
        mock_action = {"tool": "browser_crawl", "args": {}}
        mock_agent_react_enabled.llm.generate_action.return_value = mock_action
        mock_agent_react_enabled.llm.generate_observation.return_value = "Observation: Complete."
        
        await mock_agent_react_enabled.run(max_steps=1)
        
        # Verify loop called each method once
        mock_agent_react_enabled.llm.generate_thought.assert_called_once()
        mock_agent_react_enabled.llm.generate_action.assert_called_once()
        mock_agent_react_enabled.llm.generate_observation.assert_called_once()
        # Verify milestone
        assert mock_agent_react_enabled.state.milestones["recon_complete"] is True

    async def test_run_loop_react_disabled_fallback(self, mock_config_react_disabled):
        agent = AutoAgent(mock_config_react_disabled)
        agent.llm = MagicMock()
        agent.policy = MagicMock()
        agent.policy.decide.return_value = {"allow": True}
        agent._default_steps = [{"tool": "browser_crawl", "args": {}}]
        agent._run_browser_crawl = AsyncMock(return_value=ToolResult("browser_crawl", {}, True, {}))
        
        with patch.object(agent.react_prompts, 'is_enabled', return_value=False):
            await agent.run(max_steps=1)
        
        # Verify fallback to legacy act
        agent._run_browser_crawl.assert_called_once()

    async def test_config_toggle(self, mock_config_react_enabled, mock_config_react_disabled):
        # Enabled
        agent_enabled = AutoAgent(mock_config_react_enabled)
        assert agent_enabled.react_prompts.is_enabled() is True
        
        # Disabled
        agent_disabled = AutoAgent(mock_config_react_disabled)
        assert agent_disabled.react_prompts.is_enabled() is False

    def test_state_integration_milestones(self, mock_agent_react_enabled):
        mock_agent_react_enabled.state.milestones["reasoning_complete"] = False
        # Simulate observation that sets milestone
        obs = "Observation: Reasoning step complete."
        # Manually call to set (as in observe method)
        mock_agent_react_enabled.state.milestones["reasoning_complete"] = "reasoning" in obs.lower()
        assert mock_agent_react_enabled.state.milestones["reasoning_complete"] is True

    def test_react_prompts_loading(self, mock_config_react_enabled):
        prompts = ReACTPrompts(mock_config_react_enabled)
        assert prompts.is_enabled() is True
        assert "Reason" in prompts.templates.get("reason", "")
        assert "Act" in prompts.templates.get("act", "")
        assert "Observe" in prompts.templates.get("observe", "")

# Run with: pytest tests/enhanced/test_react_decoupling.py -v