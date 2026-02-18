#!/usr/bin/env python3
"""
Test script for the enhanced passive scanner implementation.
This demonstrates the functionality and shows an example AttackVector object.
"""

from abbh.scanner.passive_scanner import PassiveScanner
from abbh.evidence.attack_vector import AttackVector, VulnerabilityType, Confidence, Severity


def test_enhanced_passive_scanner():
    """Test the enhanced passive scanner with sample HTTP interactions."""
    scanner = PassiveScanner()
    
    print("Testing Enhanced Passive Scanner Implementation")
    print("="*80)
    
    # Test case 1: Enhanced SQL Error Detection
    print("Testing Enhanced SQL Error Detection...")
    sql_error_interaction = {
        'request': {
            'method': 'GET',
            'url': 'https://example.com/search?id=1\'',
            'headers': {'User-Agent': 'Test-Agent'},
            'post_data': None
        },
        'response': {
            'status': 200,
            'headers': {'content-type': 'text/html'},
            'body_preview': 'You have an error in your SQL syntax; check the manual that corresponds to your MySQL server version for the right syntax to use near \'\'1\\\'\' at line 1'
        }
    }
    
    findings = scanner.scan(sql_error_interaction)
    print(f"Found {len(findings)} potential vulnerabilities")
    if findings:
        print(f"Example finding: {findings[0].model_dump()}")
        print("\n" + "="*80 + "\n")
    
    # Test case 2: Enhanced Reflected XSS Detection
    print("Testing Enhanced Reflected XSS Detection...")
    xss_interaction = {
        'request': {
            'method': 'GET',
            'url': 'https://example.com/search?q=<script>alert(1)</script>',
            'headers': {'User-Agent': 'Test-Agent'},
            'post_data': None
        },
        'response': {
            'status': 200,
            'headers': {'content-type': 'text/html'},
            'body_preview': '<html><body>You searched for: <script>alert(1)</script></body></html>'
        }
    }
    
    findings = scanner.scan(xss_interaction)
    print(f"Found {len(findings)} potential vulnerabilities")
    if findings:
        print(f"Example finding: {findings[0].model_dump()}")
        print("\n" + "="*80 + "\n")
    
    # Test case 3: Open Redirect Detection
    print("Testing Open Redirect Detection...")
    redirect_interaction = {
        'request': {
            'method': 'GET',
            'url': 'https://example.com/login?redirect=https://malicious.com',
            'headers': {'User-Agent': 'Test-Agent'},
            'post_data': None
        },
        'response': {
            'status': 302,
            'headers': {
                'location': 'https://malicious.com',
                'content-type': 'text/html'
            },
            'body_preview': 'Redirecting to external site'
        }
    }
    
    findings = scanner.scan(redirect_interaction)
    print(f"Found {len(findings)} potential vulnerabilities")
    if findings:
        print(f"Example finding: {findings[0].model_dump()}")
        print("\n" + "="*80 + "\n")
    
    # Test case 4: S3 Bucket Detection
    print("Testing S3 Bucket Detection...")
    s3_interaction = {
        'request': {
            'method': 'GET',
            'url': 'https://example.com/config',
            'headers': {'User-Agent': 'Test-Agent'},
            'post_data': None
        },
        'response': {
            'status': 200,
            'headers': {'content-type': 'text/html'},
            'body_preview': '<script src="https://myapp.s3.amazonaws.com/scripts/app.js"></script>'
        }
    }
    
    findings = scanner.scan(s3_interaction)
    print(f"Found {len(findings)} potential vulnerabilities")
    if findings:
        print(f"Example finding: {findings[0].model_dump()}")
        print("\n" + "="*80 + "\n")
    
    # Test case 5: SSRF Detection
    print("Testing SSRF Detection...")
    ssrf_interaction = {
        'request': {
            'method': 'POST',
            'url': 'https://example.com/import',
            'headers': {'User-Agent': 'Test-Agent'},
            'post_data': '{"url": "http://127.0.1:8080/admin"}'
        },
        'response': {
            'status': 200,
            'headers': {'content-type': 'application/json'},
            'body_preview': '{"status": "imported"}'
        }
    }
    
    findings = scanner.scan(ssrf_interaction)
    print(f"Found {len(findings)} potential vulnerabilities")
    if findings:
        print(f"Example finding: {findings[0].model_dump()}")
        print("\n" + "="*80 + "\n")
    
    # Test case 6: Missing Security Headers Detection
    print("Testing Missing Security Headers Detection...")
    headers_interaction = {
        'request': {
            'method': 'GET',
            'url': 'https://example.com/api/data',
            'headers': {'User-Agent': 'Test-Agent'},
            'post_data': None
        },
        'response': {
            'status': 200,
            'headers': {
                'content-type': 'application/json',
                'server': 'nginx'
            },
            'body_preview': '{"data": "sensitive"}'
        }
    }
    
    findings = scanner.scan(headers_interaction)
    print(f"Found {len(findings)} potential vulnerabilities")
    if findings:
        print(f"Example finding: {findings[0].model_dump()}")
        print("\n" + "="*80 + "\n")
    
    # Test case 7: CORS Misconfiguration
    print("Testing CORS Misconfiguration...")
    cors_interaction = {
        'request': {
            'method': 'GET',
            'url': 'https://api.example.com/data',
            'headers': {'User-Agent': 'Test-Agent'},
            'post_data': None
        },
        'response': {
            'status': 200,
            'headers': {
                'content-type': 'application/json',
                'access-control-allow-origin': '*',
                'access-control-allow-credentials': 'true'
            },
            'body_preview': '{"data": "sensitive"}'
        }
    }
    
    findings = scanner.scan(cors_interaction)
    print(f"Found {len(findings)} potential vulnerabilities")
    if findings:
        print(f"Example finding: {findings[0].model_dump()}")
        print("\n" + "="*80 + "\n")
    
    # Test case 8: Information Disclosure
    print("Testing Information Disclosure...")
    info_disc_interaction = {
        'request': {
            'method': 'GET',
            'url': 'https://example.com/api/users',
            'headers': {'User-Agent': 'Test-Agent'},
            'post_data': None
        },
        'response': {
            'status': 500,
            'headers': {
                'content-type': 'text/html',
                'server': 'Apache/2.41 (Ubuntu) mod_wsgi/4.6.8 Python/3.8.10',
                'x-powered-by': 'Express'
            },
            'body_preview': '''Traceback (most recent call last):
  File "/app/server.py", line 45, in get_users
    cursor.execute(query)
 psycopg2.ProgrammingError: syntax error at or near "FROM"
LINE 1: SELECT * FROMWHERE id = 1
                       ^
'''
        }
    }
    
    findings = scanner.scan(info_disc_interaction)
    print(f"Found {len(findings)} potential vulnerabilities")
    if findings:
        print(f"Example finding: {findings[0].model_dump()}")
        print("\n" + "="*80 + "\n")


