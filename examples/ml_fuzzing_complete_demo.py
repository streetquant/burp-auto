#!/usr/bin/env python3
"""Complete ML-Based Fuzzing Demo

Demonstrates all ML fuzzing capabilities integrated into ABBH:
- Gradient-guided fuzzing
- LSTM-GAN payload generation
- Thompson sampling seed selection
- Vulnerability classification
- Attack surface mapping
- Curiosity-driven exploration
- Evidence collection

Run with: python examples/ml_fuzzing_complete_demo.py
"""
import asyncio
import logging
from typing import Dict, Any, List

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Demo configuration
DEMO_CONFIG = {
    'neural_fuzzing': {
        'enabled': True,
        'gradient_guided': {
            'enabled': True,
            'learning_rate': 0.01,
            'smoothing_factor': 0.5,
            'mutation_intensity': 0.35,
            'batch_size': 16,
        },
        'lstm_gan_payloads': {
            'enabled': True,
            'generator_layers': 3,
            'discriminator_layers': 2,
            'lstm_hidden_size': 128,
            'noise_dim': 64,
            'batch_size': 8,
        },
        'thompson_sampling': {
            'enabled': True,
            'alpha': 1.0,
            'beta': 1.0,
        },
        'seq2seq_protocol': {
            'enabled': True,
            'encoder_layers': 3,
            'decoder_layers': 3,
            'hidden_dim': 128,
        },
        'char_rnn': {
            'enabled': True,
            'lstm_layers': 3,
            'temperature': 0.8,
        },
    },
    'contextual_bandit': {
        'enabled': True,
        'epsilon': 0.1,
        'learning_rate': 0.001,
    },
    'vulnerability_classification': {
        'enabled': True,
        'hardware': {'mode': 'cpu'},
    },
    'attack_surface_mapping': {
        'enabled': True,
    },
    'curiosity_driven': {
        'enabled': True,
        'curiosity_weight': 0.5,
    },
    'hardware': {
        'mode': 'cpu',  # CPU-only per requirements
    },
}


async def demo_gradient_guided_fuzzing():
    """Demonstrate gradient-guided fuzzing."""
    logger.info("=" * 60)
    logger.info("DEMO 1: Gradient-Guided Fuzzing")
    logger.info("=" * 60)
    
    from abbh.agents.fuzzing.neural_fuzzing_engine import NeuralFuzzingEngine
    
    engine = NeuralFuzzingEngine(DEMO_CONFIG)
    
    # Sample seed inputs
    seed_inputs = [
        "test",
        "admin' OR '1'='1",
        "<script>alert(1)</script>",
    ]
    
    target_url = "http://testphp.vulnweb.com/search.php"
    
    logger.info(f"Target URL: {target_url}")
    logger.info(f"Seed inputs: {seed_inputs}")
    
    # Generate gradient-guided mutations
    results = await engine.generate_gradient_guided_inputs(
        target_url,
        seed_inputs,
        "sqli"
    )
    
    logger.info(f"Generated {len(results)} mutated inputs")
    
    # Show sample results
    for i, payload_dict in enumerate(results[:5], 1):
        logger.info(f"  {i}. {payload_dict['payload'][:50]}...")
        logger.info(f"     Technique: {payload_dict['technique']}")
        logger.info(f"     Score: {payload_dict.get('mutation_score', 0.0):.3f}")
    
    return results


async def demo_lstm_gan_payloads():
    """Demonstrate LSTM-GAN payload generation."""
    logger.info("\n" + "=" * 60)
    logger.info("DEMO 2: LSTM-GAN Payload Generation")
    logger.info("=" * 60)
    
    from abbh.agents.tactical.lstm_gan_payload_generator import LSTMGANPayloadGenerator
    
    generator = LSTMGANPayloadGenerator(DEMO_CONFIG)
    
    context = {
        'url': 'http://testphp.vulnweb.com/search.php',
        'parameter': 'q',
        'method': 'GET',
    }
    
    target_info = {
        'waf_detected': False,
        'technologies': ['PHP', 'MySQL'],
    }
    
    logger.info(f"Context: {context['url']}")
    logger.info(f"Vulnerability type: XSS")
    
    # Generate payloads
    payloads = await generator.generate_advanced_payloads(
        context,
        'xss',
        target_info
    )
    
    if payloads:
        logger.info(f"Generated {len(payloads)} GAN payloads")
        for i, payload in enumerate(payloads[:5], 1):
            logger.info(f"  {i}. {payload[:60]}...")
    else:
        logger.info("GAN generated no payloads (discriminator filtered all)")
        logger.info("This is normal - the discriminator is selective")
    
    return payloads


