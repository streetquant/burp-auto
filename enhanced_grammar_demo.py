#!/usr/bin/env python3
"""Run the end-to-end grammar-based hunting workflow against a target."""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path
from typing import Dict, Any

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from abbh.ai_bug_hunter.ai_bug_hunter import AIBugHunter
from abbh.core.config.config import ConfigManager
from abbh.core.context.application_context import ApplicationContext
from abbh.core.resource.manager import ResourceManager
from abbh.evidence.attack_vector import AttackVector
from abbh.utils.logging import init_logging, get_logger

LOGGER = get_logger(__name__)
TEST_TARGET = "http://testphp.vulnweb.com/"


def _default_config() -> Dict[str, Any]:
    return {
        "gemini": {
            "api_key": os.getenv("GEMINI_API_KEY", ""),
            "model": "gemini-2.0-flash-exp",
            "thinking_enabled": True,
            "max_thinking_tokens": 32768,
            "thinking_temperature": 0.1,
        },
        "browser_testing": {
            "timeout": 30,
            "screenshots": True,
            "capture_console": True,
            "capture_network": True,
        },
        "output_dir": "output",
        "logging": {
            "level": "INFO",
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        },
    }


async def run_demo(target: str = TEST_TARGET) -> list[AttackVector]:
    config_manager = ConfigManager()
    loaded_config = config_manager.load_config()
    config: Dict[str, Any] = loaded_config.data if loaded_config else _default_config()

    init_logging(config.get("logging", {}).get("level", "INFO"))

    context = ApplicationContext.get_instance()
    context.cfg = config
    context.target_url = target

    LOGGER.info("Starting grammar-based demo against %s", target)

    async with ResourceManager(config) as resource_manager:
        context.browser_interaction = resource_manager.browser_interaction

        hunter = AIBugHunter(config, context)
        findings = await hunter.hunt()

        stats = await hunter.evidence_collector.get_attack_statistics()
        LOGGER.info("Attack statistics: %s", stats)

        return findings


async def main() -> int:
    if not os.getenv("GEMINI_API_KEY"):
        LOGGER.warning("GEMINI_API_KEY is not set. Gemini-powered features may be limited.")

    findings = await run_demo()

    print("\n====== SCAN SUMMARY ======")
    print(f"Target: {TEST_TARGET}")
    print(f"Total Findings: {len(findings)}")

    for idx, finding in enumerate(findings, start=1):
        print(f"\n[{idx}] {finding.vulnerability_type.value} - {finding.severity.value}")
        print(f"URL: {finding.url}")
        if finding.parameter:
            print(f"Parameter: {finding.parameter}")
        print(f"Evidence: {finding.evidence}")
        print(f"Confidence: {finding.confidence.value}")
        print(f"Source: {getattr(finding, 'source', 'unknown')}")

    print("\n==========================")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(asyncio.run(main()))
    except KeyboardInterrupt:
        print("\nDemo interrupted by user.")
        sys.exit(130)
    except Exception as exc:  # pragma: no cover - top-level safety net
        print(f"Unexpected error: {exc}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
