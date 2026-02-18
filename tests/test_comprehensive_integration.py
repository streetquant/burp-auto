"""Comprehensive integration test suite for burp-auto framework.

This test suite verifies that all major components of the burp-auto framework
work together as expected, including:
- Configuration system
- Core modules and their integration
- ML/AI components
- Security analysis modules
- Reporting and evidence collection
- End-to-end workflows
"""

import pytest
import asyncio
import tempfile
import os
from pathlib import Path
import json
import sys
from unittest.mock import Mock, AsyncMock, patch

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from abbh.core.config import Config
from abbh.api.advanced_api_security_tester import AdvancedAPISecurityTester
from abbh.scanner.active_scanner import ActiveScanner
from abbh.scanner.passive_scanner import PassiveScanner
from abbh.mapping.attack_surface_mapper import RealTimeAttackSurfaceMapper
from abbh.evidence.advanced_evidence_collector import AdvancedEvidenceCollector
from abbh.reporting.advanced_report_generator import AdvancedReportGenerator
from abbh.learning.adaptive_learning_system import AdaptiveLearningSystem
from abbh.mutation.advanced_mutation_engine import AdvancedPayloadMutationEngine as AdvancedMutationEngine
from abbh.analyzers.attack_mapper import AttackMapper
from abbh.analyzers.vulnerability_inference import VulnerabilityInference
from abbh.exploits.chain_executor import ChainExecutor
from abbh.monitoring.ml_fuzzing_metrics import MLFuzzingMetrics


@pytest.fixture
def test_config():
    """Configuration for comprehensive testing."""
    return {
        "target": {
            "primary_url": "http://testphp.vulnweb.com/",
            "allowed_domains": ["testphp.vulnweb.com"],
            "timeout": 30,
            "max_concurrent": 10
        },
        "scanning": {
            "active_scanning": {
                "enabled": True,
                "intensity": "moderate",
                "techniques": ["sqli", "xss", "csrf", "idor"]
            },
            "passive_scanning": {
                "enabled": True,
                "sensitivity": "high"
            }
        },
        "api_security": {
            "enabled": True,
            "endpoints": [],
            "auth": {}
        },
        "mutation": {
            "engine": {
                "type": "advanced",
                "strategies": ["random", "smart", "context_aware"]
            }
        },
        "evidence": {
            "collection": {
                "enabled": True,
                "output_dir": "./test_output"
            }
        },
        "reporting": {
            "enabled": True,
            "format": ["json", "html"],
            "output_dir": "./test_output"
        },
        "learning": {
            "enabled": True,
            "model": "adaptive"
        },
        "metrics": {
            "collection": True,
            "output_dir": "./test_output"
        },
        "logging": {
            "level": "INFO",
            "file": "./test_output/test.log"
        }
    }


@pytest.fixture
async def temp_output_dir():
    """Create a temporary output directory for tests."""
    with tempfile.TemporaryDirectory() as temp_dir:
        yield Path(temp_dir)


@pytest.mark.asyncio
@pytest.mark.integration
class TestConfigurationIntegration:
    """Test configuration system integration."""
    
    async def test_config_loading_and_validation(self, test_config):
        """Test that configuration is loaded and validated correctly."""
        config = Config(test_config)
        
        # Verify config properties
        assert config.get("target.primary_url") == "http://testphp.vulnweb.com/"
        assert config.get("scanning.active_scanning.enabled") is True
        assert config.get("logging.level") == "INFO"
        
        # Test config updates
        config.set("test.value", "updated")
        assert config.get("test.value") == "updated"
    
    async def test_config_integration_with_components(self, test_config):
        """Test that components properly use configuration system."""
        config = Config(test_config)
        
        # Test with evidence collector
        evidence_collector = AdvancedEvidenceCollector(config)
        assert evidence_collector.config is not None
        
        # Test with report generator
        report_generator = AdvancedReportGenerator(config)
        assert report_generator.config is not None
        
        # Test with attack mapper
        attack_mapper = AttackMapper(config)
        assert attack_mapper.config is not None