async def demo_thompson_sampling():
    """Demonstrate Thompson sampling seed selection."""
    logger.info("\n" + "=" * 60)
    logger.info("DEMO 3: Thompson Sampling Seed Selection")
    logger.info("=" * 60)
    
    from abbh.agents.fuzzing.seed_scheduler import ThompsonSamplingSeedScheduler
    
    scheduler = ThompsonSamplingSeedScheduler(DEMO_CONFIG)
    
    # Seed pool
    seed_pool = [
        {'payload': 'test1', 'mutator_type': 'gradient', 'vulnerability_type': 'sqli'},
        {'payload': 'test2', 'mutator_type': 'lstm_gan', 'vulnerability_type': 'xss'},
        {'payload': 'test3', 'mutator_type': 'pcsg', 'vulnerability_type': 'sqli'},
        {'payload': 'test4', 'mutator_type': 'char_rnn', 'vulnerability_type': 'xxe'},
    ]
    
    # Simulated execution history
    execution_history = [
        {'mutator_type': 'gradient', 'found_vulnerability': True, 'score': 0.9, 'reward': 1.0},
        {'mutator_type': 'gradient', 'found_vulnerability': True, 'score': 0.85, 'reward': 1.0},
        {'mutator_type': 'lstm_gan', 'found_vulnerability': False, 'score': 0.3, 'reward': -0.5},
        {'mutator_type': 'pcsg', 'found_vulnerability': True, 'score': 0.7, 'reward': 0.8},
    ]
    
    logger.info(f"Seed pool size: {len(seed_pool)}")
    logger.info(f"Execution history: {len(execution_history)} runs")
    
    # Select seeds multiple times to show distribution
    selections = []
    for i in range(10):
        selected = scheduler.select_next_seed(seed_pool, execution_history)
        if selected:
            selections.append(selected['mutator_type'])
    
    logger.info(f"\nSelected mutators (10 iterations):")
    from collections import Counter
    counts = Counter(selections)
    for mutator, count in counts.most_common():
        logger.info(f"  {mutator}: {count} times")
    
    # Show mutator rankings
    rankings = scheduler.get_mutator_rankings()
    logger.info(f"\nMutator rankings:")
    for mutator, success_rate, avg_reward in rankings:
        logger.info(f"  {mutator}: success_rate={success_rate:.2f}, avg_reward={avg_reward:.2f}")
    
    return scheduler


async def demo_vulnerability_classification():
    """Demonstrate vulnerability classification."""
    logger.info("\n" + "=" * 60)
    logger.info("DEMO 4: Vulnerability Classification")
    logger.info("=" * 60)
    
    from abbh.classification.advanced_vulnerability_classifier import AdvancedVulnerabilityClassifier
    
    classifier = AdvancedVulnerabilityClassifier(DEMO_CONFIG)
    
    # Sample evidence
    evidence = {
        'request': {
            'url': 'http://testphp.vulnweb.com/search.php?q=test',
            'method': 'GET',
            'parameters': {'q': "test' OR '1'='1"},
        },
        'response': {
            'status': 200,
            'body': 'You have an error in your SQL syntax near "1=1"',
            'headers': {'Content-Type': 'text/html'},
        },
        'timing': {
            'response_time': 0.5,
        },
    }
    
    context = {
        'target_url': 'http://testphp.vulnweb.com',
        'technologies': ['PHP', 'MySQL'],
    }
    
    logger.info(f"Classifying evidence from {evidence['request']['url']}")
    
    # Classify
    classification = await classifier.classify_vulnerability(evidence, context)
    
    logger.info(f"\nClassification Results:")
    logger.info(f"  Type: {classification['vulnerability_type']}")
    logger.info(f"  Confidence: {classification['confidence']:.2%}")
    logger.info(f"  Severity: {classification['severity']}")
    logger.info(f"  Exploitability: {classification['exploitability']}")
    
    if 'cwe_mapping' in classification:
        logger.info(f"  CWE: {classification['cwe_mapping']}")
    
    return classification


