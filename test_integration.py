"""
Integration test for the Risk-Based Payload System with Active Scanner
"""
import asyncio
import sys
import os

# Add the project root to the Python path to allow imports
sys.path.insert(0, os.path.abspath('.'))

from abbh.scanner.active_scanner import ActiveScanner
from abbh.evidence.attack_vector import AttackVector, VulnerabilityType, Confidence, Severity
from pydantic import HttpUrl


def test_active_scanner_integration():
    """Test the integration between active scanner and risk-based payload system"""
    # Create an active scanner instance
    scanner = ActiveScanner()
    
    # Verify that the risk-based payload system was initialized
    assert hasattr(scanner, 'risk_payload_system'), "Risk-based payload system should be initialized"
    print("✓ Risk-based payload system is integrated with ActiveScanner")
    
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
    
    # Test that we can get payloads for this vulnerability type
    payloads = scanner._get_vulnerability_type_payloads(test_finding.vulnerability_type)
    print(f"✓ Retrieved {len(payloads)} payloads for {test_finding.vulnerability_type}")
    
    # Test risk filtering
    safe_payloads, blocked_payloads = scanner.risk_payload_system.filter_payloads_by_risk(
        payloads, str(test_finding.url), str(test_finding.vulnerability_type).lower().replace('vulnerabilitytype.', '')
    )
    
    print(f"✓ Risk filtering on dev environment: {len(safe_payloads)} safe, {len(blocked_payloads)} blocked")
    
    # Test with production environment - should block more
    safe_payloads_prod, blocked_payloads_prod = scanner.risk_payload_system.filter_payloads_by_risk(
        payloads, "https://www.example.com/search", str(test_finding.vulnerability_type).lower().replace('vulnerabilitytype.', '')
    )
    
    print(f"✓ Risk filtering on prod environment: {len(safe_payloads_prod)} safe, {len(blocked_payloads_prod)} blocked")
    
    # Production should block more than development
    assert len(blocked_payloads_prod) >= len(blocked_payloads), "Production should block more payloads than development"
    
    print("✓ Active scanner integration test passed")


async def main():
    """Run integration tests"""
    print("Testing Risk-Based Payload System Integration with Active Scanner...")
    
    test_active_scanner_integration()
    
    print("\n✓ Integration test passed! Risk-Based Payload System is properly integrated with Active Scanner.")


if __name__ == "__main__":
    asyncio.run(main())