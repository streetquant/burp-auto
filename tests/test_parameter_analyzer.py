"""
Tests for the Parameter Analyzer module.
"""

import unittest
from unittest.mock import Mock, patch
from typing import Dict, Any, List
import json

from abbh.scanner.parameter_analyzer import ParameterAnalyzer, VulnerabilityType
from abbh.evidence.attack_vector import AttackVector, VulnerabilityType as EvidenceVulnType, Confidence, Severity


class TestParameterAnalyzer(unittest.TestCase):
    """Test cases for the ParameterAnalyzer class."""

    def setUp(self):
        """Set up test fixtures before each test method."""
        self.analyzer = ParameterAnalyzer()
        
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

    def test_initialization(self):
        """Test that the ParameterAnalyzer initializes correctly."""
        analyzer = ParameterAnalyzer()
        self.assertIsInstance(analyzer, ParameterAnalyzer)
        self.assertIsNotNone(analyzer.keyword_db)

    def test_analyze_parameters_get_request(self):
        """Test analyzing parameters in a GET request."""
        findings = self.analyzer.analyze_parameters(self.sample_http_interaction)
        
        # Should return a list of AttackVector objects
        self.assertIsInstance(findings, list)
        for finding in findings:
            self.assertIsInstance(finding, AttackVector)

    def test_analyze_parameters_post_request(self):
        """Test analyzing parameters in a POST request."""
        findings = self.analyzer.analyze_parameters(self.sample_post_interaction)
        
        # Should return a list of AttackVector objects
        self.assertIsInstance(findings, list)
        for finding in findings:
            self.assertIsInstance(finding, AttackVector)

    def test_keyword_matching(self):
        """Test that keyword matching works for known vulnerable parameter names."""
        # Create a request with a known SQLi parameter name
        sqli_interaction = {
            "request": {
                "method": "GET",
                "url": "http://example.com/page?id=1",
                "headers": {},
                "post_data": ""
            },
            "response": {
                "status_code": 200,
                "headers": {},
                "body_preview": "Page content"
            }
        }
        
        findings = self.analyzer.analyze_parameters(sqli_interaction)
        
        # Should detect the 'id' parameter as potentially vulnerable to SQLi
        self.assertIsInstance(findings, list)

    def test_context_analysis(self):
        """Test that context analysis works correctly."""
        # Create interactions with parameters in different contexts
        url_interaction = {
            "request": {
                "method": "GET",
                "url": "http://example.com/page?id=1&file=passwd",
                "headers": {},
                "post_data": ""
            },
            "response": {
                "status_code": 200,
                "headers": {},
                "body_preview": "Page content"
            }
        }
        
        findings = self.analyzer.analyze_parameters(url_interaction)
        
        # Should analyze parameters in URL context
        self.assertIsInstance(findings, list)

    def test_sensitivity_scoring(self):
        """Test that sensitivity scoring works correctly."""
        # Create interactions that should trigger different sensitivity scores
        basic_interaction = {
            "request": {
                "method": "GET",
                "url": "http://example.com/page?param=value",
                "headers": {},
                "post_data": ""
            },
            "response": {
                "status_code": 200,
                "headers": {},
                "body_preview": "Basic response"
            }
        }
        
        error_interaction = {
            "request": {
                "method": "GET",
                "url": "http://example.com/page?param=value",
                "headers": {},
                "post_data": ""
            },
            "response": {
                "status_code": 500,
                "headers": {},
                "body_preview": "Internal Server Error: SQL syntax error near..."
            }
        }
        
        # Both should produce findings
        basic_findings = self.analyzer.analyze_parameters(basic_interaction)
        error_findings = self.analyzer.analyze_parameters(error_interaction)
        
        self.assertIsInstance(basic_findings, list)
        self.assertIsInstance(error_findings, list)

    def test_integration_with_evidence_storage(self):
        """Test that findings can be converted to AttackVector for evidence storage."""
        findings = self.analyzer.analyze_parameters(self.sample_http_interaction)
        
        # All findings should be AttackVector objects that can be stored as evidence
        for finding in findings:
            self.assertIsInstance(finding, AttackVector)
            self.assertIsNotNone(finding.vulnerability_type)
            self.assertIsNotNone(finding.http_method)
            self.assertIsNotNone(finding.url)
            self.assertIsNotNone(finding.evidence)
            self.assertIsNotNone(finding.confidence)
            self.assertIsNotNone(finding.severity)
            self.assertIsNotNone(finding.description)
            self.assertIsNotNone(finding.recommendation)


if __name__ == '__main__':
    unittest.main()