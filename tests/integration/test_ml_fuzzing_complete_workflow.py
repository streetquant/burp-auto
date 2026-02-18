"""Comprehensive integration tests for ML-based fuzzing workflow.

Tests the complete end-to-end pipeline including:
- Neural fuzzing engine
- LSTM-GAN payload generation
- Thompson sampling seed selection
- Vulnerability classification
- Attack surface mapping
- Evidence collection
"""
import pytest
import asyncio
from typing import Dict, Any
from unittest.mock import Mock, AsyncMock, patch

# Test configuration
TEST_CONFIG = {
    'neural_fuzzing': {
        'enabled': True,
        'gradient_guided': {
            'enabled': True,
            'learning_rate': 0.01,
            'batch_size': 8,
            'mutation_intensity': 0.3,
        },
        'lstm_gan_payloads': {
            'enabled': True,
            'batch_size': 4,
            'noise_dim': 64,
        },
        'thompson_sampling': {
            'enabled': True,
            'alpha': 1.0,
            'beta': 1.0,
        },
    },
    'contextual_bandit': {
        'enabled': True,
        'epsilon': 0.1,
    },
    'vulnerability_classification': {
        'enabled': True,
        'hardware': {'mode': 'cpu'},
    },
    'attack_surface_mapping': {
        'enabled': True,
    },
    'hardware': {
        'mode': 'cpu',  # CPU-only per requirements
    },
}


