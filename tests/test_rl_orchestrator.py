"""Tests for the RLOrchestratorAgent."""
import unittest
from unittest.mock import MagicMock, patch
import numpy as np

from abbh.agents.orchestration.rl_orchestrator import RLOrchestratorAgent
from abbh.core.config import load_config
from abbh.core.storage.evidence_store import EvidenceStore

class TestRLOrchestratorAgent(unittest.TestCase):
    """Tests for the RLOrchestratorAgent."""

    def setUp(self):
        """Set up the test case."""
        self.config = load_config('config/default.yaml')
        evidence_store = EvidenceStore(self.config)
        self.agent = RLOrchestratorAgent(self.config, evidence_store)

    def test_initialization(self):
        """Test that the agent can be initialized."""
        self.assertIsInstance(self.agent, RLOrchestratorAgent)

    @patch('abbh.agents.orchestration.rl_orchestrator.RLOrchestratorAgent.learn_from_interaction')
    def test_run(self, mock_learn_from_interaction):
        """Test that the run method can be called."""
        self.agent.run("http://testphp.vulnweb.com/", mode="train")
        mock_learn_from_interaction.assert_called_once_with("http://testphp.vulnweb.com/")

if __name__ == '__main__':
    unittest.main()