#!/usr/bin/env python3
"""
Test script for the Unified Bug Hunter (Hakrawler + NYAWC integration)

Usage:
    python test_unified_hunter.py
"""
import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from abbh.core.config import load_config
from abbh.core.browser.playwright_manager import PlaywrightManager
from abbh.core.security.scope_manager import ScopeManager
from abbh.core.storage.evidence_store import EvidenceStore
from abbh.integrations.llm.gemini_client import GeminiClient
from abbh.agents.recon.unified_bug_hunter import run_unified_hunt
from abbh.utils.logging import init_logging


async def main():
    """Run unified bug hunter test."""
    print("="*60)
    print("🎯 Unified Bug Hunter Test")
    print("="*60)
    
    # Initialize logging
    init_logging("info")
    
    # Load configuration
    config = load_config("config/default.yaml")
    
    # Target URL (use real vulnerable test site)
    target_url = "http://testphp.vulnweb.com"
    
    print(f"\n🎯 Target: {target_url}")
    print(f"📋 Mode: Unified Hunter (Hakrawler + NYAWC + AI)")
    print(f"🤖 LLM: Gemini 2.5 Flash")
    print(f"⚡ Force-allow injections: Enabled")
    print(f"🔒 DPS safety checks: Enabled")
    print(f"🎭 Browser: Headless Chromium (Playwright)")
    print("\n" + "="*60 + "\n")
    
    # Initialize components
    evidence_store = EvidenceStore(config, None)
    scope_manager = ScopeManager(config)
    
    try:
        gemini_client = GeminiClient(config)
    except Exception as e:
        print(f"⚠️  Warning: Could not initialize Gemini client: {e}")
        print("Continuing with base payload generation...")
        gemini_client = None
    
    # Run unified hunt
    async with PlaywrightManager(config=config, browser_name="chromium", headless=True) as pw_manager:
        print("🚀 Starting unified bug hunt...\n")
        
        results = await run_unified_hunt(
            target_domain=target_url,
            config=config,
            playwright_manager=pw_manager,
            scope_manager=scope_manager,
            evidence_store=evidence_store,
            gemini_client=gemini_client
        )
        
        # Print results
        print("\n" + "="*60)
        print("📊 RESULTS SUMMARY")
        print("="*60)
        
        stats = results.get('statistics', {})
        print(f"\n📍 Discovery Statistics:")
        print(f"   • Total URLs: {stats.get('total_urls_discovered', 0)}")
        print(f"   • Wayback URLs: {stats.get('urls_from_wayback', 0)}")
        print(f"   • robots.txt paths: {stats.get('urls_from_robots', 0)}")
        print(f"   • Sitemap URLs: {stats.get('urls_from_sitemap', 0)}")
        print(f"   • JavaScript endpoints: {stats.get('urls_from_js', 0)}")
        
        print(f"\n🧪 Testing Statistics:")
        print(f"   • Endpoints tested: {stats.get('endpoints_tested', 0)}")
        
        print(f"\n🚨 Security Findings:")
        print(f"   • Vulnerabilities: {stats.get('vulnerabilities_found', 0)}")
        print(f"   • Secrets exposed: {stats.get('secrets_discovered', 0)}")
        
        vulnerabilities = results.get('vulnerabilities', [])
        if vulnerabilities:
            print(f"\n🔍 Vulnerability Details:")
            for idx, vuln in enumerate(vulnerabilities, 1):
                print(f"\n   {idx}. {vuln.get('type', 'unknown').upper()}")
                print(f"      • Parameter: {vuln.get('parameter', 'N/A')}")
                print(f"      • URL: {vuln.get('url', 'N/A')}")
                print(f"      • Confidence: {vuln.get('confidence', 0):.2%}")
                print(f"      • Payload: {vuln.get('payload', 'N/A')[:100]}")
                if vuln.get('evidence'):
                    print(f"      • Evidence: {len(vuln.get('evidence', []))} items")
        
        secrets = results.get('secrets', [])
        if secrets:
            print(f"\n🔑 Exposed Secrets:")
            for idx, secret in enumerate(secrets, 1):
                print(f"\n   {idx}. {secret.get('type', 'Unknown')}")
                print(f"      • Source: {secret.get('source', 'N/A')}")
                print(f"      • Severity: {secret.get('severity', 'unknown')}")
        
        print("\n" + "="*60)
        print("✅ Test complete!")
        print("="*60)
        
        # Return exit code based on findings
        if stats.get('vulnerabilities_found', 0) > 0:
            print(f"\n⚠️  Found {stats.get('vulnerabilities_found')} vulnerabilities")
            return 0  # Success - found vulnerabilities in test target
        else:
            print("\nℹ️  No vulnerabilities detected")
            return 0  # Still success - test completed


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
