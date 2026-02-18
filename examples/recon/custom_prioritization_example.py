#!/usr/bin/env python3
"""
Custom Prioritization Example for IntelligentRecursiveCrawlerAgent

This script demonstrates how to implement and use custom URL prioritization
with the IntelligentRecursiveCrawlerAgent by creating a CustomCrawlerAgent
that inherits from the base class and overrides the _calculate_url_priority method.
"""

import asyncio
from typing import Dict, Any, Optional
from urllib.parse import urlparse
import re

# Import the base crawler agent and dependencies
from abbh.agents.recon.intelligent_recursive_crawler_agent import IntelligentRecursiveCrawlerAgent, CrawlNode
from abbh.core.context.application_context import ApplicationContext
from abbh.core.browser.playwright_manager import PlaywrightManager
from abbh.core.security.stealth_engine import StealthEngine
from abbh.core.reliability.rate_limiter import RateLimiter
from abbh.core.storage.evidence_store import EvidenceStore
from abbh.integrations.llm.gemini_client import GeminiClient


class CustomCrawlerAgent(IntelligentRecursiveCrawlerAgent):
    """
    Custom crawler agent that implements custom URL prioritization logic.
    
    This class inherits from IntelligentRecursiveCrawlerAgent and overrides
    the _calculate_url_priority method to implement custom prioritization logic
    that prioritizes URLs with specific patterns like '/api/v2' or specific
    parameter combinations.
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.custom_priority_config = {
            'api_v2_boost': 2.0,  # Boost factor for API v2 endpoints
            'admin_boost': 1.8,   # Boost factor for admin endpoints
            'critical_params': {  # Parameters that indicate high-value targets
                'id', 'user_id', 'session', 'token', 'api_key', 'password'
            },
            'param_combination_boost': 1.5  # Boost for critical param combinations
        }
    
    async def _calculate_url_priority(
        self, 
        node: CrawlNode, 
        parent_node: CrawlNode, 
        parent_crawl_result: Dict[str, Any]
    ) -> float:
        """
        Override the base class method to implement custom prioritization logic.
        
        Custom logic:
        1. Prioritize URLs with '/api/v2' pattern (newer APIs often have more endpoints)
        2. Boost URLs with critical parameters (id, user_id, session, etc.)
        3. Prioritize admin-related URLs
        4. Boost URLs with specific parameter combinations
        5. Apply custom logic for certain URL patterns
        """
        # Start with the base priority calculation
        priority = await super()._calculate_url_priority(node, parent_node, parent_crawl_result)
        
        # Custom logic: Boost priority for API v2 endpoints
        if '/api/v2' in node.url.lower():
            priority *= self.custom_priority_config['api_v2_boost']
            print(f"  - Boosted priority for API v2 endpoint: {node.url}")
        
        # Custom logic: Boost for admin endpoints
        if any(pattern in node.url.lower() for pattern in ['/admin', '/dashboard', '/manage']):
            priority *= self.custom_priority_config['admin_boost']
            print(f"  - Boosted priority for admin endpoint: {node.url}")
        
        # Custom logic: Boost for URLs with critical parameters
        critical_params_found = node.discovered_params & self.custom_priority_config['critical_params']
        if critical_params_found:
            param_boost = len(critical_params_found) * 0.3
            priority += param_boost
            print(f"  - Boosted priority for critical params {critical_params_found} in: {node.url}")
        
        # Custom logic: Boost for specific parameter combinations
        all_params = node.discovered_params
        if 'id' in all_params and 'user' in all_params:
            priority *= self.custom_priority_config['param_combination_boost']
            print(f"  - Boosted priority for ID+USER param combination in: {node.url}")
        
        # Custom logic: Deprioritize static assets
        static_patterns = [r'\.(css|js|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$']
        if any(re.search(pattern, node.url, re.IGNORECASE) for pattern in static_patterns):
            priority *= 0.1  # Significant penalty for static assets
            print(f"  - Deprioritized static asset: {node.url}")
        
        # Custom logic: Boost for endpoints with potential business logic
        business_logic_patterns = [
            r'/order', r'/payment', r'/billing', r'/cart', 
            r'/checkout', r'/transaction', r'/account'
        ]
        if any(re.search(pattern, node.url, re.IGNORECASE) for pattern in business_logic_patterns):
            priority *= 1.6
            print(f"  - Boosted priority for business logic endpoint: {node.url}")
        
        return priority


async def create_mocked_dependencies() -> Dict[str, Any]:
    """
    Create mocked dependencies for the crawler agent.
    In a real scenario, these would be properly initialized objects.
    """
    # Create minimal mocked dependencies
    mock_context = ApplicationContext()
    mock_playwright = PlaywrightManager()
    mock_stealth = StealthEngine()
    mock_rate_limiter = RateLimiter()
    mock_evidence_store = EvidenceStore()
    
    # For this example, we won't use a real Gemini client
    mock_gemini_client = None
    
    return {
        'context_engine': mock_context,
        'playwright_manager': mock_playwright,
        'stealth_engine': mock_stealth,
        'rate_limiter': mock_rate_limiter,
        'evidence_store': mock_evidence_store,
        'gemini_client': mock_gemini_client,
        'config': {
            'target': {'primary_url': 'https://example.com'},
            'max_requests': 10,
            'crawler': {
                'strategy': {
                    'max_depth': 3,
                    'priority_patterns': [r'/api', r'/admin'],
                    'depriority_patterns': [r'/static', r'/css', r'/js']
                }
            }
        }
    }


async def demonstrate_custom_prioritization():
    """
    Demonstrate the custom prioritization by calling the method directly
    with sample URLs and printing the results.
    """
    print("Custom Prioritization Example for IntelligentRecursiveCrawlerAgent")
    print("=" * 70)
    
    # Create mocked dependencies
    dependencies = await create_mocked_dependencies()
    
    # Initialize the custom crawler agent with mocked dependencies
    custom_crawler = CustomCrawlerAgent(
        agent_id="custom-prioritization-demo",
        **dependencies
    )
    
    # Create a parent node for context
    parent_node = CrawlNode(
        url="https://example.com/home",
        depth=0,
        discovered_params={'session': 'abc123'}
    )
    
    # Sample parent crawl result
    parent_crawl_result = {
        'status_code': 200,
        'headers': {'content-type': 'text/html'},
        'technologies': ['react', 'nodejs']
    }
    
    # Test URLs with different patterns to demonstrate custom prioritization
    test_urls = [
        "https://example.com/api/v2/users",
        "https://example.com/admin/dashboard",
        "https://example.com/static/style.css",
        "https://example.com/user/profile?id=123",
        "https://example.com/order/checkout?user=test&id=456",
        "https://example.com/api/v1/status",
        "https://example.com/payment/processing?token=secret",
        "https://example.com/images/logo.png",
        "https://example.com/billing/invoice?account=premium",
        "https://example.com/transaction/history"
    ]
    
    print("\nTesting custom prioritization logic:")
    print("-" * 50)
    
    # Test each URL and show the calculated priority
    for url in test_urls:
        # Create a crawl node for the test URL
        test_node = CrawlNode(
            url=url,
            depth=1,
            discovered_params=set()
        )
        
        # Parse URL to extract parameters
        parsed = urlparse(url)
        if parsed.query:
            # Simple parameter extraction (in a real scenario, you'd use parse_qs)
            params = [p.split('=')[0] for p in parsed.query.split('&') if '=' in p]
            test_node.discovered_params = set(params)
        
        print(f"\nURL: {url}")
        print(f"Parameters: {test_node.discovered_params}")
        
        # Calculate priority using the custom method
        priority = await custom_crawler._calculate_url_priority(
            test_node, parent_node, parent_crawl_result
        )
        
        print(f"Calculated Priority: {priority:.2f}")
    
    print("\n" + "=" * 70)
    print("Custom prioritization demonstration completed!")
    print("\nKey Custom Logic Implemented:")
    print("1. API v2 endpoints get 2x priority boost")
    print("2. Admin endpoints get 1.8x priority boost")
    print("3. URLs with critical params (id, user_id, session, etc.) get additional boost")
    print("4. Specific parameter combinations get bonus priority")
    print("5. Static assets get significantly reduced priority")
    print("6. Business logic endpoints (order, payment, billing) get priority boost")


# Example of how to run the crawler with custom prioritization
async def run_custom_crawler_example():
    """
    Example of how to initialize and run the custom crawler in a real scenario.
    This is just a conceptual example since we're using mocked dependencies.
    """
    print("\nRunning Custom Crawler Example (Conceptual):")
    print("-" * 45)
    
    # Create mocked dependencies
    dependencies = await create_mocked_dependencies()
    
    # Initialize the custom crawler agent
    custom_crawler = CustomCrawlerAgent(
        agent_id="custom-crawler-example",
        **dependencies
    )
    
    print("Custom crawler initialized with custom prioritization logic")
    print("When executed, this crawler would prioritize URLs according to custom rules")


if __name__ == "__main__":
    # Run the demonstration
    asyncio.run(demonstrate_custom_prioritization())
    
    # Show the conceptual example
    asyncio.run(run_custom_crawler_example())