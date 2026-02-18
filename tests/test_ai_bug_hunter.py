"""
Test script for AI Bug Hunter components
"""
import asyncio
import sys
from pathlib import Path
import logging

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_ai_bug_hunter_components():
    """Test AI Bug Hunter components"""
    logger.info("Testing AI Bug Hunter components...")
    
    try:
        # Test importing core components
        from abbh.ai_bug_hunter import AIBugHunterInterface
        from abbh.ai_bug_hunter.advanced_payload_generator import AdvancedPayloadGenerator, PayloadType
        from abbh.ai_bug_hunter.hypothesis_engine import HypothesisEngine, VulnerabilityHypothesis
        from abbh.ai_bug_hunter.exploit_engine import ExploitEngine, ExploitResult
        from abbh.evidence.attack_vector import AttackVector, VulnerabilityType, Confidence, Severity
        
        logger.info("✓ All AI Bug Hunter components imported successfully")
        
        # Test creating instances
        config = {
            'llm': {
                'provider': 'gemini',
                'model': 'gemini-2.5-pro-latest',
                'max_tokens': 8192,
                'temperature': 0.7
            },
            'storage': {
                'evidence_directory': './output/evidence',
                'reports_directory': './output/reports'
            }
        }
        
        # Test AIBugHunterInterface
        hunter = AIBugHunterInterface(config)
        logger.info("✓ AIBugHunterInterface created successfully")
        
        # Test creating a simple hypothesis
        hypothesis = VulnerabilityHypothesis(
            url="http://testphp.vulnweb.com/",
            parameter="id",
            vulnerability_type=VulnerabilityType.SQL_INJECTION,
            confidence=0.8,
            reasoning="Parameter 'id' is commonly associated with SQL injection vulnerabilities",
            attack_vectors=["' OR '1'='1", "' UNION SELECT NULL--"],
            severity_estimate=Severity.HIGH,
            test_priority=9
        )
        logger.info("✓ VulnerabilityHypothesis created successfully")
        
        # Test creating an attack vector
        attack_vector = AttackVector(
            vulnerability_type=VulnerabilityType.SQL_INJECTION,
            http_method="GET",
            url="http://testphp.vulnweb.com/",
            parameter="id",
            evidence="Parameter 'id' is vulnerable to SQL injection",
            confidence=Confidence.HIGH,
            severity=Severity.HIGH,
            description="SQL injection vulnerability detected in parameter 'id'",
            recommendation="Use parameterized queries to prevent SQL injection"
        )
        attack_vector.source = "test"
        logger.info("✓ AttackVector created successfully")
        
        logger.info("All AI Bug Hunter component tests passed!")
        return True
        
    except Exception as e:
        logger.error(f"Error testing AI Bug Hunter components: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_payload_generation():
    """Test payload generation capabilities"""
    logger.info("Testing payload generation...")
    
    try:
        from abbh.ai_bug_hunter.advanced_payload_generator import AdvancedPayloadGenerator, PayloadType
        from abbh.integrations.llm.gemini_client import GeminiClient
        
        # Create a mock config
        config = {}
        gemini_client = GeminiClient(config)
        
        # Create payload generator
        payload_generator = AdvancedPayloadGenerator(gemini_client)
        logger.info("✓ AdvancedPayloadGenerator created successfully")
        
        # Test generating contextual payloads
        context = {
            'technology': 'PHP',
            'parameter': 'id',
            'param_type': 'numeric',
            'method': 'GET'
        }
        
        payloads = await payload_generator.generate_contextual_payload(
            PayloadType.SQL_INJECTION,
            context
        )
        logger.info(f"✓ Generated {len(payloads)} contextual SQL injection payloads")
        
        # Test generating advanced payloads
        advanced_payloads = await payload_generator.generate_advanced_payload(
            PayloadType.CROSS_SITE_SCRIPTING,
            "http://testphp.vulnweb.com/",
            "search"
        )
        logger.info(f"✓ Generated {len(advanced_payloads)} advanced XSS payloads")
        
        logger.info("Payload generation tests passed!")
        return True
        
    except Exception as e:
        logger.error(f"Error testing payload generation: {e}")
        import traceback
        traceback.print_exc()
        return False


async def run_all_tests():
    """Run all AI Bug Hunter tests"""
    logger.info("Running AI Bug Hunter tests...")
    
    # Test components
    components_passed = await test_ai_bug_hunter_components()
    
    # Test payload generation
    payloads_passed = await test_payload_generation()
    
    # Overall result
    all_passed = components_passed and payloads_passed
    
    if all_passed:
        logger.info("🎉 All AI Bug Hunter tests passed!")
        return True
    else:
        logger.error("❌ Some AI Bug Hunter tests failed!")
        return False


def main():
    """Main test function"""
    try:
        result = asyncio.run(run_all_tests())
        sys.exit(0 if result else 1)
    except KeyboardInterrupt:
        logger.info("Tests interrupted by user")
        sys.exit(130)
    except Exception as e:
        logger.error(f"Unexpected error during testing: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()