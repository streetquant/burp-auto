#!/usr/bin/env python3
"""
Simple test to check if the crawler agent can be created
"""
import asyncio
from abbh.agents.agent_factory import EnhancedAgentFactory


def main():
    # Initialize configuration
    config = {
        "target": {
            "primary_url": "http://testphp.vulnweb.com/"
        },
        "output": {
            "directory": "./output"
        }
    }
    
    # Create agent factory
    factory = EnhancedAgentFactory(config)
    
    print("Available agents:")
    available_agents = factory.get_available_agents()
    for agent in sorted(available_agents):
        if 'crawler' in agent.lower():
            print(f"  - {agent}")
    
    print("\nCreating Intelligent Recursive Crawler...")
    crawler = factory.create_agent(
        "intelligent_recursive_crawler",
        agent_id="test_crawler",
        config=config
    )
    
    if crawler:
        print("Crawler created successfully!")
        print(f"Agent type: {type(crawler)}")
    else:
        print("Failed to create crawler agent")


if __name__ == "__main__":
    main()