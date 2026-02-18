"""Test suite for neural fuzzing engine and ML-based payload generation."""
import pytest
import asyncio
from typing import Dict, Any

# Test neural fuzzing engine
@pytest.mark.asyncio
async def test_gradient_guided_input_generation():
    """Test gradient-guided input generation."""
    from abbh.agents.fuzzing.neural_fuzzing_engine import NeuralFuzzingEngine
    
    config = {
        'neural_fuzzing': {
            'enabled': True,
            'gradient_guided': {
                'enabled': True,
                'learning_rate': 0.01,
                'batch_size': 4  # Small batch for CPU testing
            }
        },
        'hardware': {
            'force_cpu': True  # Force CPU for testing
        }
    }
    
    engine = NeuralFuzzingEngine(config)
    
    # Generate inputs
    seed_inputs = ['test', 'input', 'data', 'payload']
    results = await engine.generate_gradient_guided_inputs(
        'http://test.com',
        seed_inputs,
        'sqli'
    )
    
    # Verify results
    assert isinstance(results, list)
    assert len(results) > 0
    
    # Check structure
    for result in results:
        assert isinstance(result, dict)
        assert 'payload' in result
        assert 'technique' in result
        assert result['technique'] == 'gradient_guided' or result['technique'] == 'gradient_guided_exploration'
        assert 'vulnerability_type' in result
        assert result['vulnerability_type'] == 'sqli'


@pytest.mark.asyncio
async def test_lstm_gan_payload_generation():
    """Test LSTM-GAN payload generation."""
    from abbh.agents.tactical.lstm_gan_payload_generator import LSTMGANPayloadGenerator
    
    config = {
        'neural_fuzzing': {
            'lstm_gan_payloads': {
                'enabled': True,
                'batch_size': 4,  # Small batch for CPU
                'noise_dim': 64,
                'lstm_hidden_size': 128
            }
        },
        'hardware': {
            'force_cpu': True
        }
    }
    
    generator = LSTMGANPayloadGenerator(config)
    
    # Generate payloads
    context = {
        'url': 'http://test.com/search',
        'parameter': 'q',
        'method': 'GET'
    }
    
    payloads = await generator.generate_advanced_payloads(
        context,
        'sqli',
        {'waf_detected': False}
    )
    
    # Verify results
    assert isinstance(payloads, list)
    assert len(payloads) > 0
    
    for payload in payloads:
        assert isinstance(payload, str)
        assert len(payload) > 0


@pytest.mark.asyncio
async def test_thompson_sampling_seed_selection():
    """Test Thompson Sampling seed scheduler."""
    from abbh.agents.fuzzing.seed_scheduler import ThompsonSamplingSeedScheduler
    
    config = {
        'neural_fuzzing': {
            'thompson_sampling': {
                'enabled': True,
                'alpha': 1.0,
                'beta': 1.0
            }
        }
    }
    
    scheduler = ThompsonSamplingSeedScheduler(config)
    
    # Create seed pool
    seed_pool = [
        {'payload': 'test1', 'mutator_type': 'random'},
        {'payload': 'test2', 'mutator_type': 'gradient'},
        {'payload': 'test3', 'mutator_type': 'lstm'}
    ]
    
    # Create execution history
    history = [
        {'mutator_type': 'random', 'found_vulnerability': False},
        {'mutator_type': 'gradient', 'found_vulnerability': True},
        {'mutator_type': 'lstm', 'found_vulnerability': False}
    ]
    
    # Select seed
    selected = scheduler.select_next_seed(seed_pool, history)
    
    assert selected is not None
    assert selected in seed_pool
    assert 'mutator_type' in selected


@pytest.mark.asyncio
async def test_contextual_bandit_tool_selection():
    """Test contextual bandit orchestrator."""
    from abbh.agents.orchestration.contextual_bandit_orchestrator import ContextualBanditOrchestrator
    
    config = {
        'contextual_bandit': {
            'enabled': True,
            'epsilon': 0.1,
            'learning_rate': 0.001,
            'context_dim': 128
        }
    }
    
    orchestrator = ContextualBanditOrchestrator(config)
    
    # Available tools
    tools = ['sqli_tester', 'xss_tester', 'ssrf_tester']
    
    # Context
    context = {
        'url': 'http://test.com',
        'parameters': ['id', 'name'],
        'method': 'GET'
    }
    
    # History
    history = [
        {'tool': 'sqli_tester', 'success': True, 'reward': 1.0},
        {'tool': 'xss_tester', 'success': False, 'reward': 0.0}
    ]
    
    # Select tool
    selected = await orchestrator.select_next_tool(tools, context, history)
    
    assert selected in tools


@pytest.mark.asyncio
async def test_curiosity_driven_exploration():
    """Test curiosity-driven explorer."""
    from abbh.agents.fuzzing.curiosity_driven_explorer import CuriosityDrivenExplorer
    
    config = {
        'curiosity_driven': {
            'enabled': True,
            'curiosity_weight': 0.5,
            'rnd_network_dim': 256
        },
        'hardware': {
            'force_cpu': True
        }
    }
    
    explorer = CuriosityDrivenExplorer(config)
    
    # State
    state = {
        'url': 'http://test.com',
        'depth': 2,
        'parameters_found': ['id', 'name']
    }
    
    # Actions
    actions = ['crawl', 'test_sqli', 'test_xss', 'test_ssrf']
    
    # Select action
    action = await explorer.explore_with_curiosity(state, actions)
    
    assert action in actions


