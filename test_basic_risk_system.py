"""
Basic test for the Risk-Based Payload System implementation
"""
import asyncio
import sys
import os

# Add the project root to the Python path to allow imports
sys.path.insert(0, os.path.abspath('.'))

from abbh.risk.risk_based_payload_system import RiskBasedPayloadSystem, RiskLevel, EnvironmentType


def test_basic_functionality():
    """Test the basic functionality of the risk-based payload system"""
    config = {
        'risk_payload_system': {
            'risk_thresholds': {
                'development': {'low': 0.3, 'medium': 0.6, 'high': 0.8, 'critical': 1.0},
                'staging': {'low': 0.2, 'medium': 0.5, 'high': 0.7, 'critical': 0.9},
                'production': {'low': 0.1, 'medium': 0.3, 'high': 0.0, 'critical': 0.0}
            }
        }
    }
    
    # Create risk system without payload result tracker to avoid circular imports
    risk_system = RiskBasedPayloadSystem(config, payload_result_tracker=None)
    
    # Test environment classification
    assert risk_system.classify_environment("https://dev.example.com") == EnvironmentType.DEVELOPMENT
    assert risk_system.classify_environment("https://staging.example.com") == EnvironmentType.STAGING
    assert risk_system.classify_environment("https://www.example.com") == EnvironmentType.PRODUCTION
    assert risk_system.classify_environment("https://random.com") == EnvironmentType.UNKNOWN
    
    # Test payload risk calculation
    low_risk_payload = "<script>alert('test')</script>"
    risk_score = risk_system.calculate_payload_risk(low_risk_payload, "xss")
    print(f"Low risk payload '{low_risk_payload}' has risk level: {risk_score.risk_level}, score: {risk_score.score}")
    
    high_risk_payload = "'; DROP TABLE users; --"
    risk_score = risk_system.calculate_payload_risk(high_risk_payload, "sql_injection")
    print(f"High risk payload '{high_risk_payload}' has risk level: {risk_score.risk_level}, score: {risk_score.score}")
    
    # Test target sensitivity
    dev_sensitivity = risk_system.calculate_target_sensitivity("https://dev.example.com/api/users")
    prod_sensitivity = risk_system.calculate_target_sensitivity("https://www.example.com/api/users")
    print(f"Dev sensitivity: {dev_sensitivity}, Prod sensitivity: {prod_sensitivity}")
    assert prod_sensitivity >= dev_sensitivity  # Production should be more sensitive
    
    # Test risk assessment
    assessment = risk_system.assess_risk("https://www.example.com", high_risk_payload, "sql_injection")
    print(f"Production assessment - should execute: {assessment.should_execute}, reasons: {assessment.blocking_reasons}")
    assert not assessment.should_execute  # High risk payload should be blocked on production
    assert len(assessment.blocking_reasons) > 0
    
    assessment = risk_system.assess_risk("https://dev.example.com", low_risk_payload, "xss")
    print(f"Dev assessment - should execute: {assessment.should_execute}")
    assert assessment.should_execute  # Low risk payload should be allowed on dev
    
    # Test payload filtering
    payloads = ["'", "' OR '1'='1", "'; DROP TABLE users; --"]
    safe_payloads, blocked_payloads = risk_system.filter_payloads_by_risk(
        payloads, "https://dev.example.com", "sql_injection"
    )
    print(f"Dev filtering - safe: {len(safe_payloads)}, blocked: {len(blocked_payloads)}")
    
    safe_payloads_prod, blocked_payloads_prod = risk_system.filter_payloads_by_risk(
        payloads, "https://www.example.com", "sql_injection"
    )
    print(f"Prod filtering - safe: {len(safe_payloads_prod)}, blocked: {len(blocked_payloads_prod)}")
    assert len(blocked_payloads_prod) >= len(blocked_payloads) # More payloads should be blocked in prod
    
    print("✓ All basic functionality tests passed")


def test_adjust_attack_intensity():
    """Test the attack intensity adjustment functionality"""
    config = {
        'risk_payload_system': {
            'risk_thresholds': {
                'development': {'low': 0.3, 'medium': 0.6, 'high': 0.8, 'critical': 1.0},
                'staging': {'low': 0.2, 'medium': 0.5, 'high': 0.7, 'critical': 0.9},
                'production': {'low': 0.1, 'medium': 0.3, 'high': 0.0, 'critical': 0.0}
            }
        }
    }
    
    risk_system = RiskBasedPayloadSystem(config, payload_result_tracker=None)
    
    # Test with various payloads
    test_payloads = [
        "'",
        "' OR '1'='1",
        "'; DROP TABLE users; --",
        "<script>alert('test')</script>"
    ]
    
    # Test adjustment for different environments
    dev_adjusted = risk_system.adjust_attack_intensity(test_payloads, "https://dev.example.com", "sql_injection")
    prod_adjusted = risk_system.adjust_attack_intensity(test_payloads, "https://www.example.com", "sql_injection")
    
    print(f"Dev adjusted payloads: {len(dev_adjusted)}/{len(test_payloads)}")
    print(f"Prod adjusted payloads: {len(prod_adjusted)}/{len(test_payloads)}")
    
    # Production should have fewer or equal payloads compared to dev
    assert len(prod_adjusted) <= len(dev_adjusted)
    
    print("✓ Attack intensity adjustment test passed")


async def main():
    """Run all tests"""
    print("Testing Risk-Based Payload System Basic Functionality...")
    
    test_basic_functionality()
    test_adjust_attack_intensity()
    
    print("\n✓ All basic tests passed! Risk-Based Payload System is working correctly.")


if __name__ == "__main__":
    asyncio.run(main())