import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from pathlib import Path

from abbh.core.config import load_config
from abbh.core.security.stealth_engine import StealthEngine
from abbh.core.security.rate_limiter import AdaptiveRateLimiter
from abbh.agents.graph.graph_orchestrator import GraphOrchestrator
from abbh.core.storage.evidence_store import EvidenceStore

@pytest.fixture
def config():
    config = load_config('config/default.yaml')
    config.data['performance']['max_concurrent'] = 5
    config.data['stealth']['enabled'] = True
    config.data['security']['rate_limit'] = {'requests_per_minute': 60}
    config.data['output']['directory'] = str(Path.cwd() / 'tests' / 'temp_output')
    return config

@pytest.fixture
def mock_evidence():
    return Mock(spec=EvidenceStore)

@pytest.mark.asyncio
async def test_stealth_engine_in_parallel_execution(config, mock_evidence):
    """Test StealthEngine integration in GraphOrchestrator for parallel tool execution with rate limiting."""
    with patch('abbh.core.security.rate_limiter.AdaptiveRateLimiter') as mock_rl:
        mock_rl_instance = Mock()
        mock_rl.return_value = mock_rl_instance
        mock_rl_instance.throttle = AsyncMock()

        orchestrator = GraphOrchestrator(config)
        orchestrator.evidence = mock_evidence
        orchestrator.rate_limiter = mock_rl_instance

        # Mock state for parallel tools
        state = {'next_tools': ['recon', 'fingerprint', 'crawl'], 'findings_count': 0}

        # Simulate parallel execution
        with patch.object(orchestrator, '_run_parallel_tools') as mock_parallel:
            mock_parallel.return_value = state
            result = await orchestrator._run_parallel_tools(['recon', 'fingerprint'], state)

        # Verify rate limiter throttled for each parallel tool
        assert mock_rl_instance.throttle.call_count >= 2  # At least once per tool

        # Verify stealth toggles applied (e.g., user-agent rotation, delays)
        stealth = StealthEngine(config)
        assert stealth.enabled is True
        assert config.data['stealth']['enabled'] is True

        # Test aggressive mode disables stealth
        config.data['orchestrator']['aggressive_tools_allowed'] = True
        aggressive_orch = GraphOrchestrator(config)
        assert aggressive_orch._aggressive_allowed() is True
        # In aggressive mode, stealth should be bypassed
        with patch('abbh.core.security.stealth_engine.StealthEngine') as mock_stealth:
            aggressive_orch.run()
            mock_stealth.assert_not_called()  # No stealth if aggressive

@pytest.mark.asyncio
async def test_rate_limiter_with_toggles(config, mock_evidence):
    """Test rate limiter respects force-allow toggles in parallel stealth execution."""
    config.data['policy']['force_allow_all'] = True

    with patch('abbh.core.security.rate_limiter.AdaptiveRateLimiter') as mock_rl:
        mock_rl_instance = Mock()
        mock_rl.return_value = mock_rl_instance
        mock_rl_instance.throttle = AsyncMock(side_effect=asyncio.sleep(0.1))  # Simulate delay

        orchestrator = GraphOrchestrator(config)
        orchestrator.evidence = mock_evidence
        orchestrator.rate_limiter = mock_rl_instance

        # With force-allow, limiter should not throttle aggressively
        state = {'next_tools': ['sqli', 'xss']}
        with patch.object(orchestrator, '_run_parallel_tools') as mock_parallel:
            mock_parallel.return_value = state
            result = await orchestrator._run_parallel_tools(['sqli', 'xss'], state)

        # Throttle called but with minimal delay due to toggle
        assert mock_rl_instance.throttle.call_count == 2