async def demo_attack_surface_mapping():
    """Demonstrate attack surface mapping."""
    logger.info("\n" + "=" * 60)
    logger.info("DEMO 5: Attack Surface Mapping")
    logger.info("=" * 60)
    
    from abbh.mapping.attack_surface_mapper import RealTimeAttackSurfaceMapper
    
    mapper = RealTimeAttackSurfaceMapper(DEMO_CONFIG)
    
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
        {
            'type': 'endpoint',
            'url': 'http://testphp.vulnweb.com/admin/index.php',
            'method': 'GET',
            'parameters': [],
        },
    ]
    
    logger.info(f"Target: {target}")
    logger.info(f"Discovered assets: {len(discovered_assets)}")
    
    # Build attack surface
    attack_surface = await mapper.map_attack_surface(target, discovered_assets)
    
    logger.info(f"\nAttack Surface Analysis:")
    logger.info(f"  Total nodes: {attack_surface['statistics'].get('total_nodes', 0)}")
    logger.info(f"  Total edges: {attack_surface['statistics'].get('total_edges', 0)}")
    logger.info(f"  Anomalies detected: {len(attack_surface['anomalies'])}")
    logger.info(f"  Critical assets: {len(attack_surface['critical_assets'])}")
    logger.info(f"  Risk score: {attack_surface['risk_score']:.2f}")
    
    if attack_surface['predicted_attack_paths']:
        logger.info(f"\nTop Attack Paths:")
        for i, path in enumerate(attack_surface['predicted_attack_paths'][:3], 1):
            logger.info(f"  {i}. Likelihood: {path['likelihood']:.2%}")
            logger.info(f"     Complexity: {path['complexity']}")
    
    return attack_surface


async def demo_curiosity_exploration():
    """Demonstrate curiosity-driven exploration."""
    logger.info("\n" + "=" * 60)
    logger.info("DEMO 6: Curiosity-Driven Exploration")
    logger.info("=" * 60)
    
    from abbh.agents.fuzzing.curiosity_driven_explorer import CuriosityDrivenExplorer
    
    explorer = CuriosityDrivenExplorer(DEMO_CONFIG)
    
    # Sample states
    states = [
        {
            'url': 'http://test.com/page1.php',
            'coverage': {'lines': [1, 2, 3], 'branches': [1]},
        },
        {
            'url': 'http://test.com/page2.php',
            'coverage': {'lines': [10, 11, 12], 'branches': [5, 6]},
        },
        {
            'url': 'http://test.com/admin/secret.php',
            'coverage': {'lines': [100, 101, 102, 103], 'branches': [20, 21, 22]},
        },
    ]
    
    available_actions = [
        'fuzz_parameter',
        'explore_new_endpoint',
        'exploit_vulnerability',
    ]
    
    logger.info(f"Testing {len(states)} states")
    logger.info(f"Available actions: {available_actions}")
    
    # Explore each state
    for i, state in enumerate(states, 1):
        selected_action = await explorer.explore_with_curiosity(
            state,
            available_actions
        )
        
        logger.info(f"\nState {i}: {state['url']}")
        logger.info(f"  Coverage: {len(state['coverage']['lines'])} lines, "
                   f"{len(state['coverage']['branches'])} branches")
        logger.info(f"  Selected action: {selected_action}")
    
    return explorer


