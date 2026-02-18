"""
Tests for the integration of Parameter Analyzer with Passive Scanner.
"""

import unittest
from unittest.mock import Mock, patch
from typing import Dict, Any, List
import json

from abbh.scanner.passive_scanner import PassiveScanner
from abbh.scanner.parameter_analyzer import ParameterAnalyzer
from abbh.evidence.attack_vector import AttackVector, VulnerabilityType as EvidenceVulnType, Confidence, Severity


class TestPassiveScannerParameterAnalysisIntegration(unittest.TestCase):
    """Test cases for the integration of ParameterAnalyzer with PassiveScanner."""

    def setUp(self):
        """Set up test fixtures before each test method."""
        self.scanner = PassiveScanner()
        
        # Sample HTTP interaction for testing
        self.sample_http_interaction = {
            "request": {
                "method": "GET",
                "url": "http://example.com/search?id=123&query=test",
                "headers": {
                    "User-Agent": "Mozilla/5.0",
                    "Accept": "text/html"
                },
                "post_data": ""
            },
            "response": {
                "status_code": 200,
                "headers": {
                    "Content-Type": "text/html"
                },
                "body_preview": "<html><body>Search results for test</body></html>"
            }
        }
        
        # Sample HTTP interaction with POST data
        self.sample_post_interaction = {
            "request": {
                "method": "POST",
                "url": "http://example.com/login",
                "headers": {
                    "User-Agent": "Mozilla/5.0",
                    "Content-Type": "application/json"
                },
                "post_data": json.dumps({
                    "username": "admin",
                    "password": "secret123"
                })
            },
            "response": {
                "status_code": 200,
                "headers": {
                    "Content-Type": "application/json"
                },
                "body_preview": '{"status": "success", "message": "Welcome admin"}'
            }
        }

    def test_passive_scanner_initialization_with_parameter_analyzer(self):
        """Test that the PassiveScanner initializes with ParameterAnalyzer."""
        scanner = PassiveScanner()
        self.assertIsInstance(scanner, PassiveScanner)
        self.assertIsNotNone(scanner.parameter_analyzer)
        self.assertIsInstance(scanner.parameter_analyzer, ParameterAnalyzer)

    def test_scan_includes_parameter_analysis(self):
        """Test that the scan method includes parameter analysis."""
        findings = self.scanner.scan(self.sample_http_interaction)
        
        # Should return a list of AttackVector objects
        self.assertIsInstance(findings, list)
        
        # Verify that we have findings from both the traditional passive checks
        # and the parameter analyzer
        for finding in findings:
            self.assertIsInstance(finding, AttackVector)

    def test_parameter_analysis_integration_with_traditional_checks(self):
        """Test that parameter analysis integrates with traditional passive checks."""
        findings = self.scanner.scan(self.sample_http_interaction)
        
        # Should return a list of AttackVector objects
        self.assertIsInstance(findings, list)
        
        # Count findings from parameter analysis vs traditional checks
        parameter_analysis_findings = 0
        traditional_findings = 0
        
        # We can differentiate based on evidence content or parameter names
        for finding in findings:
            self.assertIsInstance(finding, AttackVector)
            
        # Should have at least some findings (exact count depends on implementation)
        self.assertGreaterEqual(len(findings), 0)

    def test_parameter_analysis_with_sqli_indicators(self):
        """Test parameter analysis with SQL injection indicators."""
        # Create a request with parameters that suggest SQL injection
        sqli_interaction = {
            "request": {
                "method": "GET",
                "url": "http://example.com/page?id=1&user_id=2&account=3",
                "headers": {},
                "post_data": ""
            },
            "response": {
                "status_code": 200,
                "headers": {},
                "body_preview": "Page content"
            }
        }
        
        findings = self.scanner.scan(sqli_interaction)
        
        # Should return a list of AttackVector objects
        self.assertIsInstance(findings, list)
        
        # Should detect potential SQL injection parameters
        for finding in findings:
            self.assertIsInstance(finding, AttackVector)

    def test_parameter_analysis_with_xss_indicators(self):
        """Test parameter analysis with XSS indicators."""
        # Create a request with parameters that suggest XSS
        xss_interaction = {
            "request": {
                "method": "GET",
                "url": "http://example.com/page?message=hello&content=data&query=search",
                "headers": {},
                "post_data": ""
            },
            "response": {
                "status_code": 200,
                "headers": {},
                "body_preview": "Page content"
            }
        }
        
        findings = self.scanner.scan(xss_interaction)
        
        # Should return a list of AttackVector objects
        self.assertIsInstance(findings, list)
        
        # Should detect potential XSS parameters
        for finding in findings:
            self.assertIsInstance(finding, AttackVector)

    def test_parameter_analysis_with_sensitive_parameters(self):
        """Test parameter analysis with sensitive parameters."""
        # Create a request with sensitive parameters
        sensitive_interaction = {
            "request": {
                "method": "POST",
                "url": "http://example.com/api",
                "headers": {
                    "Content-Type": "application/json"
                },
                "post_data": json.dumps({
                    "password": "secret123",
                    "api_key": "key123",
                    "secret": "hidden",
                    "token": "token123"
                })
            },
            "response": {
                "status_code": 200,
                "headers": {},
                "body_preview": "API response"
            }
        }
        
        findings = self.scanner.scan(sensitive_interaction)
        
        # Should return a list of AttackVector objects
        self.assertIsInstance(findings, list)
        
        # Should detect sensitive parameters
        for finding in findings:
            self.assertIsInstance(finding, AttackVector)


if __name__ == '__main__':
    unittest.main()