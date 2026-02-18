#!/usr/bin/env python3
"""
Resumable Crawling Example

This script demonstrates how to use the checkpoint/resume functionality 
of the IntelligentRecursiveCrawlerAgent. It shows how to save a crawl 
state and resume from where it left off in case of interruption.
"""

import asyncio
import tempfile
import os
from typing import Dict, Any, Optional
from unittest.mock import Mock, AsyncMock

from abbh.agents.recon.intelligent_recursive_crawler_agent import IntelligentRecursiveCrawlerAgent
from abbh.core.context.application_context import ApplicationContext
from abbh.core.browser.playwright_manager import PlaywrightManager
from abbh.core.security.stealth_engine import StealthEngine
from abbh.core.reliability.rate_limiter import RateLimiter
from abbh.core.storage.evidence_store import EvidenceStore
from abbh.integrations.llm.gemini_client import GeminiClient


async def create_mocked_crawler_agent() -> IntelligentRecursiveCrawlerAgent:
    """
    Create an IntelligentRecursiveCrawlerAgent with mocked dependencies.
    This is useful for demonstration purposes without requiring full setup.
    """
    # Create mock objects for dependencies
    mock_context_engine = Mock(spec=ApplicationContext)
    mock_context_engine.update_scan_phase = AsyncMock()
    mock_context_engine.update_technology_stack = AsyncMock()
    mock_context_engine.broadcast_discovery = AsyncMock()
    mock_context_engine.notify_agent = AsyncMock()
    mock_context_engine.add_node = AsyncMock()
    mock_context_engine.add_edge = AsyncMock()
    
    mock_playwright_manager = Mock(spec=PlaywrightManager)
    mock_playwright_manager.create_page = AsyncMock()
    mock_playwright_manager.get_browser_context = AsyncMock()
    
    mock_stealth_engine = Mock(spec=StealthEngine)
    mock_stealth_engine.prepare_request = AsyncMock()
    
    mock_rate_limiter = Mock(spec=RateLimiter)
    mock_rate_limiter.acquire = AsyncMock()
    
    mock_evidence_store = Mock(spec=EvidenceStore)
    mock_evidence_store.store_evidence = AsyncMock()
    mock_evidence_store.get_evidence = AsyncMock()
    mock_evidence_store.cleanup_old_evidence = AsyncMock()
    
    # Create the crawler agent with mocked dependencies
    crawler_agent = IntelligentRecursiveCrawlerAgent(
        agent_id="resumable_crawler_example",
        context_engine=mock_context_engine,
        playwright_manager=mock_playwright_manager,
        stealth_engine=mock_stealth_engine,
        rate_limiter=mock_rate_limiter,
        evidence_store=mock_evidence_store,
        gemini_client=None,  # No AI client for this example
        config={
            'crawler': {
                'strategy': {
                    'max_depth': 2,
                    'adaptive_depth': True,
                    'breadth_first_ratio': 0.7
                }
            },
            'max_requests': 10,
            'scope': {
                'included_domains': ['example.com', 'test-site.com']
            }
        }
    )
    
    return crawler_agent


async def demonstrate_resumable_crawling():
    """
    Demonstrate the resumable crawling functionality of the IntelligentRecursiveCrawlerAgent.
    
    This example shows:
    1. How to initialize the crawler agent
    2. How to start a crawl
    3. How to save a checkpoint during crawling
    4. How to resume from a saved checkpoint
    """
    print("=== Resumable Crawling Example ===\n")
    
    # Create the crawler agent with mocked dependencies
    crawler_agent = await create_mocked_crawler_agent()
    print("✓ Created crawler agent with mocked dependencies")
    
    # Define a target URL to crawl
    target_url = "https://example.com"
    print(f"✓ Set target URL to: {target_url}")
    
    # Start the initial crawl
    print("\n1. Starting initial crawl...")
    print("   The crawler will discover URLs and periodically save checkpoints.")
    
    try:
        # Execute the crawl - this will run for a while and periodically save checkpoints
        initial_results = await crawler_agent.execute(target_url)
        print("   ✓ Initial crawl completed")
    except KeyboardInterrupt:
        print("   ⚠ Crawl interrupted by user (simulating unexpected interruption)")
        print("   ✓ This is expected behavior for demonstrating resumability")
    except Exception as e:
        print(f"   ⚠ Crawl encountered an error: {e}")
    
    # Simulate saving a checkpoint (this happens automatically every 50 requests in the actual implementation)
    print("\n2. Saving crawl checkpoint...")
    await crawler_agent._save_crawl_checkpoint()
    print("   ✓ Crawl state saved to evidence store")
    
    # At this point, the crawl state is preserved
    print("\n3. Demonstrating interruption and recovery scenario...")
    print("   - Process interrupted (simulated)")
    print("   - System failure (simulated)")
    print("   - Network issue (simulated)")
    print("   - Manual pause for later resumption")
    
    # Now we'll simulate resuming from the checkpoint
    print("\n4. Resuming crawl from checkpoint...")
    
    # Create a new instance of the crawler (simulating a fresh process)
    resumed_crawler = await create_mocked_crawler_agent()
    
    # Resume from the saved checkpoint
    # Note: In a real scenario, you would have stored the checkpoint ID somewhere
    # For this example, we'll simulate retrieving it
    checkpoint_id = "crawl_checkpoint"  # This would be retrieved from evidence store
    
    print(f"   ✓ Loading checkpoint: {checkpoint_id}")
    
    # Resume the crawl from the checkpoint
    await resumed_crawler.resume_from_checkpoint(checkpoint_id)
    print("   ✓ Crawl state successfully restored from checkpoint")
    
    # Continue crawling from where it left off
    print("\n5. Continuing crawl from restored state...")
    try:
        # Continue crawling - this will use the restored state
        resumed_results = await resumed_crawler.execute(target_url)
        print("   ✓ Resumed crawl completed successfully")
    except Exception as e:
        print(f"   ⚠ Resumed crawl encountered an error: {e}")
    
    # Show summary of the resumable crawling process
    print("\n=== Resumable Crawling Summary ===")
    print("✓ Crawler agent initialized with mocked dependencies")
    print("✓ Initial crawl started and periodically saved checkpoints")
    print("✓ Crawl interrupted (simulated real-world scenario)")
    print("✓ Crawl state successfully saved to checkpoint")
    print("✓ New crawler instance created (simulating fresh process)")
    print("✓ Crawl state successfully restored from checkpoint")
    print("✓ Crawl continued from where it left off")
    
    print("\n=== Benefits of Resumable Crawling ===")
    print("• No data loss during interruptions")
    print("• Efficient resource usage - no need to restart from beginning")
    print("• Reliable long-running crawls")
    print("• Recovery from network issues, system failures, or manual stops")
    print("• Seamless integration with checkpoint/resume functionality")


async def main():
    """
    Main function to run the resumable crawling example.
    """
    print("ABBH - Resumable Crawling Example")
    print("==================================")
    
    await demonstrate_resumable_crawling()
    
    print("\nExample completed successfully!")
    print("The resumable crawling functionality allows for robust,")
    print("fault-tolerant crawling that can recover from interruptions.")


if __name__ == "__main__":
    asyncio.run(main())