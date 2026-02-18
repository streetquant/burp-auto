#!/usr/bin/env python3
"""
Demo script showcasing the AI Bug Hunter capabilities
"""
import asyncio
import sys
from pathlib import Path
import logging

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def demo_basic_scan():
    """Demonstrate basic AI Bug Hunter scanning"""
    logger.info("=== AI Bug Hunter Basic Scan Demo ===")
    
    try:
        from abbh.ai_bug_hunter import run_quick_scan
        
        # Target for demonstration
        target = "http://testphp.vulnweb.com/"
        
        logger.info(f"Scanning target: {target}")
        
        # Run quick scan
        findings = run_quick_scan(target)
        
        logger.info(f"Scan completed. Found {len(findings)} vulnerabilities:")
        
        # Display findings
        for i, finding in enumerate(findings, 1):
            print(f"\n{i}. {finding.vulnerability_type.value}")
            print(f"   URL: {finding.url}")
            print(f"   Parameter: {finding.parameter}")
            print(f"   Severity: {finding.severity.value}")
            print(f"   Confidence: {finding.confidence.value}")
            print(f"   Evidence: {finding.evidence}")
        
        return findings
        
    except Exception as e:
        logger.error(f"Error during basic scan demo: {e}")
        return []


async def demo_advanced_scan():
    """Demonstrate advanced AI Bug Hunter scanning with custom configuration"""
    logger.info("=== AI Bug Hunter Advanced Scan Demo ===")
    
    try:
        from abbh.ai_bug_hunter import AIBugHunterInterface
        
        # Custom configuration for advanced scan
        config = {
            'llm': {
                'provider': 'gemini',
                'model': 'gemini-2.5-pro-latest',
                'max_tokens': 8192,
                'temperature': 0.7
            },
            'scanning': {
                'max_concurrent_requests': 15,
                'request_delay': 0.05,
                'timeout': 30,
                'respect_robots': True
            },
            'exploitation': {
                'max_payloads_per_target': 25,
                'rate_limiting': {
                    'requests_per_minute': 100
                },
                'safety': {
                    'validate_payloads': True,
                    'allow_dangerous_payloads': False,
                    'scope_only': True
                }
            },
            'storage': {
                'evidence_directory': './output/evidence',
                'reports_directory': './output/reports'
            }
        }
        
        # Initialize the AI Bug Hunter
        hunter = AIBugHunterInterface(config)
        
        # Target for demonstration
        target = "http://testphp.vulnweb.com/"
        
        logger.info(f"Performing advanced scan on: {target}")
        logger.info("Configuration:")
        logger.info(f"  - Max concurrent requests: {config['scanning']['max_concurrent_requests']}")
        logger.info(f"  - Request delay: {config['scanning']['request_delay']}s")
        logger.info(f"  - Max payloads per target: {config['exploitation']['max_payloads_per_target']}")
        
        # Hunt for bugs with advanced settings
        findings = await hunter.hunt_bugs(
            target_url=target,
            max_pages=50,
            aggressive_mode=True
        )
        
        logger.info(f"Advanced scan completed. Found {len(findings)} vulnerabilities:")
        
        # Categorize findings by severity
        severity_counts = {}
        for finding in findings:
            severity = finding.severity.value
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        print("\nSeverity Summary:")
        for severity, count in severity_counts.items():
            print(f"  {severity.capitalize()}: {count}")
        
        # Display top findings
        print("\nTop Findings:")
        for i, finding in enumerate(findings[:10], 1):  # Show first 10 findings
            print(f"\n{i}. {finding.vulnerability_type.value}")
            print(f"   URL: {finding.url}")
            print(f"   Parameter: {finding.parameter}")
            print(f"   Severity: {finding.severity.value}")
            print(f"   Confidence: {finding.confidence.value}")
            print(f"   Evidence: {finding.evidence[:100]}...")
        
        # Generate report
        if findings:
            report_path = await hunter.generate_report(findings, 'json')
            logger.info(f"Report saved to: {report_path}")
        
        return findings
        
    except Exception as e:
        logger.error(f"Error during advanced scan demo: {e}")
        import traceback
        traceback.print_exc()
        return []


