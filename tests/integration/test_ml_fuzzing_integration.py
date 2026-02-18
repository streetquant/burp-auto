"""
End-to-end test for the complete unified ML fuzzing workflow.
Tests run against a live target (http://testphp.vulnweb.com/).
"""

import unittest
import asyncio
import sys
from pathlib import Path
import json
import tempfile
import os

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from abbh.integration.unified_integration import IntegratedBurpAuto
from abbh.core.config.config import ConfigManager
from abbh.core.storage.evidence_store import EvidenceStore
from abbh.utils.logging import get_logger, setup_logging


class TestMLFuzzingIntegration(unittest.TestCase):
    """End-to-end integration test for the complete ML fuzzing workflow."""

    def setUp(self):
        """Set up test fixtures."""
        # Create a temporary directory for test outputs
        self.test_output_dir = tempfile.mkdtemp(prefix="abbh_test_")
        
        # Setup logging for tests
        setup_logging({'level': 'INFO'})
        self.logger = get_logger("test_ml_fuzzing_integration")
        
        # Create a minimal config for testing
        self.config_data = {
            'output': {
                'directory': self.test_output_dir
            },
            'logging': {
                'level': 'INFO'
            },
            # Add any other necessary config sections
            'ai_bug_hunter': {},
            'scanner': {},
            'evidence': {},
            'reporting': {},
            'agents': {
                'autonomy': {},
                'tactical': {
                    'idor': {}
                }
            },
            'gradient_guided': {},
            'mutation': {},
            'lstm_gan': {},
            'pcsg': {},
            'rnd': {},
            'drl_fuzzing': {},
            'vulnerability_classifier': {}
        }
        
        # Create a config file
        self.config_file = os.path.join(self.test_output_dir, "test_config.yaml")
        with open(self.config_file, 'w') as f:
            json.dump(self.config_data, f, indent=2)
        
        # Initialize the integrated system
        self.integrated_system = IntegratedBurpAuto(self.config_file)

    def tearDown(self):
        """Clean up after tests."""
        # Clean up temporary directory
        import shutil
        shutil.rmtree(self.test_output_dir, ignore_errors=True)

    def test_complete_ml_fuzzing_workflow(self):
        """Test the complete ML fuzzing workflow against a live target."""
        # This is an async test, so we need to run it in an event loop
        async def run_test():
            target_url = "http://testphp.vulnweb.com/"
            
            try:
                # Run the complete scan
                results = await self.integrated_system.run_scan(target_url)
                return results
            except Exception as e:
                self.logger.error(f"Complete workflow test failed: {e}")
                return None
        
        # Run the async test
        results = asyncio.run(run_test())
        
        # Check that the scan completed
        self.assertIsNotNone(results, "Scan should complete without exception")
        
        if results is not None:
            # Check that results have the expected structure
            self.assertIsInstance(results, dict)
            
            # Check for key result components
            self.assertIn('findings', results)
            self.assertIn('reports', results)
            self.assertIn('summary', results)
            
            # Check findings
            findings = results['findings']
            self.assertIsInstance(findings, list)
            
            # Check reports
            reports = results['reports']
            self.assertIsInstance(reports, dict)
            # Should have at least one report format
            self.assertGreater(len(reports), 0)
            
            # Check summary
            summary = results['summary']
            self.assertIsInstance(summary, dict)
            
            # Check for scan timing information
            self.assertIn('scan_start_time', summary)
            self.assertIn('scan_end_time', summary)
            self.assertIn('duration_seconds', summary)
            
            # Duration should be positive
            self.assertGreater(summary['duration_seconds'], 0)
            
            # Should have a total findings count
            self.assertIn('total_findings', summary)
            self.assertIsInstance(summary['total_findings'], int)
            
            # Log some information about the results
            self.logger.info(f"Scan completed in {summary['duration_seconds']:.2f} seconds")
            self.logger.info(f"Found {summary['total_findings']} total findings")
            self.logger.info(f"Generated {len(reports)} reports")
            
            # If there are findings, check their structure
            if len(findings) > 0:
                # Check the first finding
                first_finding = findings[0]
                self.assertIsInstance(first_finding, dict)
                self.assertIn('category', first_finding)
                self.assertIn('url', first_finding)
                self.assertIn('severity', first_finding)
                self.assertIn('confidence', first_finding)
                self.assertIn('title', first_finding)
                self.assertIn('details', first_finding)
                self.assertIn('timestamp', first_finding)
                self.assertIn('source', first_finding)

    def test_gradient_guided_fuzzing_component(self):
        """Test the gradient-guided fuzzing component specifically."""
        # This test would focus on the gradient-guided fuzzing part of the workflow
        # For now, we'll just verify that the component is initialized
        framework = self.integrated_system.framework
        
        # Check that gradient-guided system is initialized
        self.assertIsNotNone(framework.gradient_guided_system)
        
        # Check that it has the expected attributes
        self.assertTrue(hasattr(framework.gradient_guided_system, 'smoother'))
        self.assertTrue(hasattr(framework.gradient_guided_system, 'optimizer'))

    def test_lstm_gan_payload_generation_component(self):
        """Test the LSTM-GAN payload generation component specifically."""
        # This test would focus on the LSTM-GAN payload generation part of the workflow
        framework = self.integrated_system.framework
        
        # Check that LSTM-GAN generator is initialized
        self.assertIsNotNone(framework.lstm_gan_generator)
        
        # Check that it has the expected attributes
        self.assertTrue(hasattr(framework.lstm_gan_generator, 'generator'))
        self.assertTrue(hasattr(framework.lstm_gan_generator, 'discriminator'))

    def test_pcsg_seed_generation_component(self):
        """Test the PCSG seed generation component specifically."""
        # This test would focus on the PCSG seed generation part of the workflow
        framework = self.integrated_system.framework
        
        # Check that PCSG seed generator is initialized
        self.assertIsNotNone(framework.pcsg_seed_generator)
        
        # Check that it has the expected attributes
        self.assertTrue(hasattr(framework.pcsg_seed_generator, 'component_analyzer'))

    def test_rnd_curiosity_exploration_component(self):
        """Test the RND curiosity exploration component specifically."""
        # This test would focus on the RND curiosity exploration part of the workflow
        framework = self.integrated_system.framework
        
        # Check that RND system is initialized
        self.assertIsNotNone(framework.rnd_system)
        
        # Check that it has the expected attributes
        self.assertTrue(hasattr(framework.rnd_system, 'target_network'))
        self.assertTrue(hasattr(framework.rnd_system, 'predictor_network'))

    def test_advanced_vulnerability_classifier_component(self):
        """Test the advanced vulnerability classifier component specifically."""
        # This test would focus on the advanced vulnerability classifier part of the workflow
        framework = self.integrated_system.framework
        
        # Check that advanced vulnerability classifier is initialized
        self.assertIsNotNone(framework.advanced_vulnerability_classifier)
        
        # Check that it has the expected attributes (ensemble classifiers)
        self.assertTrue(hasattr(framework.advanced_vulnerability_classifier, 'rf_classifier'))
        self.assertTrue(hasattr(framework.advanced_vulnerability_classifier, 'cnn_classifier'))

    def test_evidence_collection_and_correlation(self):
        """Test that evidence is properly collected and correlated."""
        # This would test the evidence collection part of the workflow
        # For now, we'll just verify that the evidence collector is initialized
        framework = self.integrated_system.framework
        
        # Check that evidence collector is initialized
        self.assertIsNotNone(framework.evidence_collector)
        
        # In a more comprehensive test, we would check that evidence is actually collected
        # during a scan and that it has the expected structure

    def test_reporting_generation(self):
        """Test that reports are properly generated."""
        # This would test the reporting generation part of the workflow
        # For now, we'll just verify that the reporting system is initialized
        framework = self.integrated_system.framework
        
        # Check that reporting system is initialized
        self.assertIsNotNone(framework.reporting_system)
        
        # In the complete workflow test, we already check that reports are generated
        # This test is more focused on the reporting system itself


