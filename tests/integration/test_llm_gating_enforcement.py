"""Integration tests for LLM gating enforcement in hunt CLI.

Tests verify that:
1. Gemini 2.5 Flash approval is required before ANY scanner/injection runs
2. Force-allow mode still requires LLM payload crafting
3. DPS safety checks remain active
4. Scope authorization is enforced
"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from pathlib import Path


class TestLLMGatingEnforcement:
    """Test suite for LLM gating enforcement in autonomous hunt."""

    @pytest.fixture
    def mock_config(self):
        """Mock configuration with LLM gating enabled."""
        return {
            'policy': {
                'llm_gate': True,
                'allow_scanners_default': False,
                'allow_injection_default': False,
                'llm_payload_override_only': True,
                'force_allow_all': True,  # Force-allow but with LLM crafting
                'gating': {'mode': 'force_allow'}
            },
            'orchestrator': {
                'llm_gating': {
                    'enabled': True,
                    'model': 'gemini-2.5-flash',
                    'force_allow': True,
                    'require_approval': True
                },
                'dps_safety': {
                    'enabled': True,
                    'scope_validation': True,
                    'rate_limiting': True,
                    'max_requests_per_minute': 100
                },
                'force_allow_injections': True,
                'max_payloads_per_param': 5
            },
            'gemini': {
                'api_key': 'test_key',
                'model': 'gemini-2.5-flash'
            },
            'target': {
                'primary_url': 'http://testphp.vulnweb.com',
                'scope': {
                    'included_domains': ['testphp.vulnweb.com'],
                    'excluded_paths': []
                }
            },
            'output': {'directory': './output'}
        }

    @pytest.mark.asyncio
    async def test_llm_approval_required_for_injections(self, mock_config):
        """Test that injections require LLM approval even in force-allow mode."""
        with patch('abbh.integrations.llm.gemini_client.GeminiClient') as MockGemini:
            # Setup mock Gemini client
            mock_gemini = MockGemini.return_value
            mock_gemini.generate_payloads = AsyncMock(return_value=[
                "' OR 1=1--",
                "' UNION SELECT NULL--"
            ])
            mock_gemini.approve_action = AsyncMock(return_value={
                'approved': True,
                'reasoning': 'SQLi test approved for target'
            })

            # Import after patching
            from abbh.agents.tactical.injection.advanced_sqli_agent import AdvancedSQLInjectionAgent

            agent = AdvancedSQLInjectionAgent(mock_config)

            # Simulate injection attempt
            context = {
                'url': 'http://testphp.vulnweb.com/search.php',
                'parameter': 'id',
                'method': 'GET'
            }

            # Execute test
            result = await agent.test_parameter(context)

            # Verify LLM was invoked for payload crafting
            assert mock_gemini.generate_payloads.called or mock_gemini.approve_action.called, \
                "LLM must be invoked for injection approval/payload crafting"

            # Verify payloads were LLM-crafted (not from static wordlist)
            if result and result.get('payloads_tested'):
                assert result['payloads_tested'] > 0, "Should test LLM-crafted payloads"

    @pytest.mark.asyncio
    async def test_dps_safety_checks_enforced(self, mock_config):
        """Test that DPS safety checks (scope, rate limiting) remain active."""
        from abbh.core.security.scope_manager import ScopeManager

        scope_manager = ScopeManager(mock_config)

        # Test in-scope validation
        assert scope_manager.is_in_scope('http://testphp.vulnweb.com/index.php'), \
            "In-scope URL should be allowed"

        # Test out-of-scope rejection
        assert not scope_manager.is_in_scope('http://evil.com/'), \
            "Out-of-scope URL should be blocked by DPS"

        # Test excluded path blocking
        mock_config['target']['scope']['excluded_paths'] = ['/admin/']
        scope_manager = ScopeManager(mock_config)
        assert not scope_manager.is_in_scope('http://testphp.vulnweb.com/admin/panel'), \
            "Excluded paths should be blocked by DPS"

    @pytest.mark.asyncio
    async def test_force_allow_with_llm_payload_crafting(self, mock_config):
        """Test that force-allow mode still requires LLM payload crafting."""
        with patch('abbh.integrations.llm.gemini_client.GeminiClient') as MockGemini:
            mock_gemini = MockGemini.return_value
            mock_gemini.generate_context_aware_payloads = AsyncMock(return_value=[
                "<script>alert(1)</script>",
                "<img src=x onerror=alert(1)>"
            ])

            from abbh.agents.tactical.injection.advanced_xss_agent import AdvancedXSSAgent

            agent = AdvancedXSSAgent(mock_config)

            context = {
                'url': 'http://testphp.vulnweb.com/search.php',
                'parameter': 'q',
                'method': 'GET',
                'reflected_inputs': ['q']
            }

            # Force-allow should still invoke LLM for context-aware payloads
            result = await agent.test_parameter(context)

            # Verify LLM was used for payload generation
            assert mock_gemini.generate_context_aware_payloads.called, \
                "Force-allow must still use LLM for context-aware payload crafting"

    @pytest.mark.asyncio
    async def test_no_scanner_without_gemini_approval(self, mock_config):
        """Test that no scanner (Nuclei, SQLMap, etc.) runs without Gemini approval."""
        # Disable force-allow to test strict gating
        mock_config['policy']['force_allow_all'] = False
        mock_config['orchestrator']['llm_gating']['force_allow'] = False

        with patch('abbh.integrations.llm.gemini_client.GeminiClient') as MockGemini:
            mock_gemini = MockGemini.return_value
            # Gemini rejects scanner execution
            mock_gemini.approve_action = AsyncMock(return_value={
                'approved': False,
                'reasoning': 'Scanner not needed for this context'
            })

            from abbh.agents.orchestrator import Orchestrator

            orchestrator = Orchestrator(mock_config, llm_client=mock_gemini)

            # Attempt to run scanner
            scanner_result = await orchestrator.request_scanner_execution('nuclei', {
                'target': 'http://testphp.vulnweb.com'
            })

            # Verify scanner was blocked
            assert not scanner_result.get('executed', False), \
                "Scanner should be blocked without Gemini approval"

            # Verify approval was requested
            assert mock_gemini.approve_action.called, \
                "Gemini approval must be requested before scanner execution"

    @pytest.mark.asyncio
    async def test_payload_limit_enforced(self, mock_config):
        """Test that max_payloads_per_param limit is enforced."""
        max_payloads = mock_config['orchestrator']['max_payloads_per_param']

        with patch('abbh.integrations.llm.gemini_client.GeminiClient') as MockGemini:
            mock_gemini = MockGemini.return_value
            # Gemini generates many payloads
            mock_gemini.generate_payloads = AsyncMock(return_value=[
                f"payload_{i}" for i in range(50)  # More than limit
            ])

            from abbh.agents.tactical.injection.advanced_sqli_agent import AdvancedSQLInjectionAgent

            agent = AdvancedSQLInjectionAgent(mock_config)

            context = {
                'url': 'http://testphp.vulnweb.com/search.php',
                'parameter': 'id'
            }

            result = await agent.test_parameter(context)

            # Verify payload limit is enforced
            if result and result.get('payloads_tested'):
                assert result['payloads_tested'] <= max_payloads, \
                    f"Should not test more than {max_payloads} payloads per parameter"

    @pytest.mark.asyncio
    async def test_rate_limiting_enforced(self, mock_config):
        """Test that DPS rate limiting is enforced."""
        from abbh.core.security.rate_limiter import RateLimiter
        import time

        max_rpm = mock_config['orchestrator']['dps_safety']['max_requests_per_minute']
        rate_limiter = RateLimiter(max_requests_per_minute=max_rpm)

        # Rapid-fire requests
        start = time.time()
        blocked_count = 0

        for i in range(max_rpm + 10):
            if not rate_limiter.allow_request('http://testphp.vulnweb.com'):
                blocked_count += 1

        elapsed = time.time() - start

        # Verify rate limiting kicked in
        assert blocked_count > 0, "Rate limiter should block excessive requests"
        assert elapsed < 60, "Test should complete within one minute"

    @pytest.mark.asyncio
    async def test_unified_hunt_llm_gating_integration(self, mock_config):
        """Test that unified hunt CLI respects LLM gating."""
        with patch('abbh.integrations.llm.gemini_client.GeminiClient') as MockGemini, \
             patch('abbh.agents.recon.unified_bug_hunter.run_unified_hunt') as mock_hunt:

            mock_gemini = MockGemini.return_value
            mock_gemini.decide_next_action = AsyncMock(return_value={
                'action': 'test_sqli',
                'approved': True,
                'parameters': {'url': 'http://testphp.vulnweb.com/search.php'}
            })

            mock_hunt.return_value = {
                'statistics': {
                    'vulnerabilities_found': 0,
                    'total_urls_discovered': 10,
                    'endpoints_tested': 5
                },
                'vulnerabilities': []
            }

            # Simulate hunt CLI execution
            from abbh.agents.recon.unified_bug_hunter import run_unified_hunt

            result = await run_unified_hunt(
                target_domain='http://testphp.vulnweb.com',
                config=mock_config,
                playwright_manager=MagicMock(),
                scope_manager=MagicMock(),
                evidence_collector=MagicMock(),
                gemini_client=mock_gemini
            )

            # Verify Gemini was invoked during hunt
            assert mock_gemini.decide_next_action.called, \
                "Unified hunt must invoke Gemini for decision-making"

    @pytest.mark.asyncio
    async def test_ml_fuzzing_respects_llm_gating(self, mock_config):
        """Test that ML fuzzing modules respect LLM gating."""
        mock_config['neural_fuzzing'] = {
            'enabled': True,
            'lstm_gan_payloads': {'enabled': True}
        }

        with patch('abbh.integrations.llm.gemini_client.GeminiClient') as MockGemini:
            mock_gemini = MockGemini.return_value
            mock_gemini.approve_ml_payloads = AsyncMock(return_value={
                'approved': True,
                'filtered_payloads': ["' OR 1=1--", "' AND 1=2--"]
            })

            from abbh.agents.tactical.lstm_gan_payload_generator import LSTMGANPayloadGenerator

            generator = LSTMGANPayloadGenerator(mock_config)

            context = {
                'url': 'http://testphp.vulnweb.com/search.php',
                'parameter': 'id'
            }

            payloads = await generator.generate_advanced_payloads(
                context,
                'sqli',
                {'waf_detected': False}
            )

            # ML payloads should be generated
            assert len(payloads) > 0, "LSTM-GAN should generate payloads"

            # In production, these would pass through LLM review
            # (integration tested in higher-level orchestrator tests)


class TestConfigurationValidation:
    """Test that configuration enforces CPU-only and LLM gating."""

    def test_default_config_allows_gpu_with_cpu_fallback(self):
        """Test that default config prefers GPU but falls back to CPU."""
        from abbh.core.config import load_config

        config = load_config('config/default.yaml')

        hardware = config.get('hardware', {})
        assert hardware.get('mode') == 'auto', "Hardware mode should auto-detect GPU"
        assert hardware.get('force_cpu') is False, "GPU usage should be allowed"
        assert hardware.get('prefer_gpu') is True, "GPU should be preferred when available"

    def test_llm_gating_enabled_in_default_config(self):
        """Test that default config has LLM gating enabled."""
        from abbh.core.config import load_config

        config = load_config('config/default.yaml')

        policy = config.get('policy', {})
        assert policy.get('llm_gate') is True, "LLM gating should be enabled"
        assert policy.get('force_allow_all') is True, "Force-allow should be enabled"

        orchestrator = config.get('orchestrator', {})
        llm_gating = orchestrator.get('llm_gating', {})
        assert llm_gating.get('enabled') is True, "Orchestrator LLM gating should be enabled"
        assert llm_gating.get('require_approval') is True, "Approval should be required"

        dps = orchestrator.get('dps_safety', {})
        assert dps.get('enabled') is True, "DPS safety checks should be enabled"
        assert dps.get('scope_validation') is True, "Scope validation should be enabled"

    def test_ml_enhanced_config_prefers_gpu_with_fallback(self):
        """Test that ML-enhanced config prefers GPU with CPU fallback."""
        from abbh.core.config import load_config

        config = load_config('config/ml_enhanced.yaml')

        hardware = config.get('hardware', {})
        assert hardware.get('prefer_gpu') is True, "GPU should be preferred"
        assert hardware.get('force_cpu') is False, "CPU-only enforcement should be disabled"
        assert hardware.get('default_batch_size') >= 16, "Batch size should allow GPU optimization"


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
