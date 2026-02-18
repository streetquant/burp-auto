#!/usr/bin/env python3
"""
Example usage of the AutoPrompterAgent for dynamic context generation.

This example demonstrates how to use the AutoPrompterAgent to:
1. Explore a target environment
2. Generate contextually relevant prompts
3. Optimize prompts for specific vulnerability types
"""

import asyncio
import json
from typing import Dict, Any

from abbh.agents.agent_factory import create_agent
from abbh.core.context.engine import EnhancedApplicationContextEngine


async def example_auto_prompter_usage():
    """Example of using the AutoPrompterAgent."""

    # Configuration
    config = {
        "target": "https://example.com",
        "output": {"directory": "/tmp"},
        "llm": {"provider": "gemini", "temperature": 0.7}
    }

    try:
        # Create the AutoPrompterAgent
        print("Creating AutoPrompterAgent...")
        auto_prompter = create_agent("auto_prompter", config)

        # Example context with mock data (in real usage, this would come from the application)
        context = {
            "target": "https://example.com",
            "context_engine": None  # Would be EnhancedApplicationContextEngine instance
        }

        # Run the auto-prompter analysis
        print("Running auto-prompter analysis...")
        await auto_prompter.run(context)

        # Get results
        results = context.get("auto_prompter_results", {})
        print("\n=== Auto-Prompter Results ===")
        print(f"Target: {results.get('generation_metadata', {}).get('target')}")
        print(f"Endpoints discovered: {results.get('generation_metadata', {}).get('exploration_endpoints', 0)}")
        print(f"Technologies detected: {results.get('generation_metadata', {}).get('detected_technologies', 0)}")

        # Display generated prompt
        prompt_data = results.get("generated_prompt", {})
        if prompt_data and "main_prompt" in prompt_data:
            print("\n=== Generated Main Prompt ===")
            print(prompt_data["main_prompt"])

        # Display vulnerability-specific prompts
        vuln_prompts = prompt_data.get("vulnerability_prompts", {})
        if vuln_prompts:
            print("\n=== Vulnerability-Specific Prompts ===")
            for vuln_type, prompt in vuln_prompts.items():
                print(f"{vuln_type.upper()}: {prompt}")

        # Display approach recommendations
        recommendations = prompt_data.get("approach_recommendations", {})
        if recommendations:
            print("\n=== Approach Recommendations ===")
            print(f"Testing strategy: {recommendations.get('testing_strategy')}")
            print(f"Priority vulnerabilities: {recommendations.get('priority_vulnerabilities', [])}")
            print(f"Testing sequence: {recommendations.get('testing_sequence', [])}")

        # Demonstrate vulnerability-specific prompt optimization
        print("\n=== Vulnerability-Specific Optimization Example ===")
        sqli_prompt = auto_prompter.optimize_prompt_for_vulnerability(
            "sqli",
            {"database_detected": True}
        )
        print(f"SQLi optimized prompt: {sqli_prompt}")

        xss_prompt = auto_prompter.optimize_prompt_for_vulnerability(
            "xss",
            {"client_side_tech": True}
        )
        print(f"XSS optimized prompt: {xss_prompt}")

        # Get exploration summary
        summary = auto_prompter.get_exploration_summary()
        print("\n=== Exploration Summary ===")
        for key, value in summary.items():
            print(f"{key}: {value}")

    except Exception as e:
        print(f"Error in example: {e}")
        import traceback
        traceback.print_exc()


async def example_with_context_engine():
    """Example using AutoPrompterAgent with EnhancedApplicationContextEngine."""

    config = {
        "target": "https://example.com",
        "output": {"directory": "/tmp"},
        "llm": {"provider": "gemini", "temperature": 0.7}
    }

    try:
        # Create context engine
        print("Creating EnhancedApplicationContextEngine...")
        context_engine = EnhancedApplicationContextEngine(config)

        # Create auto-prompter with context engine
        auto_prompter = create_agent("auto_prompter", config)

        # Context with real context engine
        context = {
            "target": "https://example.com",
            "context_engine": context_engine
        }

        print("Running auto-prompter with context engine...")
        await auto_prompter.run(context)

        # Display results
        results = context.get("auto_prompter_results", {})
        print("\n=== Results with Context Engine ===")
        print(json.dumps(results.get("exploration", {}), indent=2))

    except Exception as e:
        print(f"Error with context engine example: {e}")


if __name__ == "__main__":
    print("AutoPrompterAgent Example")
    print("=" * 50)

    # Run basic example
    asyncio.run(example_auto_prompter_usage())

    print("\n" + "=" * 50)
    print("Example with Context Engine")
    print("=" * 50)

    # Run example with context engine (if available)
    # asyncio.run(example_with_context_engine())