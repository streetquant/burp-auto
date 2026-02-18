#!/usr/bin/env python3
"""
Main entry point for the Burp Auto Framework.

This script demonstrates the complete integrated system with:
- AI Bug Hunter with autonomous agents
- ML-enhanced scanners
- Advanced evidence collection
- Comprehensive reporting
- Configuration system
- Logging and error handling
"""
import asyncio
import argparse
import sys
import os
from pathlib import Path
import json
import logging
from typing import Optional, Dict, Any
from urllib.parse import urlparse

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

import typer
from abbh.ai_bug_hunter.ai_bug_hunter import AIBugHunter
from abbh.core.context.application_context import ApplicationContext
from abbh.core.config.config import ConfigManager, DefaultConfigLoader
from abbh.core.resource.manager import ResourceManager
from abbh.utils.logging import init_logging, get_logger
from abbh.analyzers.flow_mapper import FlowMapper
from abbh.repeater.repeater import Repeater
from abbh.analyzers.browser_analyzer import BrowserAnalyzer
from abbh.recon.port_scanner import PortScanner
from abbh.recon.csp_evaluator import CSPEvaluator
from abbh.agents.recon.hakrawler_features import HakrawlerFeatures
from abbh.integrations.external_tools.wappalyzer_wrapper import WappalyzerWrapper
from abbh.analyzers.tech_analyzer import TechAnalyzer
from abbh.supply_chain.supply_chain_analyzer import SupplyChainSecurityAnalyzer
from abbh.analyzers.logic_mapper import LogicMapper
from abbh.analyzers.js_analyzer import JSAnalyzer
from abbh.intercept.traffic_store import TrafficStore


def get_config():
    """Get configuration using ConfigManager"""
    config_manager = ConfigManager()
    config = config_manager.load_config()
    return config.data if config else {}


def get_context():
    """Get application context instance"""
    return ApplicationContext.get_instance()


app = typer.Typer()


@app.command()
async def scan(url: str):
    """
    Run a full, AI-powered security scan against a single target URL.
    """
    init_logging("INFO")
    config = get_config()  # Assumes a default config
    context = get_context()
    context.cfg = config
    context.target_url = url  # Set target_url instead of target

    async with ResourceManager(config) as resource_manager:
        context.browser_interaction = resource_manager.browser_interaction
        
        ai_hunter = AIBugHunter(config, context)
        findings = await ai_hunter.hunt()
        
        # Print summary of findings
        print("\n" + "="*80)
        print("AI BUG HUNTER SCAN RESULTS")
        print("="*80)
        print(f"Target: {url}")
        print(f"Findings: {len(findings)} vulnerabilities discovered")
        
        if findings:
            print("\nVulnerabilities found:")
            for i, finding in enumerate(findings, 1):
                print(f" {i}. {finding.vulnerability_type.value} - {finding.severity.value.upper()}")
                print(f"      URL: {finding.url}")
                if finding.parameter:
                    print(f"      Parameter: {finding.parameter}")
                print(f"      Confidence: {finding.confidence.value}")
        
        print("="*80)


