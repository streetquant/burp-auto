#!/usr/bin/env python3
"""
Standalone test for the complete ABBH crawler implementation.
Tests against http://testphp.vulnweb.com/

Usage:
    source .venv/bin/activate
    python test_crawler_standalone.py
"""
import asyncio
import sys
import os
import json
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from abbh.agents.recon.intelligent_recursive_crawler_agent import IntelligentRecursiveCrawlerAgent
from abbh.core.browser.playwright_manager import PlaywrightManager
from abbh.core.browser.response_analyzer import ResponseAnalyzer
from abbh.core.security.scope_manager import ScopeManager
from abbh.core.storage.evidence_store import EvidenceStore


async def main():
    """Run standalone crawler test."""
    print("=" * 60)
    print("ABBH Complete Crawler Test")
    print("=" * 60)
    print()
    
    # Configuration
    config = {
        "target": {
            "primary_url": "http://testphp.vulnweb.com/",
            "allowed_domains": ["testphp.vulnweb.com"]
        },
        "browser": {
            "mode": "local"
        },
        "crawler": {
            "respect_robots": False,
            "user_agent": "ABBH-Test-Crawler",
            "strategy": {
                "max_depth": 3,
                "max_pages": 20,  # Limit for quick test
                "breadth_first_ratio": 0.7
            },
            "js_parsing": {
                "enabled": True,
                "fetch_external": True,
                "max_external_scripts": 20
            },
            "observers": {
                "enabled": True,
                "mutation_window_ms": 1500
            },
            "sitemap": {
                "enabled": True
            },
            "options_probe": {
                "enabled": False  # Disabled for quick test
            },
            "api_docs": {
                "enabled": True
            },
            "graphql_discovery": {
                "enabled": True
            }
        },
        "output": {
            "directory": "./test_output"
        },
        "proxy": {
            "server": "",
            "insecure": False
        }
    }
    
    # Create output directory
    output_dir = Path(config["output"]["directory"])
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"✓ Output directory: {output_dir}")
    
    # Initialize components
    print("Initializing components...")
    evidence_store = EvidenceStore(config, None)
    scope_manager = ScopeManager(config)
    response_analyzer = ResponseAnalyzer(config, evidence=evidence_store)
    
    # Create PlaywrightManager with hooks
    async def on_response(req, resp):
        await response_analyzer.handle_event(req, resp)
    
    async def on_websocket(ws):
        try:
            ws_url = ws.url
            print(f"  [WebSocket] {ws_url}")
            await evidence_store.save_signals(
                url=ws_url,
                signals={"type": "websocket", "url": ws_url},
                request={"url": ws_url, "method": "WS"},
                response={"status": 101}
            )
        except Exception:
            pass
    
    playwright_manager = PlaywrightManager(
        config=config,
        browser_name="chromium",
        headless=True,
        on_response=on_response,
        on_websocket=on_websocket
    )
    
    print("✓ Starting Playwright browser (headless)...")
    await playwright_manager.start()
    
    try:
        # Create crawler agent
        agent = IntelligentRecursiveCrawlerAgent(
            agent_id="standalone_test",
            playwright_manager=playwright_manager,
            response_analyzer=response_analyzer,
            evidence_store=evidence_store,
            scope_manager=scope_manager,
            gemini_client=None,
            config=config
        )
        print("✓ Crawler agent initialized")
        print()
        
        # Execute crawler
        target_url = config["target"]["primary_url"]
        print(f"Starting crawl of: {target_url}")
        print("-" * 60)
        
        result = await agent.execute(target_url)
        
        print()
        print("=" * 60)
        print("CRAWL COMPLETE")
        print("=" * 60)
        print()
        
        # Display statistics
        print("Statistics:")
        print("-" * 60)
        for key, value in sorted(result["stats"].items()):
            print(f"  {key:25s}: {value}")
        
        print()
        print("Catalog Summary:")
        print("-" * 60)
        for key, value in sorted(result["catalog_summary"].items()):
            if isinstance(value, dict):
                print(f"  {key}:")
                for k, v in sorted(value.items()):
                    print(f"    {k}: {v}")
            else:
                print(f"  {key:25s}: {value}")
        
        # Check catalog file
        catalog_file = output_dir / "entry_catalog.json"
        if catalog_file.exists():
            print()
            print(f"✓ Entry-point catalog: {catalog_file}")
            
            with open(catalog_file, 'r') as f:
                catalog = json.load(f)
            
            print(f"  Total endpoints: {len(catalog['endpoints'])}")
            
            # Show sample endpoints
            if catalog['endpoints']:
                print()
                print("Sample Discovered Endpoints:")
                print("-" * 60)
                for i, endpoint in enumerate(catalog['endpoints'][:5], 1):
                    print(f"{i}. {endpoint['url']}")
                    if endpoint['methods']:
                        print(f"   Methods: {', '.join(endpoint['methods'])}")
                    if endpoint['discovered_from']:
                        print(f"   Source: {', '.join(endpoint['discovered_from'])}")
                if len(catalog['endpoints']) > 5:
                    print(f"   ... and {len(catalog['endpoints']) - 5} more")
        
        # Check evidence files
        print()
        print("Evidence Files:")
        print("-" * 60)
        
        interactions_file = output_dir / "interactions.jsonl"
        if interactions_file.exists():
            with open(interactions_file, 'r') as f:
                interaction_count = sum(1 for line in f if line.strip())
            print(f"  ✓ interactions.jsonl ({interaction_count} records)")
        
        findings_file = output_dir / "findings.jsonl"
        if findings_file.exists():
            with open(findings_file, 'r') as f:
                finding_count = sum(1 for line in f if line.strip())
            print(f"  ✓ findings.jsonl ({finding_count} records)")
        
        signals_file = output_dir / "signals.jsonl"
        if signals_file.exists():
            with open(signals_file, 'r') as f:
                signal_count = sum(1 for line in f if line.strip())
            print(f"  ✓ signals.jsonl ({signal_count} records)")
        
        print()
        print("=" * 60)
        print("TEST PASSED ✓")
        print("=" * 60)
        
    finally:
        # Cleanup
        print()
        print("Cleaning up...")
        await playwright_manager.stop()
        print("✓ Browser stopped")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
