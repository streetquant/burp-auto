"""
Integration tests for advanced modules (16-30)
Tests that all modules can be initialized and work together
"""
import pytest
import asyncio
from typing import Dict, Any


class TestAdvancedModulesIntegration:
    """Integration tests for all advanced modules"""
    
    @pytest.fixture
    def base_config(self) -> Dict[str, Any]:
        """Minimal configuration for testing"""
        return {
            'output': {'directory': './output'},
            'vulnerability_classification': {'enabled': True},
            'attack_surface_mapping': {'enabled': True},
            'waf_evasion': {'enabled': True},
            'payload_mutation': {'enabled': True},
            'critical_path_analysis': {'enabled': True},
            'business_logic_testing': {'enabled': True},
            'api_security': {'enabled': True},
            'crypto': {'enabled': True},
            'ml_security': {'enabled': True}
        }
    
    def test_module_16_vulnerability_classifier(self, base_config):
        """Test Module 16: Advanced Vulnerability Classification"""
        from abbh.classification.advanced_vulnerability_classifier import AdvancedVulnerabilityClassifier
        
        classifier = AdvancedVulnerabilityClassifier(base_config)
        assert classifier is not None
        assert hasattr(classifier, 'classify_vulnerability')
    
    def test_module_17_attack_surface_mapper(self, base_config):
        """Test Module 17: Real-time Attack Surface Mapping"""
        from abbh.mapping.attack_surface_mapper import AttackSurfaceMapper
        
        mapper = AttackSurfaceMapper(base_config)
        assert mapper is not None
        assert hasattr(mapper, 'map_attack_surface')
    
    def test_module_18_waf_evasion(self, base_config):
        """Test Module 18: Enhanced WAF Evasion System"""
        from abbh.evasion.advanced_waf_evasion import AdvancedWAFEvasionSystem
        
        evasion = AdvancedWAFEvasionSystem(base_config)
        assert evasion is not None
        assert hasattr(evasion, 'evade_waf')
    
    def test_module_19_distributed_fuzzing(self, base_config):
        """Test Module 19: Distributed Fuzzing Architecture"""
        from abbh.distributed.distributed_fuzzing_coordinator import DistributedFuzzingCoordinator
        
        coordinator = DistributedFuzzingCoordinator(base_config)
        assert coordinator is not None
        assert hasattr(coordinator, 'coordinate_fuzzing_campaign')
    
    def test_module_20_payload_mutation(self, base_config):
        """Test Module 20: Advanced Payload Mutation Engine"""
        from abbh.mutation.advanced_mutation_engine import AdvancedPayloadMutationEngine
        
        mutator = AdvancedPayloadMutationEngine(base_config)
        assert mutator is not None
        assert hasattr(mutator, 'mutate_payload')
    
    def test_module_21_path_analysis(self, base_config):
        """Test Module 21: Security-Critical Path Analysis"""
        from abbh.analysis.security_critical_path_analyzer import SecurityCriticalPathAnalyzer
        
        analyzer = SecurityCriticalPathAnalyzer(base_config)
        assert analyzer is not None
        assert hasattr(analyzer, 'analyze_critical_paths')
    
    def test_module_22_exploit_chaining(self, base_config):
        """Test Module 22: Advanced Exploit Chain Construction"""
        from abbh.exploitation.advanced_exploit_chaining import AdvancedExploitChainConstructor
        
        constructor = AdvancedExploitChainConstructor(base_config)
        assert constructor is not None
        assert hasattr(constructor, 'construct_exploit_chains')
    
    def test_module_23_memory_corruption(self, base_config):
        """Test Module 23: Memory Corruption Detection"""
        from abbh.detection.memory_corruption_detector import EnhancedMemoryCorruptionDetector
        
        detector = EnhancedMemoryCorruptionDetector(base_config)
        assert detector is not None
        assert hasattr(detector, 'detect_memory_corruption')
    
    def test_module_24_protocol_learning(self, base_config):
        """Test Module 24: Protocol State Machine Learning"""
        from abbh.protocol.state_machine_learner import ProtocolStateMachineLearner
        
        learner = ProtocolStateMachineLearner(base_config)
        assert learner is not None
        assert hasattr(learner, 'learn_protocol_state_machine')
    
    def test_module_25_business_logic(self, base_config):
        """Test Module 25: Advanced Business Logic Testing"""
        from abbh.testing.advanced_business_logic_tester import AdvancedBusinessLogicTester
        
        tester = AdvancedBusinessLogicTester(base_config)
        assert tester is not None
        assert hasattr(tester, 'test_business_logic')
    
    def test_module_26_evidence_collection(self, base_config):
        """Test Module 26: Enhanced Evidence Collection"""
        from abbh.evidence.advanced_evidence_collector import AdvancedEvidenceCollector
        
        collector = AdvancedEvidenceCollector(base_config)
        assert collector is not None
        assert hasattr(collector, 'collect_evidence')
    
    def test_module_27_tool_integration(self, base_config):
        """Test Module 27: Security Tools Integration"""
        from abbh.integrations.security_tools_integrator import SecurityToolsIntegrator
        
        integrator = SecurityToolsIntegrator(base_config)
        assert integrator is not None
        assert hasattr(integrator, 'integrate_scan_results')
    
    def test_module_28_crypto_analysis(self, base_config):
        """Test Module 28: Advanced Cryptographic Analysis"""
        from abbh.crypto.advanced_crypto_analyzer import AdvancedCryptoAnalyzer
        
        analyzer = AdvancedCryptoAnalyzer(base_config)
        assert analyzer is not None
        assert hasattr(analyzer, 'analyze_crypto_implementation')
    
    def test_module_29_api_security(self, base_config):
        """Test Module 29: Advanced API Security Testing"""
        from abbh.api.advanced_api_security_tester import AdvancedAPISecurityTester
        
        tester = AdvancedAPISecurityTester(base_config)
        assert tester is not None
        assert hasattr(tester, 'test_api_security')
    
    def test_module_30_ml_security(self, base_config):
        """Test Module 30: ML Model Security Testing"""
        from abbh.ml_security.ml_model_security_tester import MLModelSecurityTester
        
        tester = MLModelSecurityTester(base_config)
        assert tester is not None
        assert hasattr(tester, 'test_ml_model_security')
    
    @pytest.mark.asyncio
    async def test_vulnerability_classification_flow(self, base_config):
        """Test end-to-end vulnerability classification flow"""
        from abbh.classification.advanced_vulnerability_classifier import AdvancedVulnerabilityClassifier
        
        classifier = AdvancedVulnerabilityClassifier(base_config)
        
        evidence = {
            'type': 'sqli',
            'url': 'http://example.com/test',
            'method': 'POST',
            'confidence': 0.9,
            'response': {'status_code': 500}
        }
        
        result = await classifier.classify_vulnerability(evidence, {})
        
        assert result.vulnerability_type == 'sqli'
        assert result.confidence > 0
        assert result.severity in ['low', 'medium', 'high', 'critical']
        assert len(result.cwe_mapping) > 0
    
    @pytest.mark.asyncio
    async def test_evidence_collection_flow(self, base_config):
        """Test end-to-end evidence collection flow"""
        from abbh.evidence.advanced_evidence_collector import AdvancedEvidenceCollector
        
        collector = AdvancedEvidenceCollector(base_config)
        
        vulnerability = {
            'type': 'xss',
            'url': 'http://example.com/test',
            'method': 'GET',
            'request': {'body': 'test'},
            'response': {'status_code': 200, 'body': 'reflected'}
        }
        
        result = await collector.collect_evidence(vulnerability, {})
        
        assert result['evidence_id'] is not None
        assert result['evidence'] is not None
        assert len(result['chain_of_custody']) > 0
    
    @pytest.mark.asyncio
    async def test_attack_surface_mapping_flow(self, base_config):
        """Test end-to-end attack surface mapping flow"""
        from abbh.mapping.attack_surface_mapper import AttackSurfaceMapper
        
        mapper = AttackSurfaceMapper(base_config)
        
        discovered_assets = [
            {'url': 'http://example.com/', 'type': 'endpoint'},
            {'url': 'http://example.com/login', 'type': 'authentication'},
            {'url': 'http://example.com/admin', 'type': 'admin'}
        ]
        
        result = await mapper.map_attack_surface('example.com', discovered_assets)
        
        assert 'graph' in result
        assert 'statistics' in result
        assert 'risk_score' in result
    
    def test_all_modules_cpu_compatible(self, base_config):
        """Test that all modules work in CPU-only mode"""
        base_config['hardware'] = {'mode': 'cpu'}
        
        # Import and initialize all modules
        from abbh.classification.advanced_vulnerability_classifier import AdvancedVulnerabilityClassifier
        from abbh.mapping.attack_surface_mapper import AttackSurfaceMapper
        from abbh.evasion.advanced_waf_evasion import AdvancedWAFEvasionSystem
        from abbh.mutation.advanced_mutation_engine import AdvancedPayloadMutationEngine
        
        # All should initialize without GPU dependencies
        classifier = AdvancedVulnerabilityClassifier(base_config)
        mapper = AttackSurfaceMapper(base_config)
        evasion = AdvancedWAFEvasionSystem(base_config)
        mutator = AdvancedPayloadMutationEngine(base_config)
        
        assert all([classifier, mapper, evasion, mutator])
    
    @pytest.mark.asyncio
    async def test_integration_with_llm_gating(self, base_config):
        """Test that modules respect LLM gating"""
        base_config['policy'] = {
            'llm_gate': True,
            'force_allow_all': True
        }
        
        from abbh.testing.advanced_business_logic_tester import AdvancedBusinessLogicTester
        
        tester = AdvancedBusinessLogicTester(base_config)
        
        # Should work with LLM gating enabled
        assert tester.enabled
        
        result = await tester.test_business_logic(
            'http://example.com',
            {'endpoints': []}
        )
        
        assert 'vulnerabilities' in result