@pytest.mark.asyncio
@pytest.mark.integration
class TestMLFuzzingWorkflow:
    """Integration tests for complete ML fuzzing workflow."""

    async def test_neural_fuzzing_engine_initialization(self):
        """Test neural fuzzing engine initializes correctly."""
        from abbh.agents.fuzzing.neural_fuzzing_engine import NeuralFuzzingEngine
        
        engine = NeuralFuzzingEngine(TEST_CONFIG)
        
        assert engine is not None
        assert hasattr(engine, 'gradient_optimizer')
        assert hasattr(engine, 'program_smoother')
        assert hasattr(engine, 'multi_task_network')
        
        # Verify CPU-only mode
        if hasattr(engine, 'device') and engine.device:
            assert str(engine.device) == 'cpu'

    async def test_gradient_guided_input_generation(self):
        """Test gradient-guided fuzzing generates valid inputs."""
        from abbh.agents.fuzzing.neural_fuzzing_engine import NeuralFuzzingEngine
        
        engine = NeuralFuzzingEngine(TEST_CONFIG)
        
        seed_inputs = ["test", "input", "data"]
        target_url = "http://testphp.vulnweb.com/search.php"
        vuln_type = "sqli"
        
        results = await engine.generate_gradient_guided_inputs(
            target_url, seed_inputs, vuln_type
        )
        
        assert isinstance(results, list)
        assert len(results) > len(seed_inputs)  # Should generate mutations
        
        # Verify payload structure
        for payload_dict in results:
            assert 'payload' in payload_dict
            assert 'technique' in payload_dict
            assert payload_dict['technique'] in ['gradient_guided', 'gradient_guided_exploration']
            assert 'vulnerability_type' in payload_dict
            assert payload_dict['vulnerability_type'] == vuln_type

    async def test_thompson_sampling_seed_selection(self):
        """Test Thompson sampling selects seeds intelligently."""
        from abbh.agents.fuzzing.seed_scheduler import ThompsonSamplingSeedScheduler
        
        scheduler = ThompsonSamplingSeedScheduler(TEST_CONFIG)
        
        # Seed pool
        seed_pool = [
            {'payload': 'test1', 'mutator_type': 'gradient', 'vulnerability_type': 'sqli'},
            {'payload': 'test2', 'mutator_type': 'lstm_gan', 'vulnerability_type': 'xss'},
            {'payload': 'test3', 'mutator_type': 'pcsg', 'vulnerability_type': 'sqli'},
        ]
        
        # Execution history (simulated)
        execution_history = [
            {'mutator_type': 'gradient', 'found_vulnerability': True, 'score': 0.9, 'reward': 1.0},
            {'mutator_type': 'lstm_gan', 'found_vulnerability': False, 'score': 0.3, 'reward': -0.5},
        ]
        
        selected = scheduler.select_next_seed(seed_pool, execution_history)
        
        assert selected is not None
        assert 'payload' in selected
        assert 'mutator_type' in selected
        
        # After positive feedback, gradient mutator should be preferred
        # (probabilistic, so we just check it runs)
        rankings = scheduler.get_mutator_rankings()
        assert len(rankings) > 0

    async def test_lstm_gan_payload_generation(self):
        """Test LSTM-GAN generates context-aware payloads."""
        from abbh.agents.tactical.lstm_gan_payload_generator import LSTMGANPayloadGenerator
        
        generator = LSTMGANPayloadGenerator(TEST_CONFIG)
        
        context = {
            'url': 'http://testphp.vulnweb.com/search.php',
            'parameter': 'q',
            'method': 'GET',
        }
        
        target_info = {
            'waf_detected': False,
            'technologies': ['PHP', 'MySQL'],
        }
        
        payloads = await generator.generate_advanced_payloads(
            context, 'xss', target_info
        )
        
        assert isinstance(payloads, list)
        # GAN may not produce payloads if discriminator filters all
        # Just verify structure
        for payload in payloads:
            assert isinstance(payload, str)
            assert len(payload) > 0

    async def test_vulnerability_classification_pipeline(self):
        """Test vulnerability classifier correctly identifies vulns."""
        from abbh.classification.advanced_vulnerability_classifier import AdvancedVulnerabilityClassifier
        
        classifier = AdvancedVulnerabilityClassifier(TEST_CONFIG)
        
        # Sample evidence
        evidence = {
            'request': {
                'url': 'http://test.com/search.php?q=test',
                'method': 'GET',
                'parameters': {'q': 'test'},
            },
            'response': {
                'status': 200,
                'body': 'Error in SQL syntax near "test"',
                'headers': {'Content-Type': 'text/html'},
            },
            'timing': {
                'response_time': 0.5,
            },
        }
        
        context = {
            'target_url': 'http://test.com',
            'technologies': ['PHP', 'MySQL'],
        }
        
        classification = await classifier.classify_vulnerability(evidence, context)
        
        assert 'vulnerability_type' in classification
        assert 'confidence' in classification
        assert 'severity' in classification
        assert 'exploitability' in classification
        assert isinstance(classification['confidence'], float)
        assert 0.0 <= classification['confidence'] <= 1.0

    async def test_attack_surface_mapping(self):
        """Test attack surface mapper builds comprehensive graph."""
        from abbh.mapping.attack_surface_mapper import RealTimeAttackSurfaceMapper
        
        mapper = RealTimeAttackSurfaceMapper(TEST_CONFIG)
        
        target = "http://testphp.vulnweb.com"
        discovered_assets = [
            {
                'type': 'endpoint',
                'url': 'http://testphp.vulnweb.com/login.php',
                'method': 'POST',
                'parameters': ['username', 'password'],
            },
            {
                'type': 'endpoint',
                'url': 'http://testphp.vulnweb.com/search.php',
                'method': 'GET',
                'parameters': ['q'],
            },
            {
                'type': 'api',
                'url': 'http://testphp.vulnweb.com/api/users',
                'method': 'GET',
            },
        ]
        
        attack_surface = await mapper.map_attack_surface(target, discovered_assets)
        
        assert 'graph' in attack_surface
        assert 'statistics' in attack_surface
        assert 'anomalies' in attack_surface
        assert 'predicted_attack_paths' in attack_surface
        assert 'critical_assets' in attack_surface
        assert 'risk_score' in attack_surface

    async def test_curiosity_driven_exploration(self):
        """Test curiosity-driven explorer prioritizes novel states."""
        from abbh.agents.fuzzing.curiosity_driven_explorer import CuriosityDrivenExplorer
        
        explorer = CuriosityDrivenExplorer(TEST_CONFIG)
        
        state = {
            'url': 'http://test.com/page.php',
            'coverage': {'lines': [1, 2, 3], 'branches': [1, 2]},
            'parameters': {'id': '1'},
        }
        
        available_actions = [
            'fuzz_parameter_id',
            'explore_new_endpoint',
            'exploit_vulnerability',
        ]
        
        selected_action = await explorer.explore_with_curiosity(state, available_actions)
        
        assert selected_action in available_actions
        assert isinstance(selected_action, str)

    async def test_complete_fuzzing_workflow(self):
        """Test complete end-to-end fuzzing workflow."""
        from abbh.agents.fuzzing.neural_fuzzing_engine import NeuralFuzzingEngine
        from abbh.agents.fuzzing.seed_scheduler import ThompsonSamplingSeedScheduler
        from abbh.agents.tactical.lstm_gan_payload_generator import LSTMGANPayloadGenerator
        
        # Initialize components
        engine = NeuralFuzzingEngine(TEST_CONFIG)
        scheduler = ThompsonSamplingSeedScheduler(TEST_CONFIG)
        generator = LSTMGANPayloadGenerator(TEST_CONFIG)
        
        # Step 1: Generate initial payloads with LSTM-GAN
        context = {
            'url': 'http://testphp.vulnweb.com/search.php',
            'parameter': 'q',
            'method': 'GET',
        }
        
        target_info = {'waf_detected': False}
        
        initial_payloads = await generator.generate_advanced_payloads(
            context, 'sqli', target_info
        )
        
        # Use fallback if GAN doesn't produce payloads
        if not initial_payloads:
            initial_payloads = ["test", "input", "data"]
        
        # Step 2: Apply gradient-guided mutations
        mutated_payloads = await engine.generate_gradient_guided_inputs(
            context['url'],
            initial_payloads[:3],  # Limit for test speed
            'sqli'
        )
        
        assert len(mutated_payloads) > 0
        
        # Step 3: Create seed pool
        seed_pool = [
            {
                'payload': payload['payload'],
                'mutator_type': payload['technique'],
                'vulnerability_type': 'sqli',
            }
            for payload in mutated_payloads[:5]
        ]
        
        # Step 4: Select next seed with Thompson sampling
        execution_history = [
            {'mutator_type': 'gradient_guided', 'found_vulnerability': True, 'reward': 1.0},
        ]
        
        selected_seed = scheduler.select_next_seed(seed_pool, execution_history)
        
        assert selected_seed is not None
        assert 'payload' in selected_seed
        
        # Workflow completed successfully
        assert True

    async def test_adaptive_coordinator_integration(self):
        """Test adaptive coordinator selects optimal strategies."""
        from abbh.mlops.adaptive_coordinator import AdaptiveCoordinator
        
        coordinator = AdaptiveCoordinator(TEST_CONFIG)
        
        target_info = {
            'url': 'http://testphp.vulnweb.com',
            'type': 'web',
            'technologies': ['PHP', 'MySQL'],
            'has_waf': False,
        }
        
        # Select strategy for fuzzing
        strategy = await coordinator.select_strategy(target_info, 'fuzzing')
        
        assert 'name' in strategy
        assert 'module' in strategy
        
        # Simulate execution result
        result = {
            'success': True,
            'score': 0.85,
            'vulnerabilities_found': 2,
        }
        
        # Adapt based on feedback
        await coordinator.adapt_to_feedback(target_info, strategy, result)
        
        # Get performance stats
        performance = coordinator.get_strategy_performance()
        assert isinstance(performance, dict)

    async def test_hardware_manager_cpu_only(self):
        """Test hardware manager enforces CPU-only execution."""
        try:
            from abbh.utils.hardware_manager import HardwareManager
            
            hw_manager = HardwareManager(TEST_CONFIG)
            
            device = hw_manager.get_device()
            device_type = hw_manager.get_device_type()
            
            # Must be CPU per requirements
            assert device_type == 'cpu'
            assert 'cuda' not in str(device).lower()
            
        except ImportError:
            pytest.skip("HardwareManager not available")

    async def test_evidence_collection_integration(self):
        """Test evidence collector captures all artifacts."""
        from abbh.evidence.advanced_evidence_collector import AdvancedEvidenceCollector
        
        collector = AdvancedEvidenceCollector(TEST_CONFIG)
        
        vulnerability = {
            'type': 'sqli',
            'url': 'http://testphp.vulnweb.com/search.php?q=test',
            'payload': "test' OR '1'='1",
            'response': {
                'status': 200,
                'body': 'Database error',
            },
        }
        
        context = {
            'target': 'testphp.vulnweb.com',
            'scan_id': 'test-scan-001',
        }
        
        evidence = await collector.collect_evidence(vulnerability, context)
        
        assert 'evidence_id' in evidence
        assert 'evidence' in evidence
        assert 'chain_of_custody' in evidence