async def run_demo_workflow(target_url: str = "http://testphp.vulnweb.com/") -> int:
    """
    Run a comprehensive demo workflow showing all system capabilities.
    
    Args:
        target_url: The target URL to demonstrate on
        
    Returns:
        Exit code (0 for success, 1 for error)
    """
    try:
        # Load default configuration
        config = get_config()
        
        # Setup logging
        init_logging(config.get('logging', {}).get('level', 'INFO'))
        logger = get_logger("main")
        
        print("\n" + "="*80)
        print("BURP-AUTO COMPREHENSIVE DEMONSTRATION")
        print("="*80)
        print(f"Target: {target_url}")
        print("Demonstrating complete system integration with ML-enhanced capabilities...")
        print("="*80)
        
        # Create application context
        context = ApplicationContext.get_instance()
        context.cfg = config
        context.target_url = target_url  # Set target_url instead of target
        
        # Initialize resource manager and AI Bug Hunter
        async with ResourceManager(config) as resource_manager:
            context.browser_interaction = resource_manager.browser_interaction
            
            # --- Demonstrate new features ---
            
            # 1. Port Scanner
            print("\n--- Running Port Scan ---")
            port_scanner = PortScanner(urlparse(target_url).hostname)
            open_ports = await port_scanner.scan_ports([80, 443, 8080])
            print(f"Open ports: {open_ports}")

            # 2. Wappalyzer and Tech Analyzer
            print("\n--- Running Technology Detection ---")
            wappalyzer = WappalyzerWrapper()
            tech_analyzer = TechAnalyzer()
            if wappalyzer.wappalyzer:
                # In a real scenario, you'd get html and headers from a request
                technologies = await wappalyzer.analyze(target_url, "", {})
                print(f"Detected technologies: {list(technologies.keys())}")
                if technologies:
                    vulnerabilities = await tech_analyzer.find_vulnerabilities(technologies)
                    print(f"Potential vulnerabilities: {vulnerabilities}")

            # 3. Supply Chain Analysis
            print("\n--- Running Supply Chain Analysis ---")
            supply_chain_analyzer = SupplyChainSecurityAnalyzer(config)
            # Assuming the project is in the current directory
            findings = supply_chain_analyzer.analyze(".")
            print(f"Supply chain findings: {len(findings)}")
            sbom = supply_chain_analyzer.generate_sbom()
            print("Generated SBOM (CycloneDX format):")
            print(sbom)
            
            ai_hunter = AIBugHunter(config, context)
            findings = await ai_hunter.hunt()
            
            # Output results
            print("\n" + "="*80)
            print("DEMO SCAN RESULTS")
            print("="*80)
            print(f"Target: {target_url}")
            print(f"Findings: {len(findings)} vulnerabilities discovered")
            
            if findings:
                print("\nVulnerabilities found:")
                for i, finding in enumerate(findings, 1):
                    print(f"  {i}. {finding.vulnerability_type} - {finding.severity.upper()}")
                    print(f"      URL: {finding.url}")
                    if finding.parameter:
                        print(f"      Parameter: {finding.parameter}")
                    print(f"      Confidence: {finding.confidence.value}")
        
        print("\n" + "="*80)
        print("DEMO WORKFLOW COMPLETED SUCCESSFULLY")
        print("="*80)
        
        return 0
        
    except KeyboardInterrupt:
        print("\nDemo interrupted by user.")
        return 130
    except Exception as e:
        print(f"Error running demo: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


async def show_status(config_path: Optional[str] = None) -> int:
    """
    Show the current status of the system.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Exit code (0 for success, 1 for error)
    """
    try:
        # Load configuration
        config = get_config()
        
        # Setup logging
        init_logging(config.get('logging', {}).get('level', 'INFO'))
        logger = get_logger("main")
        
        logger.info("Checking system status")
        
        # Create a basic status report
        status = {
            "status": "running",
            "modules_loaded": [
                "ai_bug_hunter",
                "resource_manager",
                "context_engine",
                "evidence_store"
            ],
            "config_loaded": bool(config),
            "timestamp": str(Path(__file__).stat().st_mtime)
        }
        
        # Output status
        print("\n" + "="*50)
        print("SYSTEM STATUS")
        print("="*50)
        print(json.dumps(status, indent=2, default=str))
        print("="*50)
        
        return 0
        
    except Exception as e:
        print(f"Error checking status: {str(e)}")
        return 1


def validate_target_url(url: str) -> bool:
    """
    Validate that the target URL is properly formatted.
    
    Args:
        url: URL to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not url:
        return False
    
    # Basic URL validation
    if not url.startswith(('http://', 'https://')):
        return False
    
    # Check for reasonable length
    if len(url) > 2048:  # Standard browser limit
        return False
    
    return True


def setup_argument_parser() -> argparse.ArgumentParser:
    """Setup command line argument parser."""
    parser = argparse.ArgumentParser(
        description="Burp Auto Framework - Advanced AI-powered Web Security Testing",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s scan https://example.com
 %(prog)s scan https://example.com --config ./my-config.yaml
  %(prog)s scan https://example.com --output ./my-results
  %(prog)s demo
 %(prog)s status
        """
    )
    
    # Create subparsers for different commands
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Scan command
    scan_parser = subparsers.add_parser('scan', help='Run a security scan')
    scan_parser.add_argument('target_url', help='Target URL to scan')
    scan_parser.add_argument('--config', '-c', help='Path to configuration file')
    scan_parser.add_argument('--output', '-o', help='Output directory for results')
    
    # Demo command
    demo_parser = subparsers.add_parser('demo', help='Run comprehensive demo workflow')
    demo_parser.add_argument('--target_url', '-t', default='http://testphp.vulnweb.com/',
                            help='Target URL for demo (default: http://testphp.vulnweb.com/)')
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Show system status')
    status_parser.add_argument('--config', '-c', help='Path to configuration file')
    
    return parser


async def main_async() -> int:
    """Async main function."""
    # Setup argument parser
    parser = setup_argument_parser()
    args = parser.parse_args()
    
    # Handle different commands
    if args.command == 'scan':
        # Validate target URL
        if not validate_target_url(args.target_url):
            print("Error: Invalid target URL. Must start with http:// or https://")
            return 1
        
        # Run scan via typer
        await scan(args.target_url)
        return 0
    
    elif args.command == 'demo':
        # Run demo workflow
        return await run_demo_workflow(args.target_url)
    
    elif args.command == 'status':
        # Show status
        return await show_status(args.config)
    
    else:
        # Show help if no command specified
        parser.print_help()
        return 0


def main() -> int:
    """Main entry point."""
    try:
        return asyncio.run(main_async())
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        return 130
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)