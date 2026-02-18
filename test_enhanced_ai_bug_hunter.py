#!/usr/bin/env python3
"""
Test script to verify all enhancements work together as a single integrated tool.
This script will run against http://testphp.vulnweb.com/ as specified in the requirements.
"""
import asyncio
import os
import sys
from typing import Dict, Any

from abbh.ai_bug_hunter.ai_bug_hunter import AIBugHunter
from abbh.core.context import ApplicationContext


async def run_enhanced_bug_hunt():
    """Run the enhanced AI bug hunter against the test target"""
    
    # Configuration for the enhanced system
    config: Dict[str, Any] = {
        "target_url": "http://testphp.vulnweb.com/",
        "gemini": {
            "model": "gemini-2.5-pro-exp",  # Latest model as required
            "thinking_enabled": True,
            "max_thinking_tokens": 32768,
            "thinking_temperature": 0.1
        },
        "browser_testing": {
            "headless": True,  # Ensure headless mode
            "timeout": 30,
            "screenshots": True,
            "capture_console": True,
            "capture_network": True
        },
        "performance_monitoring": {
            "enable_monitoring": True,
            "api_cost_rate": 0.00025 / 1000  # per token
        }
    }
    
    # Verify GEMINI_API_KEY is set
    if not os.getenv("GEMINI_API_KEY"):
        print("ERROR: GEMINI_API_KEY environment variable is not set!")
        print("Please set your Gemini API key before running this test.")
        sys.exit(1)
    
    print("Starting Enhanced AI Bug Hunter Test...")
    print(f"Target: {config['target_url']}")
    print(f"Model: {config['gemini']['model']}")
    print(f"Headless mode: {config['browser_testing']['headless']}")
    print("-" * 50)
    
    try:
        # Create application context
        context = ApplicationContext(config)
        
        # Initialize the enhanced AI Bug Hunter
        hunter = AIBugHunter(config, context)
        
        # Run the hunt
        findings = await hunter.hunt()
        
        print(f"\n Hunt completed!")
        print(f"Total findings: {len(findings)}")
        
        # Print summary of findings
        if findings:
            vuln_types = {}
            for finding in findings:
                vtype = str(finding.vulnerability_type)
                if vtype in vuln_types:
                    vuln_types[vtype] += 1
                else:
                    vuln_types[vtype] = 1
            
            print("\nVulnerability Summary:")
            for vuln_type, count in vuln_types.items():
                print(f"  {vuln_type}: {count}")
        else:
            print("\nNo vulnerabilities found.")
        
        return findings
        
    except Exception as e:
        print(f"Error during bug hunt: {e}")
        import traceback
        traceback.print_exc()
        return []


def main():
    """Main entry point"""
    print("Enhanced AI Bug Hunter - Integration Test")
    print("=" * 50)
    
    # Run the async function
    findings = asyncio.run(run_enhanced_bug_hunt())
    
    print("\n" + "=" * 50)
    print("Test completed.")
    if findings:
        print(f"Found {len(findings)} potential vulnerabilities")
    else:
        print("No vulnerabilities detected in this scan")


if __name__ == "__main__":
    main()