def demonstrate_attack_vector():
    """Demonstrate a typical AttackVector object generated by the enhanced passive scanner."""
    print("Example AttackVector object generated by enhanced passive scanner:")
    print("="*80)
    
    example_vector = AttackVector(
        vulnerability_type=VulnerabilityType.SQL_INJECTION,
        http_method="GET",
        url="https://example.com/search?id=1'",
        parameter="id",
        evidence="SQL error message found: You have an error in your SQL syntax",
        confidence=Confidence.HIGH,
        severity=Severity.HIGH,
        description="A potential SQL injection vulnerability was detected. The response contains a SQL error message: 'You have an error in your SQL syntax'. This indicates that the application is exposing internal database errors, which could aid attackers in crafting SQL injection payloads.",
        recommendation="Implement proper error handling to prevent database error messages from being exposed to users. Use generic error messages for production environments and log detailed errors on the server side only."
    )
    
    print(f"Vulnerability Type: {example_vector.vulnerability_type}")
    print(f"HTTP Method: {example_vector.http_method}")
    print(f"URL: {example_vector.url}")
    print(f"Parameter: {example_vector.parameter}")
    print(f"Evidence: {example_vector.evidence}")
    print(f"Confidence: {example_vector.confidence}")
    print(f"Severity: {example_vector.severity}")
    print(f"Description: {example_vector.description}")
    print(f"Recommendation: {example_vector.recommendation}")
    print("\nFull model dump:")
    print(example_vector.model_dump_json(indent=2))


if __name__ == "__main__":
    print("Testing Enhanced Passive Scanner Implementation")
    print("="*80)
    
    test_enhanced_passive_scanner()
    demonstrate_attack_vector()
    
    print("\n" + "="*80)
    print("ENHANCED PASSIVE SCANNER TEST COMPLETED")
    print("="*80)