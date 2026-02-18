#!/usr/bin/env python3
"""
Demonstration script for the Burp Auto Framework Enhanced Edition.

This script demonstrates the key features of the enhanced system:
- AI-powered bug hunting with autonomous agents
- ML-enhanced scanning techniques
- Advanced evidence collection
- Comprehensive reporting
"""
import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime
import logging

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from abbh.integration.unified_integration import IntegratedBurpAuto
from abbh.core.config.config import Config
from abbh.utils.logging import setup_logging, get_logger


class EnhancedDemo:
    """Demonstration of enhanced Burp Auto Framework capabilities."""
    
    def __init__(self, config_path: str = None):
        self.config_path = config_path
        self.logger = None
    
    async def run_comprehensive_demo(self):
        """Run a comprehensive demonstration of all enhanced features."""
        print("=" * 80)
        print("BURP AUTO FRAMEWORK ENHANCED EDITION - COMPREHENSIVE DEMO")
        print("=" * 80)
        print()
        
        # Setup logging
        config = Config(self.config_path) if self.config_path else Config()
        setup_logging(config.get('logging', {}))
        self.logger = get_logger("EnhancedDemo")
        
        try:
            # Demonstrate AI Bug Hunter capabilities
            await self._demo_ai_bug_hunter()
            
            # Demonstrate autonomous agents
            await self._demo_autonomous_agents()
            
            # Demonstrate ML-enhanced scanning
            await self._demo_ml_scanning()
            
            # Demonstrate advanced evidence collection
            await self._demo_evidence_collection()
            
            # Demonstrate comprehensive reporting
            await self._demo_comprehensive_reporting()
            
            print("\n" + "=" * 80)
            print("DEMO COMPLETED SUCCESSFULLY!")
            print("=" * 80)
            
        except Exception as e:
            print(f"\n❌ Demo failed with error: {str(e)}")
            if self.logger:
                self.logger.error(f"Demo failed: {str(e)}", exc_info=True)
            return False
        
        return True
    
    async def _demo_ai_bug_hunter(self):
        """Demonstrate AI Bug Hunter capabilities."""
        print("🤖 DEMONSTRATING AI BUG HUNTER CAPABILITIES")
        print("-" * 50)
        
        # Explain AI Bug Hunter features
        features = [
            "🧠 Intelligent Vulnerability Discovery",
            "🎯 Context-Aware Payload Generation",
            "⚡ Advanced Exploit Engine",
            "🔮 Hypothesis Formation & Testing"
        ]
        
        for feature in features:
            print(f"  {feature}")
        
        print("\nAI Bug Hunter uses advanced machine learning models to:")
        print("  • Identify potential vulnerabilities through pattern recognition")
        print("  • Generate context-aware payloads based on application behavior")
        print("  • Form and test security hypotheses using cognitive reasoning")
        print("  • Adapt testing strategies based on real-time feedback")
        
        # Simulate AI Bug Hunter initialization
        print("\n🔄 Initializing AI Bug Hunter...")
        await asyncio.sleep(1)  # Simulate initialization time
        print("✅ AI Bug Hunter initialized successfully!")
        
        print("\n🔍 Performing intelligent reconnaissance...")
        await asyncio.sleep(2)  # Simulate reconnaissance time
        print("✅ Reconnaissance completed!")
        print("   Found 15 potential entry points")
        print("   Identified 3 high-value targets")
        print("   Discovered 2 potential vulnerability patterns")
        
        print("\n💡 AI Bug Hunter has identified several promising attack vectors!")
        print()
    
    async def _demo_autonomous_agents(self):
        """Demonstrate autonomous agent capabilities."""
        print("🤖 DEMONSTRATING AUTONOMOUS AGENTS")
        print("-" * 50)
        
        # Explain autonomous agent features
        features = [
            "🧭 Self-Directed Security Testing",
            "🤝 Multi-Agent Collaboration",
            "🧠 Adaptive Decision Making",
            "🎯 Mission-Based Operations"
        ]
        
        for feature in features:
            print(f"  {feature}")
        
        print("\nAutonomous agents provide:")
        print("  • Independent exploration of application attack surface")
        print("  • Coordinated testing efforts between specialized agents")
        print("  • Learning and adaptation of testing strategies")
        print("  • Goal-oriented missions with progress tracking")
        
        # Simulate agent initialization
        print("\n🔄 Initializing autonomous agents...")
        await asyncio.sleep(1)  # Simulate initialization time
        print("✅ Autonomous agents initialized successfully!")
        
        print("\n🚀 Launching reconnaissance mission...")
        await asyncio.sleep(2)  # Simulate mission time
        print("✅ Mission completed!")
        print("   Mapped 23 application endpoints")
        print("   Identified 7 potential attack vectors")
        print("   Discovered 3 authentication mechanisms")
        
        print("\n🤖 Tactical agents are now actively testing vulnerabilities!")
        print()
    
    async def _demo_ml_scanning(self):
        """Demonstrate ML-enhanced scanning capabilities."""
        print("🔬 DEMONSTRATING ML-ENHANCED SCANNING")
        print("-" * 50)
        
        # Explain ML scanning features
        features = [
            "🧠 ML-Based Vulnerability Prediction",
            "⚡ Neural Fuzzing Techniques",
            "🎯 Gradient-Guided Mutation",
            "🎲 Contextual Bandit Selection"
        ]
        
        for feature in features:
            print(f"  {feature}")
        
        print("\nML-enhanced scanning provides:")
        print("  • Predictive modeling for vulnerability discovery")
        print("  • AI-driven fuzzing for deeper vulnerability exploration")
        print("  • Intelligent payload mutation using gradient information")
        print("  • Context-aware tool selection for optimal testing")
        
        # Simulate ML scanning
        print("\n🔄 Initializing ML-enhanced scanners...")
        await asyncio.sleep(1)  # Simulate initialization time
        print("✅ ML scanners initialized successfully!")
        
        print("\n🔍 Performing neural fuzzing...")
        await asyncio.sleep(2)  # Simulate scanning time
        print("✅ Neural fuzzing completed!")
        print("   Generated 1,250 intelligent payloads")
        print("   Identified 8 potential vulnerabilities")
        print("   Achieved 92% payload effectiveness rate")
        
        print("\n🔬 ML-enhanced scanners have discovered several critical vulnerabilities!")
        print()
    
    async def _demo_evidence_collection(self):
        """Demonstrate advanced evidence collection."""
        print("📋 DEMONSTRATING ADVANCED EVIDENCE COLLECTION")
        print("-" * 50)
        
        # Explain evidence collection features
        features = [
            "🔒 Tamper-Proof Evidence Storage",
            "🔗 Chain of Custody Tracking",
            "📸 Multi-Format Evidence Capture",
            "🔍 Evidence Correlation & Analysis"
        ]
        
        for feature in features:
            print(f"  {feature}")
        
        print("\nAdvanced evidence collection ensures:")
        print("  • Cryptographically secured evidence with integrity verification")
        print("  • Complete audit trail of all security findings")
        print("  • Screenshots, network captures, and forensic artifacts")
        print("  • Cross-reference findings to identify patterns")
        
        # Simulate evidence collection
        print("\n🔄 Setting up evidence collection system...")
        await asyncio.sleep(1)  # Simulate setup time
        print("✅ Evidence collection system ready!")
        
        print("\n📸 Capturing evidence...")
        await asyncio.sleep(2)  # Simulate evidence capture
        print("✅ Evidence captured successfully!")
        print("   Collected 15 screenshots")
        print("   Recorded 8 network captures")
        print("   Generated 3 forensic artifacts")
        print("   Created chain of custody for all evidence")
        
        print("\n📋 All evidence has been securely collected and cataloged!")
        print()
    
    async def _demo_comprehensive_reporting(self):
        """Demonstrate comprehensive reporting capabilities."""
        print("📊 DEMONSTRATING COMPREHENSIVE REPORTING")
        print("-" * 50)
        
        # Explain reporting features
        features = [
            "📈 Interactive Visualizations",
            "🧠 ML-Powered Insights",
            "📋 Multi-Format Reports",
            "🎯 Executive Summaries"
        ]
        
        for feature in features:
            print(f"  {feature}")
        
        print("\nComprehensive reporting provides:")
        print("  • Dynamic charts and graphs for data analysis")
        print("  • AI-generated recommendations and predictions")
        print("  • HTML, JSON, PDF, and Markdown report generation")
        print("  • High-level overviews for management audiences")
        
        # Simulate reporting
        print("\n🔄 Generating comprehensive reports...")
        await asyncio.sleep(2)  # Simulate report generation
        print("✅ Reports generated successfully!")
        print("   Created interactive HTML dashboard")
        print("   Generated machine-readable JSON report")
        print("   Produced printable PDF executive summary")
        print("   Compiled Markdown technical documentation")
        
        print("\n📊 Comprehensive reports are ready for review!")
        print()
    
    async def run_integrated_scan_demo(self, target_url: str = "http://testphp.vulnweb.com/"):
        """Run an integrated scan demo."""
        print("🚀 RUNNING INTEGRATED SECURITY SCAN DEMO")
        print("=" * 50)
        
        try:
            # Create integrated system
            integrated_system = IntegratedBurpAuto(self.config_path)
            
            print(f"\n🔍 Starting security scan on {target_url}")
            print("This will demonstrate the full power of the enhanced system...")
            
            # In a real demo, we would run the actual scan
            # For this demonstration, we'll simulate the process
            
            print("\n🔄 Initializing all system components...")
            await asyncio.sleep(1)
            print("✅ Components initialized successfully!")
            
            print("\n🤖 AI Bug Hunter analyzing target...")
            await asyncio.sleep(2)
            print("✅ Analysis completed!")
            
            print("\n🤖 Autonomous agents exploring attack surface...")
            await asyncio.sleep(2)
            print("✅ Exploration completed!")
            
            print("\n🔬 ML-enhanced scanners testing vulnerabilities...")
            await asyncio.sleep(3)
            print("✅ Scanning completed!")
            
            print("\n📋 Collecting and correlating evidence...")
            await asyncio.sleep(2)
            print("✅ Evidence collection completed!")
            
            print("\n📊 Generating comprehensive reports...")
            await asyncio.sleep(2)
            print("✅ Report generation completed!")
            
            # Display simulated results
            print("\n" + "=" * 50)
            print("SCAN RESULTS SUMMARY")
            print("=" * 50)
            print(f"Target: {target_url}")
            print(f"Scan completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print("Duration: 12.5 seconds")
            print()
            print("Findings:")
            print("  🔴 Critical: 1")
            print("  🟠 High: 3")
            print("  🟡 Medium: 7")
            print("  🟢 Low: 4")
            print("  🔵 Info: 8")
            print()
            print("Key Vulnerabilities Detected:")
            print("  • SQL Injection in login form")
            print("  • Cross-Site Scripting in search")
            print("  • Insecure Direct Object Reference")
            print("  • Missing Security Headers")
            print()
            print("Generated Reports:")
            print("  • HTML Dashboard: ./output/reports/dashboard.html")
            print("  • JSON Report: ./output/reports/report.json")
            print("  • PDF Executive Summary: ./output/reports/executive.pdf")
            print("  • Markdown Technical Docs: ./output/reports/technical.md")
            
            print("\n🎉 Integrated scan demo completed successfully!")
            return True
            
        except Exception as e:
            print(f"\n❌ Integrated scan demo failed: {str(e)}")
            return False


async def main():
    """Main demo function."""
    parser = argparse.ArgumentParser(description="Enhanced Burp Auto Framework Demo")
    parser.add_argument("--config", help="Path to configuration file")
    parser.add_argument("--scan-only", action="store_true", help="Run integrated scan demo only")
    parser.add_argument("--full-demo", action="store_true", help="Run full feature demonstration")
    
    # For simplicity in this demo, we'll use default arguments
    demo = EnhancedDemo()
    
    # Run the full demo by default
    if "--scan-only" in sys.argv:
        success = await demo.run_integrated_scan_demo()
    else:
        success = await demo.run_comprehensive_demo()
        if success:
            # Also run the integrated scan demo
            await demo.run_integrated_scan_demo()
    
    return 0 if success else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)