class TestMLFuzzingIntegrationWithDifferentTargets(unittest.TestCase):
    """Test ML fuzzing integration with different target configurations."""

    def setUp(self):
        """Set up test fixtures."""
        # Create a temporary directory for test outputs
        self.test_output_dir = tempfile.mkdtemp(prefix="abbh_test_targets_")
        
        # Setup logging for tests
        setup_logging({'level': 'INFO'})
        self.logger = get_logger("test_ml_fuzzing_integration_targets")
        
        # Create a minimal config for testing
        self.config_data = {
            'output': {
                'directory': self.test_output_dir
            },
            'logging': {
                'level': 'INFO'
            },
            'ai_bug_hunter': {},
            'scanner': {},
            'evidence': {},
            'reporting': {},
            'agents': {
                'autonomy': {},
                'tactical': {
                    'idor': {}
                }
            },
            'gradient_guided': {},
            'mutation': {},
            'lstm_gan': {},
            'pcsg': {},
            'rnd': {},
            'drl_fuzzing': {},
            'vulnerability_classifier': {}
        }
        
        # Create a config file
        self.config_file = os.path.join(self.test_output_dir, "test_config.yaml")
        with open(self.config_file, 'w') as f:
            json.dump(self.config_data, f, indent=2)

    def tearDown(self):
        """Clean up after tests."""
        # Clean up temporary directory
        import shutil
        shutil.rmtree(self.test_output_dir, ignore_errors=True)

    def test_workflow_with_custom_target(self):
        """Test workflow with a custom target configuration."""
        # This test would use a different target or configuration
        # For now, we'll just verify that the system can be initialized with different configs
        integrated_system = IntegratedBurpAuto(self.config_file)
        
        # Check that the system initializes correctly
        self.assertIsNotNone(integrated_system)
        self.assertIsNotNone(integrated_system.framework)
        
        # In a real test, we would run a scan with a custom target
        # and verify that it works correctly with the custom configuration