async def demo_adaptive_coordinator():
    """Demonstrate adaptive coordinator for strategy selection."""
    logger.info("\n" + "=" * 60)
    logger.info("DEMO 7: Adaptive Strategy Coordination")
    logger.info("=" * 60)
    
    from abbh.mlops.adaptive_coordinator import AdaptiveCoordinator
    
    coordinator = AdaptiveCoordinator(DEMO_CONFIG)
    
    target_info = {
        'url': 'http://testphp.vulnweb.com',
        'type': 'web',
        'technologies': ['PHP', 'MySQL'],
        'has_waf': False,
        'complexity_score': 0.6,
    }
    
    logger.info(f"Target: {target_info['url']}")
    logger.info(f"Technologies: {target_info['technologies']}")
    
    # Select strategies for different tasks
    tasks = ['fuzzing', 'classification', 'detection', 'evasion']
    
    for task in tasks:
        strategy = await coordinator.select_strategy(target_info, task)
        logger.info(f"\nTask: {task}")
        logger.info(f"  Selected strategy: {strategy['name']}")
        logger.info(f"  Module: {strategy['module']}")
        logger.info(f"  Confidence: {strategy.get('confidence', 0.0):.2%}")
        
        # Simulate feedback
        result = {
            'success': True,
            'score': 0.8,
            'vulnerabilities_found': 1,
        }
        
        await coordinator.adapt_to_feedback(target_info, strategy, result)
    
    # Show performance summary
    performance = coordinator.get_strategy_performance()
    logger.info(f"\nStrategy Performance Summary:")
    for strategy_name, stats in list(performance.items())[:5]:
        logger.info(f"  {strategy_name}:")
        logger.info(f"    Successes: {stats['successes']}")
        logger.info(f"    Failures: {stats['failures']}")
        logger.info(f"    Avg Score: {stats['avg_score']:.2f}")
    
    return coordinator


