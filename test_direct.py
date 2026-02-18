"""
Direct test of the cheat sheet integration files
"""
import asyncio
import sys
import os

# Add the project directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

# Import modules directly without going through the package structure
import importlib.util

# Load the modules directly from files
def load_module_from_file(module_name, file_path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

# Load our modules
payload_cheat_sheet = load_module_from_file("payload_cheat_sheet", 
                                           "abbh/ai_bug_hunter/payload_cheat_sheet.py")
context_aware_payload_generator = load_module_from_file("context_aware_payload_generator", 
                                                      "abbh/ai_bug_hunter/context_aware_payload_generator.py")
payload_result_tracker = load_module_from_file("payload_result_tracker", 
                                              "abbh/ai_bug_hunter/payload_result_tracker.py")
advanced_evidence_collector = load_module_from_file("advanced_evidence_collector", 
                                                   "abbh/evidence/advanced_evidence_collector.py")

# Also need to load the original advanced_payload_generator
advanced_payload_generator = load_module_from_file("advanced_payload_generator", 
                                                  "abbh/ai_bug_hunter/advanced_payload_generator.py")


async def test_cheat_sheet_integration():
    """Test the cheat sheet integration components"""
    print("Testing Cheat Sheet Integration Components...")
    
    # Create a mock Gemini client for testing
    class MockGeminiClient:
        async def generate(self, prompt: str) -> str:
            # Return mock responses for testing
            if "SQL injection" in prompt:
                return "' OR '1'='1\n' UNION SELECT 1,2,3--\n'; DROP TABLE users--"
            elif "XSS" in prompt:
                return "<script>alert('XSS')</script>\n<img src=x onerror=alert('XSS')>"
            else:
                return "'; EXEC xp_cmdshell 'dir'; --\n'; cat /etc/passwd; --"
    
    # Initialize the enhanced AdvancedPayloadGenerator with mock client
    generator = advanced_payload_generator.AdvancedPayloadGenerator(MockGeminiClient())
    
    print("\n1. Testing payload cheat sheet initialization...")
    cheat_sheet = payload_cheat_sheet.PayloadCheatSheet()
    print(f"   Loaded {len(cheat_sheet.payloads)} payload categories")
    print(f"   Total payloads: {len(cheat_sheet.get_all_payloads())}")
    
    print("\n2. Testing context-aware payload generation...")
    context = {
        'technology': 'PHP',
        'parameter': 'id',
        'param_type': 'numeric',
        'method': 'GET',
        'content_type': 'text/html'
    }
    
    # Generate contextual payloads with cheat sheet integration
    sql_payloads = await generator.generate_contextual_payload(
        advanced_payload_generator.PayloadType.SQL_INJECTION, context, use_cheat_sheet=True
    )
    print(f"   Generated {len(sql_payloads)} SQL injection payloads with cheat sheet")
    
    xss_payloads = await generator.generate_contextual_payload(
        advanced_payload_generator.PayloadType.CROSS_SITE_SCRIPTING, context, use_cheat_sheet=True
    )
    print(f"   Generated {len(xss_payloads)} XSS payloads with cheat sheet")
    
    print("\n3. Testing advanced payload generation with cheat sheet...")
    advanced_payloads = await generator.generate_advanced_payload(
        advanced_payload_generator.PayloadType.SQL_INJECTION,
        "http://testphp.vulnweb.com",
        "id",
        use_cheat_sheet=True
    )
    print(f"   Generated {len(advanced_payloads)} advanced payloads with cheat sheet")
    
    print("\n4. Testing context-aware generator...")
    context_aware_gen = context_aware_payload_generator.ContextAwarePayloadGenerator(generator, cheat_sheet)
    context_payloads = await context_aware_gen.generate_contextual_payloads(
        advanced_payload_generator.PayloadType.SQL_INJECTION, context, use_cheat_sheet=True
    )
    print(f"   Context-aware generator produced {len(context_payloads)} payloads")
    
    print("\n5. Testing payload result tracking...")
    tracker = payload_result_tracker.PayloadResultTracker()
    
    # Simulate some payload test results
    sample_payloads = ["' OR '1'='1", "<script>alert('XSS')</script>", "; ls"]
    categories = [payload_cheat_sheet.PayloadCategory.SQL_INJECTION, 
                  payload_cheat_sheet.PayloadCategory.CROSS_SITE_SCRIPTING, 
                  payload_cheat_sheet.PayloadCategory.COMMAND_INJECTION]
    
    for i, payload in enumerate(sample_payloads):
        tracker.record_result(
            payload=payload,
            category=categories[i],
            success=(i % 2 == 0),  # Alternate success/failure
            response={'status': 200 if i % 2 == 0 else 400},
            target="http://test.example.com"
        )
    
    print(f"   Tracked results for {len(sample_payloads)} payloads")
    print(f"   Success rates: {tracker.get_success_rate(sample_payloads[0]):.2f}, {tracker.get_success_rate(sample_payloads[1]):.2f}, {tracker.get_success_rate(sample_payloads[2]):.2f}")
    
    # Get optimized payloads
    optimized = tracker.get_optimized_payloads(sample_payloads)
    print(f"   Optimized payload order: {[p[:20] for p in optimized]}")
    
    print("\n6. Testing evidence collector integration...")
    # Create a minimal config to avoid dependency issues
    config = {}
    evidence_collector = advanced_evidence_collector.AdvancedEvidenceCollector(config)
    
    # Track some payload results
    for i, payload in enumerate(sample_payloads):
        evidence_collector.track_payload_result(
            payload=payload,
            category=categories[i],
            success=(i % 2 == 0),
            response={'status': 200 if i % 2 == 0 else 400},
            target="http://test.example.com"
        )
    
    print("   Payload results tracked in evidence collector")
    
    # Get analytics
    analytics = evidence_collector.get_payload_analytics()
    print(f"   Analytics summary: {analytics['summary']}")
    
    print("\n7. Testing payload category filtering...")
    php_payloads = cheat_sheet.get_payloads_by_technology(['PHP'])
    print(f"   Found payloads for PHP technology:")
    for tech, payloads in php_payloads.items():
        print(f"     {tech}: {len(payloads)} payloads")
    
    sql_payloads_by_category = cheat_sheet.get_payloads_by_category(payload_cheat_sheet.PayloadCategory.SQL_INJECTION)
    print(f"   Found {len(sql_payloads_by_category)} SQL injection payloads")
    
    print("\nCheat Sheet Integration Test Complete!")
    
    return True


if __name__ == "__main__":
    success = asyncio.run(test_cheat_sheet_integration())
    if success:
        print("\n✓ All tests passed!")
    else:
        print("\n✗ Some tests failed!")