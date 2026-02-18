#!/usr/bin/env python3
"""
Test script for the Active Scanner implementation.
This demonstrates the functionality and shows how the ActiveScanner
integrates with passive findings as input.
"""
import asyncio
from abbh.scanner.active_scanner import ActiveScanner
from abbh.evidence.attack_vector import AttackVector, VulnerabilityType, Confidence, Severity
from pydantic import HttpUrl


def test_active_scanner():
    """Test the active scanner with example passive findings."""
    print("Testing Active Scanner Implementation")
    print("="*80)
    
    # Create some example passive findings
    example_findings = [
        AttackVector(
            vulnerability_type=VulnerabilityType.SQL_INJECTION,
            http_method="GET",
            url=HttpUrl("https://httpbin.org/get"),
            parameter="test",
            evidence="Potential SQL injection detected in parameter 'test'",
            confidence=Confidence.MEDIUM,
            severity=Severity.HIGH,
            description="A potential SQL injection vulnerability was found in the 'test' parameter.",
            recommendation="Use parameterized queries to prevent SQL injection attacks."
        ),
        AttackVector(
            vulnerability_type=VulnerabilityType.CROSS_SITE_SCRIPTING,
            http_method="GET",
            url=HttpUrl("https://httpbin.org/get"),
            parameter="input",
            evidence="Potential XSS detected in parameter 'input'",
            confidence=Confidence.LOW,
            severity=Severity.MEDIUM,
            description="A potential Cross-Site Scripting vulnerability was found in the 'input' parameter.",
            recommendation="Implement proper input validation and output encoding."
        )
    ]
    
    print(f"Created {len(example_findings)} example passive findings")
    for i, finding in enumerate(example_findings):
        print(f"  {i+1}. {finding.vulnerability_type} in parameter '{finding.parameter}'")
    
    print("\n" + "="*80)
    print("Testing Active Scanner with passive findings as input...")
    
    # Test the active scanner
    async def run_test():
        scanner = ActiveScanner()
        results = await scanner.scan(example_findings)
        
        print(f"Active scanning completed. Found {len(results)} confirmed vulnerabilities:")
        for i, result in enumerate(results):
            print(f"  {i+1}. {result.vulnerability_type}")
            print(f"     URL: {result.url}")
            print(f"     Parameter: {result.parameter}")
            print(f"     Confidence: {result.confidence}")
            print(f"     Severity: {result.severity}")
            print(f"     Evidence: {result.evidence}")
            print()
        
        return results
    
    # Run the async test
    results = asyncio.run(run_test())
    
    print("="*80)
    print("ACTIVE SCANNER TEST COMPLETED")
    print(f"Input findings: {len(example_findings)}")
    print(f"Confirmed vulnerabilities: {len(results)}")
    print("="*80)


def demonstrate_integration():
    """Demonstrate how the ActiveScanner integrates with the AttackVector model."""
    print("\nDemonstrating Active Scanner Integration with AttackVector Model:")
    print("="*80)
    
    # Show how the ActiveScanner accepts AttackVector objects as input
    print("1. Passive scanner outputs AttackVector objects:")
    print("   - These represent potential vulnerabilities found during passive analysis")
    print("   - Each object contains detailed information about the finding")
    
    print("\n2. Active scanner accepts these AttackVector objects as input:")
    print("   - It uses the information to create targeted active tests")
    print("   - It generates appropriate payloads based on vulnerability type")
    print("   - It executes tests and analyzes responses")
    
    print("\n3. Active scanner outputs confirmed AttackVector objects:")
    print("   - These represent vulnerabilities that were confirmed via active testing")
    print("   - Each object contains updated confidence and evidence based on active testing")
    
    print("\n4. Example AttackVector structure:")
    example = AttackVector(
        vulnerability_type=VulnerabilityType.SQL_INJECTION,
        http_method="GET",
        url=HttpUrl("https://example.com/test"),
        parameter="id",
        evidence="Confirmed via active testing with payload: ' OR '1'='1",
        confidence=Confidence.HIGH,
        severity=Severity.HIGH,
        description="A confirmed SQL injection vulnerability was detected.",
        recommendation="Use parameterized queries to prevent SQL injection attacks."
    )
    
    print(f"   - Vulnerability Type: {example.vulnerability_type}")
    print(f"   - HTTP Method: {example.http_method}")
    print(f"   - URL: {example.url}")
    print(f"   - Parameter: {example.parameter}")
    print(f"   - Evidence: {example.evidence}")
    print(f"   - Confidence: {example.confidence}")
    print(f"   - Severity: {example.severity}")
    print(f"   - Description: {example.description}")
    print(f"   - Recommendation: {example.recommendation}")


if __name__ == "__main__":
    test_active_scanner()
    demonstrate_integration()