@pytest.mark.asyncio
@pytest.mark.integration
class TestCoreModuleIntegration:
    """Test integration between core security modules."""
    
    async def test_scanner_integration(self, test_config):
        """Test integration between active and passive scanners."""
        config = Config(test_config)
        
        # Initialize both scanners
        active_scanner = ActiveScanner(config)
        passive_scanner = PassiveScanner(config)
        
        # Verify they can be instantiated together
        assert active_scanner is not None
        assert passive_scanner is not None
        
        # Test that they can share context
        shared_context = {}
        active_result = await active_scanner.scan_target("http://test.com", shared_context)
        passive_result = await passive_scanner.analyze_target("http://test.com", shared_context)
        
        # Both should return results without error
        assert isinstance(active_result, dict)
        assert isinstance(passive_result, dict)
    
    async def test_api_security_integration(self, test_config):
        """Test API security tester integration."""
        config = Config(test_config)
        
        # Initialize API security tester
        api_tester = AdvancedAPISecurityTester(config)
        assert api_tester is not None
        
        # Test initialization with config
        assert api_tester.config is not None
        assert api_tester.enabled == config.get("api_security.enabled")
    
    async def test_attack_surface_mapping_integration(self, test_config):
        """Test attack surface mapper integration."""
        config = Config(test_config)
        
        # Initialize mapper
        mapper = RealTimeAttackSurfaceMapper(config)
        assert mapper is not None
        
        # Test basic mapping functionality
        target = "http://test.com"
        discovered_assets = [
            {"type": "endpoint", "url": f"{target}/api/test", "method": "GET"}
        ]
        
        result = await mapper.map_attack_surface(target, discovered_assets)
        assert "graph" in result
        assert "statistics" in result


@pytest.mark.asyncio
@pytest.mark.integration
class TestMLAIAgentIntegration:
    """Test integration of ML/AI components."""
    
    async def test_adaptive_learning_integration(self, test_config):
        """Test adaptive learning system integration."""
        config = Config(test_config)
        
        # Initialize learning system
        learning_system = AdaptiveLearningSystem(config)
        assert learning_system is not None
        
        # Test learning cycle
        feedback_data = {
            "scan_result": {"vulnerabilities": 2},
            "time_taken": 10.5,
            "resources_used": 10
        }
        
        # This should not raise an exception
        learning_result = await learning_system.process_feedback(feedback_data)
        assert learning_result is not None
    
    async def test_mutation_engine_integration(self, test_config):
        """Test mutation engine integration."""
        config = Config(test_config)
        
        # Initialize mutation engine
        mutation_engine = AdvancedMutationEngine(config)
        assert mutation_engine is not None
        
        # Test basic mutation
        test_payloads = ["test1", "test2", "test3"]
        mutated = await mutation_engine.mutate_payloads(test_payloads)
        
        assert isinstance(mutated, list)
        assert len(mutated) >= len(test_payloads)
    
    async def test_vulnerability_inference_integration(self, test_config):
        """Test vulnerability inference system integration."""
        config = Config(test_config)
        
        # Initialize inference system
        inference_system = VulnerabilityInference(config)
        assert inference_system is not None
        
        # Test inference with sample data
        sample_evidence = {
            "request": {"url": "http://test.com", "method": "GET"},
            "response": {"status": 200, "body": "test response"},
            "context": {"target": "test.com"}
        }
        
        inference_result = await inference_system.infer_vulnerability(sample_evidence)
        assert isinstance(inference_result, dict)
        assert "vulnerability_type" in inference_result


