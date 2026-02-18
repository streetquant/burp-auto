#!/usr/bin/env python3
"""
Test script for the Intelligent Recursive Crawler Agent
"""
import asyncio
import os
from pathlib import Path

from abbh.agents.agent_factory import EnhancedAgentFactory
from abbh.core.context.application_context import ApplicationContext
from abbh.core.browser.playwright_manager import PlaywrightManager
from abbh.core.security.stealth_engine import StealthEngine
from abbh.core.security.rate_limiter import AdaptiveRateLimiter
from abbh.core.storage.evidence_store import EvidenceStore
from abbh.integrations.llm.gemini_client import GeminiClient
from abbh.utils.logging import init_logging


async def main():
    # Initialize logging
    init_logging(level="INFO")
    
    # Create output directory
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    
    # Initialize configuration
    config = {
        "target": {
            "primary_url": "http://testphp.vulnweb.com/"
        },
        "crawler": {
            "strategy": {
                "max_depth": 3,
                "adaptive_depth": True,
                "breadth_first_ratio": 0.7,
                "priority_patterns": [
                    r'/admin', r'/api', r'/debug', r'/config', r'/backup',
                    r'/test', r'/staging', r'/dev', r'/.git', r'/wp-admin'
                ],
                "depriority_patterns": [
                    r'/static', r'/css', r'/js', r'/images', r'/fonts'
                ],
                "interesting_parameters": [
                    'id', 'user', 'username', 'email', 'token', 'api_key', 'debug',
                    'admin', 'file', 'path', 'url', 'redirect', 'return', 'next'
                ]
            },
            "max_queue_size": 1000,
            "max_requests": 500,
            "capture_screenshots": False
        },
        "scope": {
            "included_domains": ["testphp.vulnweb.com", ".vulnweb.com"]
        },
        "output": {
            "directory": "./output"
        },
        "gemini": {
            "api_key": os.getenv("GEMINI_API_KEY", ""),
            "model": "gemini-2.5-pro"
        },
        "stealth": {
            "enabled": True,
            "request_delays": {"min": 0.5, "max": 2.0}
        },
        "performance": {
            "request_rate": 2 # 2 requests per second
        }
    }
    
    # Initialize ABBH components
    print("Initializing ABBH components...")
    
    context_engine = ApplicationContext.get_instance()
    playwright_manager = PlaywrightManager(config)
    await playwright_manager.start()
    
    stealth_engine = StealthEngine(config)
    rate_limiter = AdaptiveRateLimiter(config)
    evidence_store = EvidenceStore(config)
    
    # Initialize Gemini if API key is available
    gemini_client = None
    if config.get('gemini', {}).get('api_key'):
        gemini_client = GeminiClient(config)
        print("Gemini client initialized")
    else:
        print("No GEMINI_API_KEY found, running without AI features")
    
    # Create agent factory and crawler
    factory = EnhancedAgentFactory(config)
    
    print("Creating Intelligent Recursive Crawler...")
    crawler = factory.create_agent(
        "intelligent_recursive_crawler",
        agent_id="intelligent_crawler_001",
        context_engine=context_engine,
        playwright_manager=playwright_manager,
        stealth_engine=stealth_engine,
        rate_limiter=rate_limiter,
        evidence_store=evidence_store,
        gemini_client=gemini_client,
        config=config
    )
    
    if not crawler:
        print("Failed to create crawler agent")
        return
    
    # Execute crawl
    print("Starting crawl of http://testphp.vulnweb.com/...")
    try:
        context = {
            'target_url': 'http://testphp.vulnweb.com/',
            'scan_id': 'test_scan_001',
            'priority': 'high'
        }
        
        await crawler.run(context)
        
        print("Crawl completed successfully!")
        
    except KeyboardInterrupt:
        print("\nCrawl interrupted by user")
    except Exception as e:
        print(f"\nCrawl failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup
        await playwright_manager.stop()
        await evidence_store.close()
        print("\nCrawler shutdown complete")


if __name__ == "__main__":
    asyncio.run(main())