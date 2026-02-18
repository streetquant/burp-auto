#!/usr/bin/env python3
"""
Demo script showcasing the advanced ABBH enhancement modules.
Demonstrates integrated workflow: Classification → Mapping → Evasion → Mutation
"""

import asyncio
import json
from typing import Dict, Any

# Import advanced modules
try:
    from abbh.classification.advanced_vulnerability_classifier import AdvancedVulnerabilityClassifier
    from abbh.mapping.attack_surface_mapper import AttackSurfaceMapper
    from abbh.evasion.advanced_waf_evasion import AdvancedWAFEvasionSystem
    from abbh.mutation.advanced_mutation_engine import AdvancedPayloadMutationEngine
    MODULES_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Some modules not available: {e}")
    MODULES_AVAILABLE = False


async def demo_vulnerability_classification():
    """Demo 1: Advanced Vulnerability Classification"""
    print("\n" + "="*60)
    print("DEMO 1: Advanced Vulnerability Classification")
    print("="*60)
    
    config = {
        'vulnerability_classification': {
            'enabled': True,
            'cpu_only': True,
            'ensemble': {'enabled': True, 'voting_strategy': 'weighted'}
        }
    }
    
    classifier = AdvancedVulnerabilityClassifier(config)
    
    # Test cases
    test_cases = [
        {
            'name': 'SQL Injection',
            'evidence': {
                'type': 'sqli',
                'confidence': 0.9,
                'url_parameter': True,
                'response': {
                    'status_code': 500,
                    'has_error_indicators': True,
                    'reflection_detected': False,
                    'body': 'SQL syntax error near...'
                }
            }
        },
        {
            'name': 'XSS',
            'evidence': {
                'type': 'xss',
                'confidence': 0.85,
                'response': {
                    'status_code': 200,
                    'reflection_detected': True,
                    'execution_evidence': True
                }
            }
        },
        {
            'name': 'SSRF',
            'evidence': {
                'type': 'ssrf',
                'confidence': 0.75,
                'response': {
                    'status_code': 200,
                    'time_difference': 5.0
                }
            }
        }
    ]
    
    for test in test_cases:
        print(f"\nTest: {test['name']}")
        print("-" * 60)
        
        result = await classifier.classify_vulnerability(
            test['evidence'],
            context={}
        )
        
        print(f"  Vulnerability Type: {result.vulnerability_type}")
        print(f"  Confidence: {result.confidence:.2f}")
        print(f"  Severity: {result.severity.upper()}")
        print(f"  CWE Mapping: {', '.join(result.cwe_mapping)}")
        print(f"  OWASP Category: {result.owasp_category}")
        print(f"  Exploitability Score: {result.exploitability.get('score', 0):.2f}")
        print(f"  False Positive Probability: {result.false_positive_probability:.2f}")
        print(f"  Remediation: {result.remediation_suggestions[0] if result.remediation_suggestions else 'N/A'}")


async def demo_attack_surface_mapping():
    """Demo 2: Attack Surface Mapping"""
    print("\n" + "="*60)
    print("DEMO 2: Attack Surface Mapping")
    print("="*60)
    
    config = {
        'attack_surface_mapping': {
            'enabled': True,
            'graph_construction': {'enabled': True, 'max_nodes': 5000}
        }
    }
    
    mapper = AttackSurfaceMapper(config)
    
    # Simulated discovered assets
    assets = [
        {'url': 'https://example.com/', 'type': 'page', 'has_parameters': False},
        {'url': 'https://example.com/login', 'type': 'form', 'has_parameters': True},
        {'url': 'https://example.com/admin', 'type': 'page', 'has_parameters': False},
        {'url': 'https://example.com/admin/users', 'type': 'endpoint', 'has_parameters': True},
        {'url': 'https://example.com/api/users', 'type': 'api', 'has_parameters': True},
        {'url': 'https://example.com/api/auth/login', 'type': 'api', 'has_parameters': True},
        {'url': 'https://example.com/api/auth/logout', 'type': 'api', 'has_parameters': False},
        {'url': 'https://example.com/profile', 'type': 'page', 'has_parameters': True},
        {'url': 'https://example.com/settings', 'type': 'page', 'has_parameters': True},
    ]
    
    print("\nMapping attack surface...")
    result = await mapper.map_attack_surface('https://example.com', assets)
    
    print(f"\nAttack Surface Analysis:")
    print(f"  Total Nodes: {result['total_nodes']}")
    print(f"  Total Edges: {result['total_edges']}")
    print(f"\nCritical Assets (Top 5):")
    for i, asset in enumerate(result['critical_assets'][:5], 1):
        print(f"    {i}. {asset['url']} (criticality: {asset['criticality']:.2f})")
    
    print(f"\nPredicted Attack Paths (Top 3):")
    for i, path in enumerate(result['attack_paths'][:3], 1):
        print(f"    {i}. Target: {path['target']}")
        print(f"       Likelihood: {path['likelihood']:.2f}")
        print(f"       Description: {path['description']}")


async def demo_waf_evasion():
    """Demo 3: Advanced WAF Evasion"""
    print("\n" + "="*60)
    print("DEMO 3: Advanced WAF Evasion")
    print("="*60)
    
    config = {
        'waf_evasion': {
            'enabled': True,
            'fingerprinting': {'enabled': True},
            'technique_generation': {
                'encoding_techniques': True,
                'obfuscation_techniques': True
            }
        }
    }
    
    waf_evasion = AdvancedWAFEvasionSystem(config)
    
    # Test payloads
    test_payloads = [
        ("SQL Injection", "' OR 1=1 --"),
        ("XSS", "<script>alert(1)</script>"),
        ("Command Injection", "; cat /etc/passwd")
    ]
    
    for name, payload in test_payloads:
        print(f"\nOriginal {name} Payload: {payload}")
        print("-" * 60)
        
        variants = await waf_evasion.evade_waf(
            payload,
            target_info={'url': 'https://example.com', 'headers': {}},
            context={}
        )
        
        print(f"Generated {len(variants)} evasion variants:")
        for i, variant in enumerate(variants[:5], 1):
            print(f"  {i}. {variant[:80]}")


