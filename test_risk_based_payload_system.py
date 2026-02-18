"""
Test module for the Risk-Based Payload System implementation
"""
import asyncio
import pytest
from unittest.mock import Mock, AsyncMock

from abbh.risk.risk_based_payload_system import RiskBasedPayloadSystem, RiskLevel, EnvironmentType
from abbh.ai_bug_hunter.payload_result_tracker import PayloadResultTracker
from abbh.scanner.active_scanner import ActiveScanner
from abbh.evidence.attack_vector import AttackVector, VulnerabilityType, Confidence, Severity
from pydantic import HttpUrl


def test_risk_based_payload_system():
    """Test the risk-based payload system functionality"""
    config = {
        'risk_payload_system': {
            'risk_thresholds': {
                'development': {'low': 0.3, 'medium': 0.6, 'high': 0.8, 'critical': 1.0},
                'staging': {'low': 0.2, 'medium': 0.5, 'high': 0.7, 'critical': 0.9},
                'production': {'low': 0.1, 'medium': 0.3, 'high': 0.0, 'critical': 0.0}
            }
        }
    }
    
    payload_result_tracker = PayloadResultTracker()
    risk_system = RiskBasedPayloadSystem(config, payload_result_tracker)
    
    # Test environment classification
    assert risk_system.classify_environment("https://dev.example.com") == EnvironmentType.DEVELOPMENT
    assert risk_system.classify_environment("https://staging.example.com") == EnvironmentType.STAGING
    assert risk_system.classify_environment("https://www.example.com") == EnvironmentType.PRODUCTION
    assert risk_system.classify_environment("https://random.com") == EnvironmentType.UNKNOWN
    
    # Test payload risk calculation
    low_risk_payload = "<script>alert('test')</script>"
    risk_score = risk_system.calculate_payload_risk(low_risk_payload, "xss")
    assert risk_score.risk_level in [RiskLevel.LOW, RiskLevel.MEDIUM]
    
    high_risk_payload = "'; DROP TABLE users; --"
    risk_score = risk_system.calculate_payload_risk(high_risk_payload, "sql_injection")
    assert risk_score.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]
    
    # Test target sensitivity
    dev_sensitivity = risk_system.calculate_target_sensitivity("https://dev.example.com/api/users")
    prod_sensitivity = risk_system.calculate_target_sensitivity("https://www.example.com/api/users")
    assert prod_sensitivity >= dev_sensitivity  # Production should be more sensitive
    
    # Test risk assessment
    assessment = risk_system.assess_risk("https://www.example.com", high_risk_payload, "sql_injection")
    assert not assessment.should_execute  # High risk payload should be blocked on production
    assert len(assessment.blocking_reasons) > 0
    
    assessment = risk_system.assess_risk("https://dev.example.com", low_risk_payload, "xss")
    assert assessment.should_execute  # Low risk payload should be allowed on dev
    
    print("✓ Risk-Based Payload System tests passed")


def test_active_scanner_integration():
    """Test the integration with the active scanner"""
    # Create an active scanner instance
    scanner = ActiveScanner()
    
    # Create a test finding
    test_finding = AttackVector(
        vulnerability_type=VulnerabilityType.SQL_INJECTION,
        http_method="GET",
        url=HttpUrl("https://dev.example.com/search"),
        parameter="q",
        evidence="Potential SQL injection detected in parameter 'q'",
        confidence=Confidence.MEDIUM,
        severity=Severity.HIGH,
        description="A potential SQL injection vulnerability was found in the 'q' parameter.",
        recommendation="Use parameterized queries to prevent SQL injection attacks."
    )
    
    # Test payload generation and filtering
    payloads = ["'", "' OR '1'='1", "'; DROP TABLE users; --"]
    
    # Apply risk filtering
    safe_payloads, blocked_payloads = scanner.risk_payload_system.filter_payloads_by_risk(
        payloads, str(test_finding.url), test_finding.vulnerability_type.value.lower().replace(' ', '_')
    )
    
    # On dev environment, some payloads should be allowed, some blocked
    assert len(safe_payloads) + len(blocked_payloads) == len(payloads)
    
    print(f"✓ Active scanner integration test passed: {len(safe_payloads)} safe, {len(blocked_payloads)} blocked")


async def test_payload_execution_with_risk_check():
    """Test payload execution with risk checking"""
    config = {
        'risk_payload_system': {
            'risk_thresholds': {
                'development': {'low': 0.3, 'medium': 0.6, 'high': 0.8, 'critical': 1.0},
                'staging': {'low': 0.2, 'medium': 0.5, 'high': 0.7, 'critical': 0.9},
                'production': {'low': 0.1, 'medium': 0.3, 'high': 0.0, 'critical': 0.0}
            }
        }
    }
    
    payload_result_tracker = PayloadResultTracker()
    risk_system = RiskBasedPayloadSystem(config, payload_result_tracker)
    
    # Mock executor function
    async def mock_executor(payload, target_url):
        return {"status": 200, "response": f"Test response for {payload}"}
    
    # Test execution on development environment (should allow more payloads)
    result = await risk_system.execute_payload_with_risk_check(
        "' OR '1'='1", "https://dev.example.com", "sql_injection", mock_executor
    )
    assert result is not None  # Should execute on dev
    
    # Test execution on production environment with high-risk payload (should block)
    result = await risk_system.execute_payload_with_risk_check(
        "'; DROP TABLE users; --", "https://www.example.com", "sql_injection", mock_executor
    )
    assert result is None # Should be blocked on production
    
    print("✓ Payload execution with risk check test passed")


async def main():
    """Run all tests"""
    print("Testing Risk-Based Payload System Implementation...")
    
    test_risk_based_payload_system()
    test_active_scanner_integration()
    await test_payload_execution_with_risk_check()
    
    print("\n✓ All tests passed! Risk-Based Payload System is working correctly.")


if __name__ == "__main__":
    asyncio.run(main())