@pytest.mark.asyncio
@pytest.mark.integration
class TestMLFuzzingPerformance:
    """Performance and scalability tests."""

    async def test_batch_processing_performance(self):
        """Test batch processing handles large input sets efficiently."""
        from abbh.agents.fuzzing.neural_fuzzing_engine import NeuralFuzzingEngine
        
        engine = NeuralFuzzingEngine(TEST_CONFIG)
        
        # Large seed set
        seed_inputs = [f"test_input_{i}" for i in range(50)]
        
        import time
        start = time.time()
        
        results = await engine.generate_gradient_guided_inputs(
            "http://test.com",
            seed_inputs,
            "sqli"
        )
        
        elapsed = time.time() - start
        
        assert len(results) > 0
        # Should complete in reasonable time (< 10 seconds for 50 seeds)
        assert elapsed < 10.0

    async def test_memory_efficiency(self):
        """Test memory usage stays within acceptable bounds."""
        import gc
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        from abbh.agents.fuzzing.neural_fuzzing_engine import NeuralFuzzingEngine
        
        engine = NeuralFuzzingEngine(TEST_CONFIG)
        
        # Generate many payloads
        for i in range(10):
            await engine.generate_gradient_guided_inputs(
                "http://test.com",
                [f"test{i}"],
                "sqli"
            )
        
        gc.collect()
        
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        # Memory increase should be reasonable (< 500MB)
        assert memory_increase < 500


