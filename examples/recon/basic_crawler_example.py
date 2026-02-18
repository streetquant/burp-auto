#!/usr/bin/env python3
"""
Basic usage example for IntelligentRecursiveCrawlerAgent

This example demonstrates how to initialize and execute the IntelligentRecursiveCrawlerAgent
with mocked dependencies to discover endpoints and potential vulnerabilities.
"""

import asyncio
from typing import Dict, Any, Optional
from unittest.mock import AsyncMock, MagicMock

# Import the crawler agent and its dependencies
from abbh.agents.recon.intelligent_recursive_crawler_agent import IntelligentRecursiveCrawlerAgent
from abbh.core.context.application_context import ApplicationContext
from abbh.core.browser.playwright_manager import PlaywrightManager
from abbh.core.security.stealth_engine import StealthEngine
from abbh.core.reliability.rate_limiter import RateLimiter
from abbh.core.storage.evidence_store import EvidenceStore
from abbh.integrations.llm.gemini_client import GeminiClient


async def create_mocked_dependencies():
    """
    Create mocked dependencies for the crawler agent
    """
    # Mock ApplicationContext
    mock_context_engine = AsyncMock(spec=ApplicationContext)
    
    # Mock PlaywrightManager
    mock_playwright_manager = AsyncMock(spec=PlaywrightManager)
    mock_page = AsyncMock()
    mock_page.goto = AsyncMock()
    mock_page.content = AsyncMock(return_value="<html><body>Test content</body></html>")
    mock_page.evaluate = AsyncMock(return_value=[])
    mock_page.wait_for_timeout = AsyncMock()
    mock_page.context = AsyncMock()
    mock_page.context.cookies = AsyncMock(return_value=[])
    mock_page.close = AsyncMock()
    mock_playwright_manager.create_page = AsyncMock(return_value=mock_page)
    
    # Mock StealthEngine
    mock_stealth_engine = AsyncMock(spec=StealthEngine)
    mock_stealth_engine.prepare_request = AsyncMock()
    
    # Mock RateLimiter
    mock_rate_limiter = AsyncMock(spec=RateLimiter)
    mock_rate_limiter.acquire = AsyncMock()
    
    # Mock EvidenceStore
    mock_evidence_store = AsyncMock(spec=EvidenceStore)
    mock_evidence_store.store_evidence = AsyncMock()
    
    # Mock GeminiClient (optional)
    mock_gemini_client = AsyncMock(spec=GeminiClient)
    mock_gemini_client.generate_content = AsyncMock()
    
    return {
        'context_engine': mock_context_engine,
        'playwright_manager': mock_playwright_manager,
        'stealth_engine': mock_stealth_engine,
        'rate_limiter': mock_rate_limiter,
        'evidence_store': mock_evidence_store,
        'gemini_client': mock_gemini_client
    }


async def main():
    """
    Main function to demonstrate the crawler usage
    """
    print("Starting Intelligent Recursive Crawler Example")
    print("=" * 50)
    
    # Create mocked dependencies
    deps = await create_mocked_dependencies()
    
    # Initialize the crawler agent with mocked dependencies
    print("Initializing crawler agent...")
    crawler_agent = IntelligentRecursiveCrawlerAgent(
        agent_id="example-crawler-agent",
        context_engine=deps['context_engine'],
        playwright_manager=deps['playwright_manager'],
        stealth_engine=deps['stealth_engine'],
        rate_limiter=deps['rate_limiter'],
        evidence_store=deps['evidence_store'],
        gemini_client=deps['gemini_client'],  # Optional AI assistance
        config={
            'target': {'primary_url': 'https://example.com'},
            'crawler': {
                'strategy': {
                    'max_depth': 2,  # Limit depth for example
                    'breadth_first_ratio': 0.6
                }
            },
            'max_requests': 50,  # Limit requests for example
            'scope': {
                'included_domains': ['example.com']
            }
        }
    )
    
    # Define the target URL for crawling
    target_url = "https://httpbin.org/"  # Safe testing target
    
    print(f"Starting crawl of: {target_url}")
    print("This may take a few moments...")
    
    # Execute the crawler
    try:
        results = await crawler_agent.execute(target_url)
        
        # Print out basic results
        print("\nCrawling completed! Results:")
        print("-" * 30)
        
        # Number of discovered endpoints
        discovered_endpoints = len(results.get('discovered_endpoints', []))
        print(f"Discovered Endpoints: {discovered_endpoints}")
        
        # Number of API endpoints found
        api_endpoints = len(results.get('api_endpoints', []))
        print(f"API Endpoints: {api_endpoints}")
        
        # Number of forms found
        forms = len(results.get('forms', []))
        print(f"Forms Found: {forms}")
        
        # Potential vulnerabilities found
        vulnerabilities = results.get('potential_vulnerabilities', {})
        total_vulns = sum(len(vulns) for vulns in vulnerabilities.values())
        print(f"Potential Vulnerabilities: {total_vulns}")
        
        # Technology stack detected
        tech_stack = results.get('technology_stack', set())
        print(f"Technologies Detected: {len(tech_stack)}")
        if tech_stack:
            print(f"  - {', '.join(list(tech_stack)[:5])}")  # Show first 5
        
        # Crawl summary
        summary = results.get('crawl_summary', {})
        if summary:
            print(f"\nCrawl Summary:")
            print(f"  - URLs Crawled: {summary.get('total_urls_crawled', 0)}")
            print(f"  - Success Rate: {summary.get('success_rate', 0):.2%}")
            print(f" - Crawl Duration: {summary.get('crawl_duration', 0):.2f}s")
            print(f"  - Depth Reached: {summary.get('depth_reached', 0)}")
        
        # Show some discovered endpoints if any
        if results.get('discovered_endpoints'):
            print(f"\nFirst few discovered endpoints:")
            for i, endpoint in enumerate(results['discovered_endpoints'][:5]):
                print(f"  {i+1}. {endpoint['url']} (depth: {endpoint['depth']})")
        
        # Show potential vulnerabilities if any
        if total_vulns > 0:
            print(f"\nPotential Vulnerabilities Found:")
            for vuln_type, vulns in vulnerabilities.items():
                if vulns:  # Only show if there are actual findings
                    print(f"  - {vuln_type}: {len(vulns)} instances")
    
    except Exception as e:
        print(f"Error during crawling: {str(e)}")
        import traceback
        traceback.print_exc()
    
    print("\nExample completed!")


if __name__ == "__main__":
    # Run the example
    asyncio.run(main())