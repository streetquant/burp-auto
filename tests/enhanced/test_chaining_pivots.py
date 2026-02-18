import asyncio
import json
from unittest.mock import Mock, patch, AsyncMock, MagicMock
import pytest
from typing import Dict, Any, List

from abbh.exploits.chain_executor import ChainExecutor
from abbh.agents.support.exploit_chaining import ExploitChainingAgent
from abbh.agents.tactical.pivoting_agent import PivotingAgent
from abbh.agents.orchestration.dynamic_collaboration import DynamicCollaborationSystem
from abbh.core.arsenal.ued import UnifiedExploitDescriptor
from abbh.core.memory.pmt import PenetrationMemoryTree
from abbh.core.config import load_config
from abbh.core.storage.evidence_store import EvidenceStore
from abbh.integrations.llm.gemini_client import GeminiClient
from abbh.integrations.external_tools.nmap_wrapper import scan_top_ports
from abbh.integrations.external_tools.metasploit_wrapper import msf_version


@pytest.fixture
def config():
    return load_config("config/default.yaml")


@pytest.fixture
def evidence_store():
    return Mock(spec=EvidenceStore)


@pytest.fixture
def gemini_client():
    client = Mock(spec=GeminiClient)
    client.generate_json.return_value = {
        "primitives": ["upload", "rce"],
        "steps": [{"step": 1, "primitive": "upload", "ued_query": "file_upload_rce"}]
    }
    return client


@pytest.fixture
def chain_executor(config, evidence_store, gemini_client):
    executor = Mock(spec=ChainExecutor)
    executor._load_ued.return_value = UnifiedExploitDescriptor(
        language="python",
        main_script="upload_rce.py",
        parameters={"file_content": "<?php system($_GET['cmd']); ?>"},
        browser_payloads=["upload shell.php"]
    )
    executor.execute_chain.return_value = {
        "executed": 1,
        "states": {"chain_0": {"success": True}}
    }
    return executor


class TestChainExecutor:
    @pytest.mark.asyncio
    async def test_execute_chain(self, config, evidence_store, gemini_client):
        executor = ChainExecutor(config, evidence_store)
        executor.gemini = gemini_client
        executor._load_ued = AsyncMock(return_value=UnifiedExploitDescriptor(
            language="python",
            main_script="test.py",
            parameters={"payload": "test_payload"},
            exploit_steps=["step1"]
        ))

        result = await executor.execute_chain("file_upload", {"target": "http://test"}, [])
        assert result["executed"] > 0
        gemini_client.generate_json.assert_called_once()


class TestExploitChainingAgent:
    @pytest.mark.asyncio
    async def test_execute_post_poc(self, config, evidence_store):
        agent = ExploitChainingAgent(config, evidence_store)
        agent.chain_executor = Mock()
        agent.chain_executor.execute_chain.return_value = {"executed": 1}
        agent._ethical_consent_check = AsyncMock(return_value=True)
        agent.pmt.add_node.return_value = "poc_node_id"

        context = {"target": "http://test", "details": {"payload": "poc"}}
        result = await agent.execute_post_poc("upload", context)

        assert result["executed"] == 1
        agent._ethical_consent_check.assert_called_once()
        agent.pmt.add_node.assert_called()


    @pytest.mark.asyncio
    async def test_ethical_consent_check_denied(self, config, evidence_store):
        agent = ExploitChainingAgent(config, evidence_store)
        agent._ethical_consent_check = AsyncMock(return_value=False)

        context = {"target": "http://test"}
        result = await agent.execute_post_poc("upload", context)

        assert "Ethical consent denied" in str(result)