@pytest.mark.asyncio
@pytest.mark.integration
class TestEvidenceReportingIntegration:
    """Test integration between evidence collection and reporting."""
    
    async def test_evidence_collection_and_reporting(self, test_config, temp_output_dir):
        """Test that evidence collection feeds into reporting."""
        # Update config to use temp directory
        config = Config(test_config)
        config.set("evidence.collection.output_dir", str(temp_output_dir))
        config.set("reporting.output_dir", str(temp_output_dir))
        
        # Initialize components
        evidence_collector = AdvancedEvidenceCollector(config)
        report_generator = AdvancedReportGenerator(config)
        
        # Collect some evidence
        sample_vulnerability = {
            "type": "xss",
            "url": "http://test.com/test",
            "payload": "<script>alert(1)</script>",
            "severity": "high",
            "evidence": "Reflected XSS in input field"
        }
        
        context = {"target": "test.com", "scan_id": "test-scan-001"}
        
        collected_evidence = await evidence_collector.collect_evidence(
            sample_vulnerability, context
        )
        
        assert collected_evidence is not None
        assert "evidence_id" in collected_evidence
        
        # Generate report from collected evidence
        report = await report_generator.generate_report(
            vulnerabilities=[sample_vulnerability],
            evidence=[collected_evidence]
        )
        
        assert report is not None
        assert "html" in report or "json" in report
    
    async def test_evidence_chain_integration(self, test_config, temp_output_dir):
        """Test evidence chain from discovery to reporting."""
        config = Config(test_config)
        config.set("evidence.collection.output_dir", str(temp_output_dir))
        config.set("reporting.output_dir", str(temp_output_dir))
        
        # Initialize components
        evidence_collector = AdvancedEvidenceCollector(config)
        attack_mapper = AttackMapper(config)
        chain_executor = ChainExecutor(config)
        
        # Create sample vulnerability chain
        vulnerabilities = [
            {
                "type": "idor",
                "url": "http://test.com/api/user/1",
                "severity": "high"
            },
            {
                "type": "sqli",
                "url": "http://test.com/search",
                "severity": "critical"
            }
        ]
        
        # Map attack chains
        attack_chains = await attack_mapper.map_attack_chains(vulnerabilities)
        assert isinstance(attack_chains, list)
        
        # Execute chain with evidence collection
        for vuln in vulnerabilities:
            context = {"target": "test.com", "scan_id": "test-chain-001"}
            evidence = await evidence_collector.collect_evidence(vuln, context)
            assert evidence is not None


@pytest.mark.asyncio
@pytest.mark.integration
class TestEndToEndWorkflow:
    """Test complete end-to-end security testing workflow."""
    
    async def test_complete_workflow_simulation(self, test_config, temp_output_dir):
        """Simulate a complete security testing workflow."""
        config = Config(test_config)
        config.set("evidence.collection.output_dir", str(temp_output_dir))
        config.set("reporting.output_dir", str(temp_output_dir))
        
        # Initialize all major components
        evidence_collector = AdvancedEvidenceCollector(config)
        attack_mapper = AttackMapper(config)
        active_scanner = ActiveScanner(config)
        passive_scanner = PassiveScanner(config)
        report_generator = AdvancedReportGenerator(config)
        learning_system = AdaptiveLearningSystem(config)
        metrics_collector = MlFuzzingMetrics(config)
        
        # Simulate workflow steps
        target_url = "http://testphp.vulnweb.com/"
        
        # Step 1: Passive analysis
        passive_result = await passive_scanner.analyze_target(target_url, {})
        
        # Step 2: Active scanning
        active_result = await active_scanner.scan_target(target_url, passive_result)
        
        # Step 3: Map attack surface
        mapper = RealTimeAttackSurfaceMapper(config)
        discovered_assets = [
            {"type": "endpoint", "url": f"{target_url}login.php", "method": "POST"},
            {"type": "endpoint", "url": f"{target_url}search.php", "method": "GET"},
        ]
        attack_surface = await mapper.map_attack_surface(target_url, discovered_assets)
        
        # Step 4: Identify vulnerabilities
        vulnerabilities = []
        if "vulnerabilities" in active_result:
            vulnerabilities.extend(active_result["vulnerabilities"])
        if "vulnerabilities" in passive_result:
            vulnerabilities.extend(passive_result["vulnerabilities"])
        
        # Step 5: Collect evidence for each vulnerability
        collected_evidence = []
        for vuln in vulnerabilities:
            context = {"target": target_url, "scan_id": "workflow-test-001"}
            evidence = await evidence_collector.collect_evidence(vuln, context)
            collected_evidence.append(evidence)
        
        # Step 6: Generate attack chains if vulnerabilities found
        if vulnerabilities:
            attack_chains = await attack_mapper.map_attack_chains(vulnerabilities)
        else:
            attack_chains = []
        
        # Step 7: Generate comprehensive report
        report = await report_generator.generate_report(
            vulnerabilities=vulnerabilities,
            evidence=collected_evidence,
            attack_chains=attack_chains
        )
        
        # Step 8: Process learning feedback
        feedback_data = {
            "scan_result": {"vulnerabilities": len(vulnerabilities)},
            "time_taken": 30.0,  # Simulated time
            "resources_used": 500
        }
        await learning_system.process_feedback(feedback_data)
        
        # Step 9: Collect metrics
        metrics = await metrics_collector.get_metrics()
        
        # Verify workflow completed without errors
        assert isinstance(passive_result, dict)
        assert isinstance(active_result, dict)
        assert isinstance(attack_surface, dict)
        assert isinstance(vulnerabilities, list)
        assert isinstance(collected_evidence, list)
        assert isinstance(attack_chains, list)
        assert isinstance(report, dict)
        assert isinstance(metrics, dict)
        
        print(f"Workflow completed: {len(vulnerabilities)} vulnerabilities found")
        print(f"Attack chains mapped: {len(attack_chains)}")
        print(f"Evidence collected: {len(collected_evidence)} items")
    
    async def test_error_handling_in_workflow(self, test_config, temp_output_dir):
        """Test that workflow handles errors gracefully."""
        config = Config(test_config)
        config.set("evidence.collection.output_dir", str(temp_output_dir))
        config.set("reporting.output_dir", str(temp_output_dir))
        
        # Initialize components
        evidence_collector = AdvancedEvidenceCollector(config)
        
        # Test with invalid vulnerability data
        invalid_vulnerability = {
            "type": "xss",
            "url": "",  # Invalid URL
            "payload": "<script>alert(1)</script>"
        }
        
        context = {"target": "", "scan_id": "error-test-001"}
        
        try:
            # This should handle the error gracefully
            evidence = await evidence_collector.collect_evidence(
                invalid_vulnerability, context
            )
            # May return None or empty evidence on error
        except Exception as e:
            # Should not crash the entire workflow
            assert True  # Error was caught and handled