async def demo_hypothesis_engine():
    """Demonstrate the hypothesis engine capabilities"""
    logger.info("=== AI Bug Hunter Hypothesis Engine Demo ===")
    
    try:
        from abbh.ai_bug_hunter.hypothesis_engine import HypothesisEngine, VulnerabilityHypothesis, VulnerabilityType, Severity
        from abbh.integrations.llm.gemini_client import GeminiClient
        from abbh.intelligence.cve_lookup import CVELookupService
        
        # Initialize components
        gemini_client = GeminiClient({})
        cve_service = CVELookupService()
        hypothesis_engine = HypothesisEngine(gemini_client, cve_service)
        
        # Mock response data for demonstration
        mock_response = {
            'status_code': 200,
            'headers': {
                'Server': 'Apache/2.4.7 (Ubuntu)',
                'X-Powered-By': 'PHP/5.5.9-1ubuntu4.29'
            },
            'body': '''
            <html>
            <head><title>Test PHP Site</title></head>
            <body>
            <h1>Welcome to Test Site</h1>
            <form action="/search.php" method="GET">
                <input type="text" name="q" placeholder="Search...">
                <input type="submit" value="Search">
            </form>
            <a href="/listproducts.php?cat=1">Products</a>
            <a href="/item.php?id=1">Item Details</a>
            </body>
            </html>
            '''
        }
        
        # Technologies detected
        technologies = ['Apache', 'PHP', 'Ubuntu']
        
        # Parameters detected
        parameters = [
            {'name': 'q', 'type': 'text'},
            {'name': 'cat', 'type': 'numeric'},
            {'name': 'id', 'type': 'numeric'}
        ]
        
        logger.info("Forming hypotheses based on mock response data...")
        
        # Form hypotheses
        hypotheses = await hypothesis_engine.form_hypotheses(
            url="http://testphp.vulnweb.com/",
            response=mock_response,
            technologies=technologies,
            parameters=parameters
        )
        
        logger.info(f"Formed {len(hypotheses)} hypotheses:")
        
        # Display hypotheses
        for i, hypothesis in enumerate(hypotheses, 1):
            print(f"\n{i}. {hypothesis.vulnerability_type.value}")
            print(f"   URL: {hypothesis.url}")
            print(f"   Parameter: {hypothesis.parameter}")
            print(f"   Confidence: {hypothesis.confidence:.2f}")
            print(f"   Priority: {hypothesis.test_priority}")
            print(f"   Reasoning: {hypothesis.reasoning}")
            print(f"   Attack Vectors: {', '.join(hypothesis.attack_vectors[:3])}")
        
        return hypotheses
        
    except Exception as e:
        logger.error(f"Error during hypothesis engine demo: {e}")
        import traceback
        traceback.print_exc()
        return []


async def demo_payload_generation():
    """Demonstrate advanced payload generation capabilities"""
    logger.info("=== AI Bug Hunter Payload Generation Demo ===")
    
    try:
        from abbh.ai_bug_hunter.advanced_payload_generator import AdvancedPayloadGenerator, PayloadType
        from abbh.integrations.llm.gemini_client import GeminiClient
        
        # Initialize components
        gemini_client = GeminiClient({})
        payload_generator = AdvancedPayloadGenerator(gemini_client)
        
        # Context for payload generation
        context = {
            'technology': 'PHP',
            'parameter': 'id',
            'param_type': 'numeric',
            'method': 'GET',
            'vulnerability_type': 'SQL_INJECTION'
        }
        
        logger.info("Generating contextual SQL injection payloads...")
        
        # Generate contextual payloads
        contextual_payloads = await payload_generator.generate_contextual_payload(
            PayloadType.SQL_INJECTION,
            context
        )
        
        logger.info(f"Generated {len(contextual_payloads)} contextual payloads:")
        for i, payload in enumerate(contextual_payloads[:10], 1):  # Show first 10
            print(f"  {i}. {payload}")
        
        # Generate advanced payloads
        logger.info("\nGenerating advanced XSS payloads...")
        advanced_payloads = await payload_generator.generate_advanced_payload(
            PayloadType.CROSS_SITE_SCRIPTING,
            "http://testphp.vulnweb.com/",
            "q"
        )
        
        logger.info(f"Generated {len(advanced_payloads)} advanced XSS payloads:")
        for i, payload in enumerate(advanced_payloads[:10], 1):  # Show first 10
            print(f"  {i}. {payload}")
        
        return contextual_payloads, advanced_payloads
        
    except Exception as e:
        logger.error(f"Error during payload generation demo: {e}")
        import traceback
        traceback.print_exc()
        return [], []


async def main():
    """Main demo function"""
    logger.info("Starting AI Bug Hunter Demo")
    logger.info("=" * 50)
    
    try:
        # Run all demos
        print("\n" + "="*60)
        basic_findings = await demo_basic_scan()
        print("\n" + "="*60)
        advanced_findings = await demo_advanced_scan()
        print("\n" + "="*60)
        hypotheses = await demo_hypothesis_engine()
        print("\n" + "="*60)
        contextual_payloads, advanced_payloads = await demo_payload_generation()
        
        # Summary
        print("\n" + "="*60)
        print("AI BUG HUNTER DEMO SUMMARY")
        print("="*60)
        print(f"Basic scan found: {len(basic_findings)} vulnerabilities")
        print(f"Advanced scan found: {len(advanced_findings)} vulnerabilities")
        print(f"Hypothesis engine formed: {len(hypotheses)} hypotheses")
        print(f"Generated: {len(contextual_payloads)} contextual payloads")
        print(f"Generated: {len(advanced_payloads)} advanced payloads")
        print("\nDemo completed successfully!")
        
    except KeyboardInterrupt:
        logger.info("Demo interrupted by user")
        sys.exit(130)
    except Exception as e:
        logger.error(f"Unexpected error during demo: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())