class TestMLFuzzingPerformance(unittest.TestCase):
    """Test performance aspects of the ML fuzzing integration."""

    def setUp(self):
        """Set up test fixtures."""
        # Create a temporary directory for test outputs
        self.test_output_dir = tempfile.mkdtemp(prefix="abbh_test_perf_")
        
        # Setup logging for tests
        setup_logging({'level': 'INFO'})
        self.logger = get_logger("test_ml_fuzzing_performance")
        
        # Create a minimal config for testing
        self.config_data = {
            'output': {
                'directory': self.test_output_dir
            },
            'logging': {
                'level': 'INFO'
            },
            'ai_bug_hunter': {},
            'scanner': {},
            'evidence': {},
            'reporting': {},
            'agents': {
                'autonomy': {},
                'tactical': {
                    'idor': {}
                }
            },
            'gradient_guided': {},
            'mutation': {},
            'lstm_gan': {},
            'pcsg': {},
            'rnd': {},
            'drl_fuzzing': {},
            'vulnerability_classifier': {}
        }
        
        # Create a config file
        self.config_file = os.path.join(self.test_output_dir, "test_config.yaml")
        with open(self.config_file, 'w') as f:
            json.dump(self.config_data, f, indent=2)

    def tearDown(self):
        """Clean up after tests."""
        # Clean up temporary directory
        import shutil
        shutil.rmtree(self.test_output_dir, ignore_errors=True)

    def test_initialization_performance(self):
        """Test that system initialization is within acceptable time limits."""
        import time
        
        start_time = time.time()
        
        # Initialize the integrated system
        integrated_system = IntegratedBurpAuto(self.config_file)
        
        end_time = time.time()
        initialization_time = end_time - start_time
        
        # Check that initialization completes
        self.assertIsNotNone(integrated_system)
        
        # Log initialization time
        self.logger.info(f"System initialization took {initialization_time:.4f} seconds")
        
        # In a real test, we might have a performance threshold
        # For now, we just check that it completes


if __name__ == '__main__':
    # Run the tests
    unittest.main()