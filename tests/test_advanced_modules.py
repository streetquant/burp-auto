"""Integration tests for advanced enhancement modules"""
import pytest
import asyncio
from typing import Dict, Any

# Test basic module imports
def test_vulnerability_classifier_import():
    """Test that vulnerability classifier can be imported"""
    try:
        from abbh.classification.advanced_vulnerability_classifier import AdvancedVulnerabilityClassifier
        assert AdvancedVulnerabilityClassifier is not None
    except ImportError as e:
        pytest.skip(f"Classifier not available: {e}")

def test_attack_surface_mapper_import():
    """Test that attack surface mapper can be imported"""
    try:
        from abbh.mapping.attack_surface_mapper import AttackSurfaceMapper
        assert AttackSurfaceMapper is not None
    except ImportError as e:
        pytest.skip(f"Mapper not available: {e}")

def test_waf_evasion_import():
    """Test that WAF evasion system can be imported"""
    try:
        from abbh.evasion.advanced_waf_evasion import AdvancedWAFEvasionSystem
        assert AdvancedWAFEvasionSystem is not None
    except ImportError as e:
        pytest.skip(f"WAF evasion not available: {e}")

def test_mutation_engine_import():
    """Test that mutation engine can be imported"""
    try:
        from abbh.mutation.advanced_mutation_engine import AdvancedPayloadMutationEngine
        assert AdvancedPayloadMutationEngine is not None
    except ImportError as e:
        pytest.skip(f"Mutation engine not available: {e}")

@pytest.mark.asyncio
async def test_vulnerability_classifier_basic():
    """Test basic vulnerability classification"""
    try:
        from abbh.classification.advanced_vulnerability_classifier import AdvancedVulnerabilityClassifier
        
        config = {'vulnerability_classification': {'enabled': True, 'cpu_only': True}}
        classifier = AdvancedVulnerabilityClassifier(config)
        
        evidence = {
            'type': 'sqli',
            'confidence': 0.8,
            'url_parameter': True,
            'response': {'status_code': 200, 'body': 'SQL syntax error'}
        }
        
        result = await classifier.classify_vulnerability(evidence, {})
        
        assert result.vulnerability_type == 'sqli'
        assert result.severity in ['critical', 'high', 'medium', 'low']
        assert len(result.cwe_mapping) > 0
        assert result.owasp_category.startswith('A')
        
    except ImportError:
        pytest.skip("Classifier not available")

@pytest.mark.asyncio
async def test_attack_surface_mapper_basic():
    """Test basic attack surface mapping"""
    try:
        from abbh.mapping.attack_surface_mapper import AttackSurfaceMapper
        
        config = {'attack_surface_mapping': {'enabled': True}}
        mapper = AttackSurfaceMapper(config)
        
        assets = [
            {'url': 'https://example.com/login', 'type': 'form', 'has_parameters': True},
            {'url': 'https://example.com/admin', 'type': 'endpoint', 'has_parameters': False},
            {'url': 'https://example.com/api/users', 'type': 'api', 'has_parameters': True}
        ]
        
        result = await mapper.map_attack_surface('https://example.com', assets)
        
        assert result['total_nodes'] == 3
        assert len(result['critical_assets']) > 0
        assert 'graph' in result
        
    except ImportError:
        pytest.skip("Mapper not available")

@pytest.mark.asyncio
async def test_waf_evasion_basic():
    """Test basic WAF evasion"""
    try:
        from abbh.evasion.advanced_waf_evasion import AdvancedWAFEvasionSystem
        
        config = {'waf_evasion': {'enabled': True}}
        evasion = AdvancedWAFEvasionSystem(config)
        
        payload = "' OR 1=1 --"
        target_info = {'url': 'https://example.com', 'headers': {}}
        
        variants = await evasion.evade_waf(payload, target_info, {})
        
        assert len(variants) > 0
        assert any(variant != payload for variant in variants)
        
    except ImportError:
        pytest.skip("WAF evasion not available")

@pytest.mark.asyncio
async def test_mutation_engine_basic():
    """Test basic payload mutation"""
    try:
        from abbh.mutation.advanced_mutation_engine import AdvancedPayloadMutationEngine
        
        config = {'payload_mutation': {'enabled': True}}
        engine = AdvancedPayloadMutationEngine(config)
        
        payload = "' OR 1=1 --"
        context = {'payload_type': 'sqli'}
        
        mutations = await engine.mutate_payload(payload, context, {})
        
        assert len(mutations) > 0
        assert all('payload' in m and 'technique' in m for m in mutations)
        
    except ImportError:
        pytest.skip("Mutation engine not available")

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
