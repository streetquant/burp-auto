import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from pathlib import Path
import json

from abbh.core.config import load_config
from abbh.exploits.chain_executor import ChainExecutor
from abbh.exploits.chain_planner import ChainPlanner
from abbh.learning.rag_system import RAGSystem
from abbh.utils.payload_manager import PayloadManager
from abbh.analyzers.cognitive_threat_analyzer import CognitiveThreatAnalyzer
from abbh.core.storage.evidence_store import EvidenceStore

@pytest.fixture
def config():
    config = load_config('config/default.yaml')
    config.data['output']['directory'] = str(Path.cwd() / 'tests' / 'temp_output')
    config.data['orchestrator']['router']['weights'] = {'cta': 0.5, 'als': 0.3, 'llm': 0.2}
    return config

@pytest.fixture
def mock_evidence():
    return Mock(spec=EvidenceStore)

@pytest.fixture
def mock_rag():
    rag = Mock(spec=RAGSystem)
    rag.retrieve_and_augment.return_value = 'SQLi in login form'
    return rag

@pytest.fixture
def mock_payload_manager():
    pm = Mock(spec=PayloadManager)
    pm.get_ranked_payloads.return_value = [
        {'payload': "' OR 1=1--", 'rank': 0.9, 'type': 'sqli'},
        {'payload': "'; DROP TABLE users--", 'rank': 0.7, 'type': 'sqli'}
    ]
    return pm

@pytest.mark.asyncio
async def test_chain_planning_with_rag_refinement(config, mock_evidence, mock_rag, mock_payload_manager):
    """Test ChainPlanner integrates RAG refinement and ranked payloads for SQLi hypothesis."""
    with patch('abbh.utils.payload_manager.PayloadManager', return_value=mock_payload_manager):
        with patch('abbh.learning.rag_system.RAGSystem', return_value=mock_rag):
            planner = ChainPlanner(config, mock_evidence)
            
            # Mock initial hypothesis from CTA
            cta = Mock(spec=CognitiveThreatAnalyzer)
            cta.generate_hypotheses.return_value = [{'hypothesis': 'Potential SQLi in user input', 'confidence': 0.6}]
            
            # Plan chain
            actions = await planner.plan(hypotheses=cta.generate_hypotheses.return_value)
            
            assert len(actions) >= 1
            assert 'SQLi' in str(actions[0])  # Chain includes SQLi action
            mock_rag.retrieve_and_augment.assert_called_once()
            mock_payload_manager.get_ranked_payloads.assert_called_once_with('sqli', refined_hypothesis=mock_rag.retrieve_and_augment.return_value)

@pytest.mark.asyncio
async def test_chain_execution_with_ranked_payloads(config, mock_evidence, mock_payload_manager):
    """Test ChainExecutor uses ranked payloads from library in SQLi chain execution."""
    with patch('abbh.utils.payload_manager.PayloadManager', return_value=mock_payload_manager):
        executor = ChainExecutor(config, mock_evidence)
        
        # Mock planned actions including SQLi
        actions = [
            {'type': 'inject', 'target': 'http://test.com/login', 'payload_type': 'sqli', 'method': 'POST'}
        ]
        
        result = await executor.execute(actions)
        
        assert result['executed'] == 1
        assert 'sqli' in result['executed_tools']
        mock_payload_manager.get_ranked_payloads.assert_called_once_with('sqli')
        # Verify top-ranked payload used
        assert "' OR 1=1--" in str(result['details'])