async def demo_payload_mutation():
    """Demo 4: Advanced Payload Mutation"""
    print("\n" + "="*60)
    print("DEMO 4: Advanced Payload Mutation")
    print("="*60)
    
    config = {
        'payload_mutation': {
            'enabled': True,
            'syntax_aware': {
                'enabled': True,
                'parsers': ['sql', 'javascript', 'xml', 'json', 'html']
            },
            'semantic_preserving': {'enabled': True},
            'ml_guided': {'mutation_set_size': 20}
        }
    }
    
    mutation_engine = AdvancedPayloadMutationEngine(config)
    
    # Test payloads with context
    test_cases = [
        {
            'name': 'SQL Injection',
            'payload': "' OR 1=1 --",
            'context': {'payload_type': 'sqli', 'target_url': 'https://example.com/search'}
        },
        {
            'name': 'XSS',
            'payload': "<script>alert(1)</script>",
            'context': {'payload_type': 'xss', 'target_url': 'https://example.com/comment'}
        }
    ]
    
    for test in test_cases:
        print(f"\nOriginal {test['name']} Payload: {test['payload']}")
        print("-" * 60)
        
        mutations = await mutation_engine.mutate_payload(
            test['payload'],
            test['context'],
            constraints={}
        )
        
        print(f"Generated {len(mutations)} mutations (showing top 10):")
        for i, mutation in enumerate(mutations[:10], 1):
            print(f"  {i}. [{mutation['technique']}] {mutation['payload'][:70]}")
            print(f"     Score: {mutation.get('score', 0):.2f}")


async def demo_integrated_workflow():
    """Demo 5: Integrated Workflow"""
    print("\n" + "="*60)
    print("DEMO 5: Integrated Workflow")
    print("="*60)
    print("\nSimulating complete vulnerability discovery and exploitation workflow...")
    
    # Step 1: Discover vulnerability
    print("\n[Step 1] Vulnerability Discovery")
    evidence = {
        'type': 'sqli',
        'confidence': 0.85,
        'url': 'https://example.com/products?id=1',
        'response': {'status_code': 500, 'has_error_indicators': True}
    }
    print(f"  Found potential SQLi at: {evidence['url']}")
    
    # Step 2: Classify vulnerability
    print("\n[Step 2] Vulnerability Classification")
    config = {'vulnerability_classification': {'enabled': True, 'cpu_only': True}}
    classifier = AdvancedVulnerabilityClassifier(config)
    classification = await classifier.classify_vulnerability(evidence, {})
    print(f"  Type: {classification.vulnerability_type}")
    print(f"  Severity: {classification.severity}")
    print(f"  CWE: {', '.join(classification.cwe_mapping)}")
    
    # Step 3: Generate mutations
    print("\n[Step 3] Payload Mutation")
    config = {'payload_mutation': {'enabled': True}}
    mutation_engine = AdvancedPayloadMutationEngine(config)
    base_payload = "' OR 1=1 --"
    mutations = await mutation_engine.mutate_payload(
        base_payload,
        {'payload_type': 'sqli'},
        {}
    )
    print(f"  Generated {len(mutations)} payload mutations")
    print(f"  Top mutation: {mutations[0]['payload']}")
    
    # Step 4: Apply WAF evasion
    print("\n[Step 4] WAF Evasion")
    config = {'waf_evasion': {'enabled': True}}
    waf_evasion = AdvancedWAFEvasionSystem(config)
    evasion_variants = await waf_evasion.evade_waf(
        mutations[0]['payload'],
        {'url': evidence['url'], 'headers': {}},
        {}
    )
    print(f"  Generated {len(evasion_variants)} WAF evasion variants")
    print(f"  Top evasion: {evasion_variants[0][:60]}")
    
    # Step 5: Update attack surface
    print("\n[Step 5] Attack Surface Update")
    config = {'attack_surface_mapping': {'enabled': True}}
    mapper = AttackSurfaceMapper(config)
    assets = [{'url': evidence['url'], 'type': 'vulnerable_endpoint', 'has_parameters': True}]
    surface = await mapper.map_attack_surface('https://example.com', assets)
    print(f"  Attack surface nodes: {surface['total_nodes']}")
    print(f"  Critical assets identified: {len(surface['critical_assets'])}")
    
    print("\n[WORKFLOW COMPLETE] Ready for exploitation phase")


async def main():
    """Run all demos"""
    if not MODULES_AVAILABLE:
        print("ERROR: Required modules not available. Please install dependencies.")
        return
    
    print("\n" + "="*60)
    print("Advanced ABBH Modules Demo")
    print("="*60)
    print("\nThis demo showcases the 4 advanced enhancement modules:")
    print("  1. Vulnerability Classifier")
    print("  2. Attack Surface Mapper")
    print("  3. WAF Evasion System")
    print("  4. Payload Mutation Engine")
    print("  5. Integrated Workflow")
    
    try:
        await demo_vulnerability_classification()
        await demo_attack_surface_mapping()
        await demo_waf_evasion()
        await demo_payload_mutation()
        await demo_integrated_workflow()
        
        print("\n" + "="*60)
        print("DEMO COMPLETE")
        print("="*60)
        print("\nAll advanced modules demonstrated successfully!")
        print("For production use: python -m abbh.cli.hunt https://target.example.com")
        
    except Exception as e:
        print(f"\nError during demo: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    asyncio.run(main())