async def demo_complete_workflow():
    """Demonstrate complete end-to-end ML fuzzing workflow."""
    logger.info("\n" + "=" * 60)
    logger.info("DEMO 8: Complete ML Fuzzing Workflow")
    logger.info("=" * 60)
    
    from abbh.agents.fuzzing.neural_fuzzing_engine import NeuralFuzzingEngine
    from abbh.agents.fuzzing.seed_scheduler import ThompsonSamplingSeedScheduler
    from abbh.agents.tactical.lstm_gan_payload_generator import LSTMGANPayloadGenerator
    from abbh.classification.advanced_vulnerability_classifier import AdvancedVulnerabilityClassifier
    
    # Initialize all components
    logger.info("Initializing ML fuzzing pipeline...")
    engine = NeuralFuzzingEngine(DEMO_CONFIG)
    scheduler = ThompsonSamplingSeedScheduler(DEMO_CONFIG)
    generator = LSTMGANPayloadGenerator(DEMO_CONFIG)
    classifier = AdvancedVulnerabilityClassifier(DEMO_CONFIG)
    
    target_url = "http://testphp.vulnweb.com/search.php"
    logger.info(f"\nTarget: {target_url}")
    
    # Step 1: Generate initial payloads
    logger.info("\nStep 1: Generating initial payloads with LSTM-GAN...")
    context = {'url': target_url, 'parameter': 'q', 'method': 'GET'}
    target_info = {'waf_detected': False}
    
    initial_payloads = await generator.generate_advanced_payloads(
        context, 'sqli', target_info
    )
    
    if not initial_payloads:
        initial_payloads = ["test", "admin", "1"]
        logger.info("Using fallback seeds (GAN generated none)")
    
    logger.info(f"Generated {len(initial_payloads)} initial payloads")
    
    # Step 2: Apply gradient-guided mutations
    logger.info("\nStep 2: Applying gradient-guided mutations...")
    mutated = await engine.generate_gradient_guided_inputs(
        target_url,
        initial_payloads[:3],
        'sqli'
    )
    
    logger.info(f"Generated {len(mutated)} mutated payloads")
    
    # Step 3: Build seed pool
    seed_pool = [
        {
            'payload': p['payload'],
            'mutator_type': p['technique'],
            'vulnerability_type': 'sqli',
        }
        for p in mutated[:10]
    ]
    
    # Step 4: Fuzzing loop with Thompson sampling
    logger.info("\nStep 3: Running fuzzing loop with Thompson sampling...")
    execution_history = []
    findings = []
    
    for iteration in range(5):
        # Select seed
        seed = scheduler.select_next_seed(seed_pool, execution_history)
        if not seed:
            break
        
        logger.info(f"\n  Iteration {iteration + 1}:")
        logger.info(f"    Testing: {seed['payload'][:40]}...")
        
        # Simulate testing (in real scenario, would send HTTP request)
        # For demo, randomly determine if vulnerability found
        import random
        found_vuln = random.random() > 0.7
        
        if found_vuln:
            logger.info(f"    ✓ Vulnerability detected!")
            
            # Classify the vulnerability
            evidence = {
                'request': {'url': target_url, 'parameters': {'q': seed['payload']}},
                'response': {'status': 200, 'body': 'SQL error'},
            }
            
            classification = await classifier.classify_vulnerability(
                evidence,
                {'target_url': target_url}
            )
            
            findings.append({
                'payload': seed['payload'],
                'classification': classification,
            })
            
            logger.info(f"    Type: {classification['vulnerability_type']}")
            logger.info(f"    Confidence: {classification['confidence']:.2%}")
        else:
            logger.info(f"    ✗ No vulnerability")
        
        # Record result
        execution_history.append({
            'mutator_type': seed['mutator_type'],
            'found_vulnerability': found_vuln,
            'reward': 1.0 if found_vuln else -0.5,
            'score': 0.9 if found_vuln else 0.2,
        })
    
    # Step 5: Summary
    logger.info(f"\n{'=' * 60}")
    logger.info(f"Fuzzing Complete!")
    logger.info(f"{'=' * 60}")
    logger.info(f"Total iterations: {len(execution_history)}")
    logger.info(f"Vulnerabilities found: {len(findings)}")
    
    if findings:
        logger.info(f"\nFindings:")
        for i, finding in enumerate(findings, 1):
            logger.info(f"  {i}. {finding['classification']['vulnerability_type']} "
                       f"(confidence: {finding['classification']['confidence']:.2%})")
    
    # Show mutator performance
    rankings = scheduler.get_mutator_rankings()
    if rankings:
        logger.info(f"\nMutator Performance:")
        for mutator, success_rate, avg_reward in rankings[:3]:
            logger.info(f"  {mutator}: {success_rate:.1%} success, {avg_reward:.2f} avg reward")
    
    return findings


async def main():
    """Run all ML fuzzing demos."""
    logger.info("\n" + "=" * 60)
    logger.info("ML-BASED FUZZING COMPLETE DEMONSTRATION")
    logger.info("=" * 60)
    logger.info("CPU-only mode per project requirements")
    logger.info("All features integrated with Hunt CLI and LLM gating")
    logger.info("=" * 60 + "\n")
    
    try:
        # Run individual demos
        await demo_gradient_guided_fuzzing()
        await demo_lstm_gan_payloads()
        await demo_thompson_sampling()
        await demo_vulnerability_classification()
        await demo_attack_surface_mapping()
        await demo_curiosity_exploration()
        await demo_adaptive_coordinator()
        
        # Run complete workflow
        findings = await demo_complete_workflow()
        
        logger.info("\n" + "=" * 60)
        logger.info("ALL DEMOS COMPLETED SUCCESSFULLY!")
        logger.info("=" * 60)
        logger.info(f"\nTotal findings in complete workflow: {len(findings)}")
        logger.info("\nNext steps:")
        logger.info("  1. Run: python main.py hunt <target> --enable-ml-fuzzing")
        logger.info("  2. Review: docs/ML_FUZZING_USAGE_GUIDE.md")
        logger.info("  3. Configure: config/default.yaml")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"Demo failed: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    asyncio.run(main())