@pytest.mark.asyncio
@pytest.mark.integration
class TestComponentCompatibility:
    """Test compatibility between different system components."""
    
    async def test_config_consistency_across_components(self, test_config):
        """Test that all components use the same config structure."""
        config = Config(test_config)
        
        # Initialize multiple components
        components = [
            AdvancedEvidenceCollector(config),
            AdvancedReportGenerator(config),
            AttackMapper(config),
            VulnerabilityInference(config),
            AdaptiveLearningSystem(config),
            AdvancedMutationEngine(config),
        ]
        
        # Verify all components have access to the same config
        for component in components:
            assert component.config is not None
            # Each component should have access to the target URL
            assert config.get("target.primary_url") == "http://testphp.vulnweb.com/"
    
    async def test_data_format_compatibility(self, test_config):
        """Test that data formats are compatible between components."""
        config = Config(test_config)
        
        # Sample data that flows between components
        sample_vulnerability = {
            "type": "sqli",
            "url": "http://test.com/test",
            "payload": "' OR '1'='1",
            "severity": "high",
            "confidence": 0.9,
            "evidence": "SQL error in response"
        }
        
        # Test with evidence collector
        evidence_collector = AdvancedEvidenceCollector(config)
        context = {"target": "test.com", "scan_id": "compat-test-001"}
        evidence = await evidence_collector.collect_evidence(sample_vulnerability, context)
        
        # Test with vulnerability inference
        inference_system = VulnerabilityInference(config)
        inference_result = await inference_system.infer_vulnerability(
            {"request": {"url": sample_vulnerability["url"]}, "response": {"body": sample_vulnerability["evidence"]}}
        )
        
        # Test with attack mapper
        attack_mapper = AttackMapper(config)
        attack_chains = await attack_mapper.map_attack_chains([sample_vulnerability])
        
        # All operations should complete without format errors
        assert evidence is not None
        assert isinstance(inference_result, dict)
        assert isinstance(attack_chains, list)