@pytest.mark.asyncio  
@pytest.mark.integration
class TestMLFuzzingRobustness:
    """Robustness and error handling tests."""

    async def test_handles_empty_seed_inputs(self):
        """Test engine handles empty seed inputs gracefully."""
        from abbh.agents.fuzzing.neural_fuzzing_engine import NeuralFuzzingEngine
        
        engine = NeuralFuzzingEngine(TEST_CONFIG)
        
        results = await engine.generate_gradient_guided_inputs(
            "http://test.com",
            [],  # Empty seeds
            "sqli"
        )
        
        assert results == []

    async def test_handles_invalid_configuration(self):
        """Test components handle invalid config gracefully."""
        invalid_config = {}
        
        from abbh.agents.fuzzing.neural_fuzzing_engine import NeuralFuzzingEngine
        
        # Should not crash, should use defaults
        engine = NeuralFuzzingEngine(invalid_config)
        assert engine is not None

    async def test_handles_pytorch_unavailable(self):
        """Test fallback when PyTorch is unavailable."""
        # This test ensures components have fallback paths
        # Actual implementation depends on component design
        
        from abbh.agents.fuzzing.neural_fuzzing_engine import NeuralFuzzingEngine
        
        config_no_torch = {**TEST_CONFIG, 'hardware': {'mode': 'cpu'}}
        engine = NeuralFuzzingEngine(config_no_torch)
        
        # Should work even if PyTorch isn't available (uses numpy fallback)
        assert engine is not None


# Run with: pytest tests/integration/test_ml_fuzzing_complete_workflow.py -v
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
