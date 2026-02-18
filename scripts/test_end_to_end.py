#!/usr/bin/env python3
"""
End-to-end test script for burp-auto framework with http://testphp.vulnweb.com/
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from abbh.integration.unified_integration import IntegratedBurpAuto


async def test_end_to_end():
    """Test the complete system end-to-end with the target."""
    print("Starting end-to-end test with http://testphp.vulnweb.com/")
    print("=" * 60)
    
    try:
        # Create integrated system instance
        integrated_system = IntegratedBurpAuto()
        
        # Run scan on the target
        target_url = "http://testphp.vulnweb.com/"
        print(f"Scanning target: {target_url}")
        
        results = await integrated_system.run_scan(target_url)
        
        print("\nScan completed successfully!")
        print("=" * 60)
        print("SCAN RESULTS SUMMARY:")
        print(f"Status: {results.get('summary', {}).get('status', 'unknown')}")
        print(f"Duration: {results.get('summary', {}).get('duration_seconds', 0):.2f} seconds")
        print(f"Total findings: {results.get('summary', {}).get('total_findings', 0)}")
        
        if 'reports' in results:
            print(f"Reports generated: {list(results['reports'].keys())}")
        
        # Show performance metrics if available
        perf_metrics = results.get('summary', {}).get('performance_metrics', {})
        if perf_metrics:
            print(f"Requests processed: {perf_metrics.get('total_requests', 0)}")
            print(f"Average response time: {perf_metrics.get('average_response_time', 0):.2f}ms")
        
        # Show cost efficiency if available
        cost_metrics = results.get('summary', {}).get('cost_efficiency', {})
        if cost_metrics:
            print(f"API cost: ${cost_metrics.get('total_cost', 0):.4f}")
            print(f"Savings: ${cost_metrics.get('savings', 0):.4f}")
        
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"Error during end-to-end test: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_main_entry_point():
    """Test the main entry point functionality."""
    print("\nTesting main entry point...")
    print("-" * 40)
    
    import subprocess
    import time
    
    start_time = time.time()
    
    try:
        # Test the demo command
        result = subprocess.run([
            sys.executable, str(project_root / "main.py"), "demo", 
            "--target", "http://testphp.vulnweb.com/"
        ], timeout=120, capture_output=True, text=True)  # 2 minute timeout
        
        elapsed = time.time() - start_time
        
        print(f"Main entry point test completed in {elapsed:.2f}s")
        print(f"Return code: {result.returncode}")
        
        if result.stdout:
            print("STDOUT:")
            print(result.stdout[-1000:])  # Show last 1000 chars to avoid flooding
            
        if result.stderr:
            print("STDERR:")
            print(result.stderr[-1000:])  # Show last 1000 chars to avoid flooding
            
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print("Main entry point test timed out after 2 minutes")
        return False
    except Exception as e:
        print(f"Error running main entry point test: {str(e)}")
        return False


if __name__ == "__main__":
    print("BURP-AUTO END-TO-END TESTING")
    print("=" * 60)
    
    # Test integrated system
    success1 = asyncio.run(test_end_to_end())
    
    # Test main entry point
    success2 = test_main_entry_point()
    
    print("\n" + "=" * 60)
    print("END-TO-END TEST RESULTS:")
    print(f"Integrated system test: {'PASSED' if success1 else 'FAILED'}")
    print(f"Main entry point test: {'PASSED' if success2 else 'FAILED'}")
    
    if success1 and success2:
        print("\n✅ All end-to-end tests passed!")
        sys.exit(0)
    else:
        print("\n❌ Some end-to-end tests failed!")
        sys.exit(1)