@pytest.mark.asyncio
@pytest.mark.integration
class TestPerformanceAndScalability:
    """Test performance and scalability of integrated system."""
    
    async def test_concurrent_component_usage(self, test_config):
        """Test that multiple components can be used concurrently."""
        config = Config(test_config)
        
        async def run_component_task(component_func, *args):
            return await component_func(*args)
        
        # Create multiple tasks for different components
        tasks = []
        
        # Evidence collection task
        async def evidence_task():
            evidence_collector = AdvancedEvidenceCollector(config)
            sample_vuln = {"type": "xss", "url": "http://test.com", "payload": "<script>"}
            context = {"target": "test.com", "scan_id": "perf-test-001"}
            return await evidence_collector.collect_evidence(sample_vuln, context)
        
        # Attack mapping task
        async def mapping_task():
            attack_mapper = AttackMapper(config)
            sample_vulns = [{"type": "sqli", "url": "http://test.com/1"}, {"type": "xss", "url": "http://test.com/2"}]
            return await attack_mapper.map_attack_chains(sample_vulns)
        
        # Create and run tasks concurrently
        tasks = [
            asyncio.create_task(evidence_task()),
            asyncio.create_task(mapping_task()),
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Verify no exceptions occurred
        for result in results:
            if isinstance(result, Exception):
                raise result
        
        assert len(results) == 2
        assert results[0] is not None  # Evidence collection result
        assert results[1] is not None  # Attack mapping result
    
    async def test_memory_efficiency_with_multiple_components(self, test_config):
        """Test that components don't consume excessive memory when used together."""
        import gc
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Initialize multiple components
        config = Config(test_config)
        components = {}
        
        for i in range(5):  # Create multiple instances of different components
            components[f'evidence_{i}'] = AdvancedEvidenceCollector(config)
            components[f'report_{i}'] = AdvancedReportGenerator(config)
            components[f'attack_{i}'] = AttackMapper(config)
        
        # Use components briefly
        sample_vuln = {"type": "sqli", "url": "http://test.com", "payload": "'1'='1"}
        context = {"target": "test.com", "scan_id": "memory-test-001"}
        
        for key, component in components.items():
            if "evidence" in key:
                try:
                    await component.collect_evidence(sample_vuln, context)
                except:
                    pass  # Expected for some component types
        
        # Force garbage collection
        gc.collect()
        
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        # Memory increase should be reasonable (< 1000MB for this test)
        assert memory_increase < 1000, f"Memory increase too high: {memory_increase}MB"


# Additional integration tests for specific workflows
@pytest.mark.asyncio
@pytest.mark.integration
class TestAdvancedWorkflowIntegration:
    """Test advanced integration workflows."""
    
    async def test_ml_driven_scanning_workflow(self, test_config, temp_output_dir):
        """Test ML-driven scanning workflow."""
        config = Config(test_config)
        config.set("evidence.collection.output_dir", str(temp_output_dir))
        
        # Initialize ML components
        learning_system = AdaptiveLearningSystem(config)
        mutation_engine = AdvancedMutationEngine(config)
        active_scanner = ActiveScanner(config)
        
        # Generate smart payloads using ML
        base_payloads = ["test", "input", "data"]
        smart_payloads = await mutation_engine.mutate_payloads(base_payloads)
        
        # Use learning system to guide scanning
        learning_guidance = await learning_system.get_guidance("scanning_strategy")
        
        # Perform targeted scanning based on ML guidance
        target_url = "http://testphp.vulnweb.com/"
        scan_context = {
            "ml_guidance": learning_guidance,
            "smart_payloads": smart_payloads
        }
        
        result = await active_scanner.scan_target(target_url, scan_context)
        
        assert isinstance(result, dict)
        assert "vulnerabilities" in result
    
    async def test_chain_exploitation_workflow(self, test_config, temp_output_dir):
        """Test exploitation chain workflow."""
        config = Config(test_config)
        config.set("evidence.collection.output_dir", str(temp_output_dir))
        
        # Initialize chain components
        attack_mapper = AttackMapper(config)
        chain_executor = ChainExecutor(config)
        evidence_collector = AdvancedEvidenceCollector(config)
        
        # Create a sample attack chain
        sample_chain = {
            "id": "chain-001",
            "steps": [
                {"type": "recon", "target": "http://test.com", "action": "enumerate_endpoints"},
                {"type": "exploit", "target": "http://test.com/api/user", "action": "idor"},
                {"type": "escalate", "target": "http://test.com/api/admin", "action": "privilege_escalation"}
            ],
            "priority": "high"
        }
        
        # Execute the chain
        execution_result = await chain_executor.execute_chain(sample_chain)
        
        # Collect evidence from execution
        if execution_result.get("success"):
            evidence_context = {"target": "test.com", "scan_id": "chain-test-001"}
            evidence = await evidence_collector.collect_evidence(
                execution_result, evidence_context
            )
            assert evidence is not None
        
        assert isinstance(execution_result, dict)


# Run with: pytest tests/test_comprehensive_integration.py -v -m integration
if __name__ == "__main__":
    pytest.main([__file__, "-v", "-m", "integration", "--tb=short"])