class TestPivotingAgent:
    @pytest.mark.asyncio
    async def test_web_to_system_pivot(self, config, evidence_store, gemini_client):
        agent = PivotingAgent(config, evidence_store)
        agent.gemini_client = gemini_client
        agent._query_ued_for_tool = AsyncMock(return_value=UnifiedExploitDescriptor(
            language="python",
            main_script="nmap.py",
            parameters={"host": "10.0.0.0/8"},
            setup_steps=["install nmap"]
        ))
        with patch("abbh.agents.tactical.pivoting_agent.scan_top_ports", return_value={"services": [{"port": 80}]}):
            context = {"vulnerable_endpoint": "http://test", "vulnerability_type": "ssrf"}
            result = await agent.web_to_system_pivot(context)

        assert "pivots" in result
        agent.gemini_client.generate_json.assert_called_once()
        agent.pmt.add_node.assert_called()


    @pytest.mark.asyncio
    async def test_pivot_chain_to_enh6(self, config, evidence_store, gemini_client, chain_executor):
        agent = PivotingAgent(config, evidence_store)
        agent.gemini_client = gemini_client
        agent.chain_executor = chain_executor
        agent._query_ued_for_tool = AsyncMock(return_value=UnifiedExploitDescriptor())

        context = {"vulnerable_endpoint": "http://test", "vulnerability_type": "ssrf"}
        result = await agent.web_to_system_pivot(context)

        assert "enh6_chain" in result["pivots"]
        chain_executor.execute_chain.assert_called_once()


class TestDynamicCollaboration:
    @pytest.mark.asyncio
    async def test_dynamic_delegation_to_pivot(self, config):
        system = DynamicCollaborationSystem(config)
        system.pivoting_agent = AsyncMock()
        system.pivoting_agent.web_to_system_pivot.return_value = {"pivots": {"nmap": {"services": []}}}

        # Mock task for pivoting
        class MockTask:
            id = "test_task"
            type = "pivoting"
            requirements = {"vuln_type": "ssrf", "findings": []}
            target = "http://test"

        # Mock strategy with pivoting task
        strategy = [MockTask()]

        with patch.object(system, "tool_integration") as mock_tool, \
             patch.object(system, "planner") as mock_planner, \
             patch.object(system, "feedback_manager") as mock_feedback:

            mock_tool.delegate.return_value = {"result": "mock"}
            mock_feedback.collect_feedback.return_value = Mock(needs_refinement=False)
            mock_planner.create_strategy.return_value = strategy

            result = await system.collaborative_assessment("http://test")
            assert "pivots" in json.dumps(result["results"])  # Check delegation happened
            system.pivoting_agent.web_to_system_pivot.assert_called_once()


@pytest.mark.asyncio
async def test_integration_mock(config, evidence_store):
    """High-level integration test with all mocks."""
    # Mock Gemini for chain mapping
    with patch("abbh.integrations.llm.gemini_client.GeminiClient.generate_json", new_callable=AsyncMock) as mock_gemini:
        mock_gemini.return_value = {"steps": [{"primitive": "rce"}]}

        # Mock UED load
        with patch("abbh.exploits.chain_executor.ChainExecutor._load_ued", new_callable=AsyncMock) as mock_ued:
            mock_ued.return_value = UnifiedExploitDescriptor(main_script="rce.py")

            # Mock Nmap/Metasploit
            with patch("abbh.integrations.external_tools.nmap_wrapper.scan_top_ports") as mock_nmap:
                mock_nmap.return_value = {"services": [{"port": 445}]}

            with patch("abbh.integrations.external_tools.metasploit_wrapper.msf_version") as mock_msf:
                mock_msf.return_value = {"ok": True}

                # Create agents
                chain_exec = ChainExecutor(config, evidence_store)
                chaining_agent = ExploitChainingAgent(config, evidence_store)
                chaining_agent.chain_executor = chain_exec
                pivot_agent = PivotingAgent(config, evidence_store)
                pivot_agent.chain_executor = chain_exec

                # Test chain
                chain_result = await chain_exec.execute_chain("upload", {"target": "http://test"}, [])
                assert chain_result["executed"] > 0

                # Test post-POC
                post_poc_result = await chaining_agent.execute_post_poc("upload", {"target": "http://test"})
                assert "executed" in post_poc_result

                # Test pivot
                pivot_result = await pivot_agent.web_to_system_pivot({"vulnerable_endpoint": "http://test", "vulnerability_type": "ssrf"})
                assert "pivots" in pivot_result

                # Verify PMT used
                assert len(chain_exec.pmt.nodes) > 0
                assert len(pivot_agent.pmt.nodes) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])