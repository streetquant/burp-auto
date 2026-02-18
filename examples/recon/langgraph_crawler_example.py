#!/usr/bin/env python3
"""
LangGraph Integration Example for Intelligent Recursive Crawler Agent

This script demonstrates how to integrate the IntelligentRecursiveCrawlerAgent
into a LangGraph workflow. It creates a simple graph that executes the crawler
agent and processes the results.

The example shows:
1. How to define a state structure for the graph
2. How to create a node function that executes the crawler agent
3. How to define conditional edges for workflow control
4. How to compile and execute the graph
"""

import asyncio
from typing import Dict, Any, Optional
from dataclasses import dataclass, field

from langgraph.graph import StateGraph, END
from langchain_core.runnables import ConfigurableFieldSpec

# Import the crawler agent from the ABBH framework
from abbh.agents.recon.intelligent_recursive_crawler_agent import IntelligentRecursiveCrawlerAgent
from abbh.core.context.application_context import ApplicationContext
from abbh.core.browser.playwright_manager import PlaywrightManager
from abbh.core.security.stealth_engine import StealthEngine
from abbh.core.reliability.rate_limiter import RateLimiter
from abbh.core.storage.evidence_store import EvidenceStore
from abbh.integrations.llm.gemini_client import GeminiClient


# Define the state structure for the LangGraph workflow
@dataclass
class CrawlerState:
    """
    State structure for the crawler workflow in LangGraph
    """
    target_url: str = ""  # The URL to crawl
    crawler_results: Optional[Dict[str, Any]] = None  # Results from the crawler
    next_node: str = "crawl"  # The next node to execute
    error: Optional[str] = None  # Error message if any
    agent_config: Dict[str, Any] = field(default_factory=dict)  # Configuration for the crawler agent


def create_crawler_agent(state: CrawlerState) -> IntelligentRecursiveCrawlerAgent:
    """
    Create and configure the crawler agent with necessary dependencies
    """
    # Create required dependencies for the crawler agent
    # In a real implementation, these would be properly configured
    context_engine = ApplicationContext()
    playwright_manager = PlaywrightManager()
    stealth_engine = StealthEngine()
    rate_limiter = RateLimiter()
    evidence_store = EvidenceStore()
    gemini_client = GeminiClient() # Optional - can be None if not needed
    
    # Create the crawler agent
    crawler_agent = IntelligentRecursiveCrawlerAgent(
        agent_id="langgraph_crawler",
        context_engine=context_engine,
        playwright_manager=playwright_manager,
        stealth_engine=stealth_engine,
        rate_limiter=rate_limiter,
        evidence_store=evidence_store,
        gemini_client=gemini_client,
        config=state.agent_config
    )
    
    return crawler_agent


async def crawl_node(state: CrawlerState) -> Dict[str, Any]:
    """
    Node function that executes the crawler agent
    """
    print(f"Starting crawl of: {state.target_url}")
    
    try:
        # Create the crawler agent
        crawler_agent = create_crawler_agent(state)
        
        # Execute the crawler with the target URL
        results = await crawler_agent.execute(state.target_url)
        
        # Return the updated state with crawler results
        return {
            "crawler_results": results,
            "next_node": "end"
        }
        
    except Exception as e:
        print(f"Error during crawling: {str(e)}")
        return {
            "error": str(e),
            "next_node": "end"
        }


def routing_function(state: CrawlerState) -> str:
    """
    Conditional edge function that determines the next node based on state
    """
    if state.error:
        print(f"Workflow ended with error: {state.error}")
        return END
    else:
        # If no error, continue to end
        return END


async def run_langgraph_crawler_example():
    """
    Main function to demonstrate LangGraph integration with the crawler agent
    """
    print("Starting LangGraph integration example for Intelligent Recursive Crawler Agent")
    print("=" * 80)
    
    # Define the workflow graph
    workflow = StateGraph(CrawlerState)
    
    # Add nodes to the graph
    workflow.add_node("crawl", crawl_node)
    
    # Set the entry point
    workflow.set_entry_point("crawl")
    
    # Add conditional edges
    workflow.add_conditional_edges(
        "crawl",  # From the crawl node
        routing_function  # Function to determine next node
    )
    
    # Compile the graph
    app = workflow.compile()
    
    # Define the initial state
    initial_state = CrawlerState(
        target_url="https://example.com",  # Sample target URL
        agent_config={
            "crawler": {
                "strategy": {
                    "max_depth": 2,  # Limit depth for example
                    "adaptive_depth": True
                }
            },
            "max_requests": 50  # Limit requests for example
        }
    )
    
    print(f"Executing workflow with target URL: {initial_state.target_url}")
    print("This may take a few moments...")
    
    # Execute the workflow
    final_state = await app.ainvoke(initial_state)
    
    print("\n" + "=" * 80)
    print("LANGGRAPH CRAWLER WORKFLOW EXECUTION COMPLETE")
    print("=" * 80)
    
    # Print the final state
    print(f"Final state:")
    print(f"  Target URL: {final_state.target_url}")
    print(f"  Error: {final_state.error}")
    
    if final_state.crawler_results:
        print(f"  Crawler Results Available: {len(final_state.crawler_results) > 0}")
        
        # Print some key results
        results = final_state.crawler_results
        print(f"  Discovered Endpoints: {len(results.get('discovered_endpoints', []))}")
        print(f" API Endpoints: {len(results.get('api_endpoints', []))}")
        print(f"  Forms Found: {len(results.get('forms', []))}")
        print(f"  Potential Vulnerabilities: {len(results.get('potential_vulnerabilities', {}))}")
        print(f"  Technology Stack: {list(results.get('technology_stack', []))}")
        
        # Print crawl summary if available
        if 'crawl_summary' in results:
            summary = results['crawl_summary']
            print(f"  URLs Crawled: {summary.get('total_urls_crawled', 0)}")
            print(f"  Success Rate: {summary.get('success_rate', 0):.2f}")
            print(f"  Vulnerabilities Found: {summary.get('total_vulnerabilities_found', 0)}")
    
    print("\nExample completed successfully!")


if __name__ == "__main__":
    # Run the example
    asyncio.run(run_langgraph_crawler_example())