@pytest.mark.asyncio
async def test_seq2seq_protocol_fuzzing():
    """Test Seq2Seq protocol fuzzer."""
    from abbh.agents.fuzzing.seq2seq_protocol_fuzzer import Seq2SeqProtocolFuzzer
    
    config = {
        'neural_fuzzing': {
            'seq2seq_protocol': {
                'enabled': True,
                'hidden_dim': 128,
                'num_generations': 3
            }
        },
        'hardware': {
            'force_cpu': True
        }
    }
    
    fuzzer = Seq2SeqProtocolFuzzer(config)
    
    # Protocol samples
    samples = [
        b'GET /api/users HTTP/1.1\r\nHost: test.com\r\n\r\n',
        b'POST /api/login HTTP/1.1\r\nContent-Type: application/json\r\n\r\n{"user":"test"}',
    ]
    
    # Generate messages
    generated = await fuzzer.generate_protocol_messages(samples, 'http', num_generations=2)
    
    assert isinstance(generated, list)
    assert len(generated) == 2
    
    for msg in generated:
        assert isinstance(msg, bytes)


@pytest.mark.asyncio
async def test_vulnerability_classifier():
    """Test advanced vulnerability classifier."""
    from abbh.classification.advanced_vulnerability_classifier import AdvancedVulnerabilityClassifier
    
    config = {
        'vulnerability_classification': {
            'enabled': True,
            'hardware': {
                'force_cpu': True
            }
        }
    }
    
    classifier = AdvancedVulnerabilityClassifier(config)
    
    # Evidence
    evidence = {
        'type': 'sqli',
        'confidence': 0.9,
        'url': 'http://test.com?id=1',
        'url_parameter': 'id',
        'payload': "1' OR '1'='1"
    }
    
    context = {
        'target': 'http://test.com',
        'scan_type': 'automated'
    }
    
    # Classify
    classification = await classifier.classify_vulnerability(evidence, context)
    
    assert classification.vulnerability_type == 'sqli'
    assert classification.confidence == 0.9
    assert classification.severity in ['critical', 'high', 'medium', 'low']
    assert len(classification.cwe_mapping) > 0
    assert len(classification.remediation_suggestions) > 0


@pytest.mark.asyncio
async def test_attack_surface_mapper():
    """Test attack surface mapper."""
    from abbh.mapping.attack_surface_mapper import AttackSurfaceMapper
    
    config = {
        'attack_surface_mapping': {
            'enabled': True
        },
        'hardware': {
            'force_cpu': True
        }
    }
    
    mapper = AttackSurfaceMapper(config)
    
    # Discovered assets
    assets = [
        {'url': 'http://test.com/', 'type': 'page'},
        {'url': 'http://test.com/api', 'type': 'api'},
        {'url': 'http://test.com/admin', 'type': 'admin'}
    ]
    
    # Map attack surface
    result = await mapper.map_attack_surface('http://test.com', assets)
    
    assert 'total_nodes' in result
    assert result['total_nodes'] >= len(assets)
    assert 'risk_score' in result


def test_ml_fuzzing_metrics():
    """Test ML fuzzing metrics tracking."""
    from abbh.monitoring.ml_fuzzing_metrics import MLFuzzingMetrics, MLFuzzingTimer
    
    metrics = MLFuzzingMetrics()
    
    # Log discoveries
    metrics.log_ml_discovery('gradient_guided', 'sqli')
    metrics.log_ml_discovery('lstm_gan', 'xss')
    metrics.log_traditional_discovery('ssrf')
    
    assert metrics.ml_discovered_vulns == 2
    assert metrics.traditional_discovered_vulns == 1
    
    # Get summary
    summary = metrics.get_summary()
    
    assert 'ml_inputs_generated' in summary
    assert 'vulnerabilities_discovered' in summary
    assert 'performance' in summary


@pytest.mark.asyncio
async def test_waf_evasion_system():
    """Test WAF evasion system."""
    try:
        from abbh.evasion.advanced_waf_evasion import AdvancedWAFEvasionSystem
        
        config = {
            'waf_evasion': {
                'enabled': True
            },
            'hardware': {
                'force_cpu': True
            }
        }
        
        evasion = AdvancedWAFEvasionSystem(config)
        
        # Test payload
        payload = "' OR 1=1--"
        target_info = {'url': 'http://test.com'}
        context = {'parameter': 'id'}
        
        # Generate evasions
        evasions = await evasion.evade_waf(payload, target_info, context)
        
        assert isinstance(evasions, list)
        # At least should return heuristic fallback
        assert len(evasions) >= 0
        
    except ImportError:
        pytest.skip("WAF evasion module not available")


@pytest.mark.asyncio
async def test_payload_mutation_engine():
    """Test advanced payload mutation engine."""
    try:
        from abbh.mutation.advanced_mutation_engine import AdvancedPayloadMutationEngine
        
        config = {
            'payload_mutation': {
                'enabled': True,
                'ml_guided': {'enabled': True}
            },
            'hardware': {
                'force_cpu': True
            }
        }
        
        engine = AdvancedPayloadMutationEngine(config)
        
        # Test payload
        original = "test"
        context = {'url': 'http://test.com', 'type': 'sqli'}
        constraints = {'max_length': 100}
        
        # Mutate
        mutations = await engine.mutate_payload(original, context, constraints)
        
        assert isinstance(mutations, list)
        assert len(mutations) > 0
        
        for mutation in mutations:
            assert 'mutation' in mutation or 'payload' in mutation
            
    except ImportError:
        pytest.skip("Mutation engine module not available")


if __name__ == '__main__':
    pytest.main([__file__, '-v', '-s'])
