#!/usr/bin/env python3
"""
Comprehensive test script for ABBH enhancements with BWASP integration.
This script validates all new modules against a test target.
"""

import asyncio
import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from abbh.agents.strategic.vulnerability_correlation_engine import (
    MultiModalVulnerabilityCorrelationEngine,
)
from abbh.agents.recon.attack_surface_evolution_tracker import (
    AttackSurfaceEvolutionTracker,
)
from abbh.agents.tactical.contextual_payload_generator import (
    ContextualPayloadGenerator,
)
from abbh.agents.orchestration.intelligent_tool_orchestrator import (
    IntelligentToolOrchestrator,
)
from abbh.agents.recon.bwasp_attack_patterns import BWASPAttackPatternIntegration
from abbh.core.storage.evidence_store import EvidenceStore
from abbh.integrations.llm.gemini_enhanced import EnhancedGeminiClient

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class EnhancementTester:
    """Tests all enhancement modules."""

    def __init__(self, target_url: str, output_dir: str):
        self.target_url = target_url
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load configuration
        self.config = self._load_config()
        
        # Initialize evidence store
        self.evidence_store = EvidenceStore(str(self.output_dir))
        
        # Test results
        self.results = {
            "target": target_url,
            "timestamp": datetime.now().isoformat(),
            "tests": {},
            "summary": {},
        }

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration with all enhancements enabled."""
        return {
            "target_url": self.target_url,
            "vulnerability_correlation": {
                "enabled": True,
                "models": {
                    "temporal": {"enabled": True, "time_window_hours": 24},
                    "spatial": {"enabled": True},
                    "behavioral": {"enabled": True},
                    "semantic": {"enabled": True, "similarity_threshold": 0.6},
                },
                "chain_generation": {
                    "max_chain_length": 5,
                    "exploitability_threshold": 0.7,
                },
            },
            "attack_surface_evolution": {
                "enabled": True,
                "tracking": {
                    "snapshot_interval_hours": 6,
                    "retention_days": 30,
                },
                "prediction_models": {
                    "endpoint_prediction": {"enabled": True},
                    "parameter_evolution": {"enabled": True},
                    "technology_drift": {"enabled": True},
                },
            },
            "contextual_payload_generation": {
                "enabled": True,
                "ai_generation": {
                    "use_gemini": True,
                    "temperature": 0.3,
                    "max_variants_per_type": 20,  # Reduced for testing
                },
                "evasion_techniques": {
                    "waf_bypass": True,
                    "encoding_variations": True,
                },
            },
            "intelligent_tool_orchestration": {
                "enabled": True,
                "ai_tool_selection": {
                    "use_gemini_recommendations": True,
                },
                "execution_planning": {
                    "parallel_execution": False,  # Sequential for testing
                },
            },
            "bwasp_integration": {
                "enabled": True,
                "pattern_detection": {
                    "sql_injection": True,
                    "xss": True,
                    "ssrf": True,
                    "cors": True,
                    "open_redirect": True,
                },
            },
        }

    async def test_bwasp_patterns(self) -> Dict[str, Any]:
        """Test BWASP attack pattern integration."""
        logger.info("🔍 Testing BWASP Attack Pattern Integration...")
        
        try:
            agent = BWASPAttackPatternIntegration(self.config)
            
            # Simulate discovered endpoints
            context = {
                "target_url": self.target_url,
                "discovered_endpoints": [
                    f"{self.target_url}/search",
                    f"{self.target_url}/login",
                    f"{self.target_url}/admin",
                    f"{self.target_url}/api/users",
                ],
                "http_responses": [
                    {
                        "url": f"{self.target_url}/search?q=test",
                        "status_code": 200,
                        "headers": {"Server": "Apache", "X-Powered-By": "PHP/7.4"},
                        "body": "Search results...",
                    }
                ],
            }
            
            result = await agent.run(context)
            
            self.results["tests"]["bwasp_patterns"] = {
                "status": "passed",
                "attack_vectors_found": result.get("attack_vectors_found", 0),
                "types_detected": list(result.get("summary", {}).get("by_type", {}).keys()),
            }
            
            logger.info(f"✅ BWASP: Found {result.get('attack_vectors_found', 0)} attack vectors")
            return result
            
        except Exception as e:
            logger.error(f"❌ BWASP test failed: {e}")
            self.results["tests"]["bwasp_patterns"] = {
                "status": "failed",
                "error": str(e),
            }
            return {}

    async def test_attack_surface_evolution(self) -> Dict[str, Any]:
        """Test attack surface evolution tracker."""
        logger.info("📊 Testing Attack Surface Evolution Tracker...")
        
        try:
            agent = AttackSurfaceEvolutionTracker(self.config)
            
            context = {
                "target_url": self.target_url,
                "discovered_endpoints": [
                    f"{self.target_url}/",
                    f"{self.target_url}/search",
                    f"{self.target_url}/login",
                ],
                "detected_technologies": ["Apache", "PHP", "MySQL"],
                "parameters": {
                    "search": {"q": "text"},
                    "login": {"user": "text", "pass": "password"},
                },
            }
            
            result = await agent.run(context)
            
            self.results["tests"]["attack_surface_evolution"] = {
                "status": "passed",
                "endpoints_tracked": len(result.get("current_surface", {}).get("endpoints", [])),
                "changes_detected": result.get("evolution_analysis", {}).get("changes_detected", False),
                "predictions_made": len(result.get("predictions", {}).get("endpoints", {}).get("predictions", [])),
            }
            
            logger.info(f"✅ Evolution: Tracked {len(result.get('current_surface', {}).get('endpoints', []))} endpoints")
            return result
            
        except Exception as e:
            logger.error(f"❌ Evolution tracking test failed: {e}")
            self.results["tests"]["attack_surface_evolution"] = {
                "status": "failed",
                "error": str(e),
            }
            return {}

    async def test_contextual_payload_generation(self) -> Dict[str, Any]:
        """Test contextual payload generator."""
        logger.info("🎯 Testing Contextual Payload Generator...")
        
        try:
            agent = ContextualPayloadGenerator(self.config)
            
            context = {
                "vulnerability_type": "sqli",
                "url": f"{self.target_url}/search?q=test",
                "parameter": "q",
                "method": "GET",
                "response_headers": {
                    "Server": "Apache/2.4.41",
                    "X-Powered-By": "PHP/7.4.3",
                },
                "response_body": "<html>Search results for 'test'...</html>",
                "detected_technologies": ["Apache", "PHP", "MySQL"],
            }
            
            result = await agent.run(context)
            
            payloads = result.get("payloads", [])
            self.results["tests"]["contextual_payload_generation"] = {
                "status": "passed",
                "payloads_generated": len(payloads),
                "avg_context_score": sum(p.get("context_score", 0) for p in payloads) / len(payloads) if payloads else 0,
                "techniques_used": list(set(p.get("technique", "unknown") for p in payloads)),
            }
            
            logger.info(f"✅ Payloads: Generated {len(payloads)} context-aware payloads")
            return result
            
        except Exception as e:
            logger.error(f"❌ Payload generation test failed: {e}")
            self.results["tests"]["contextual_payload_generation"] = {
                "status": "failed",
                "error": str(e),
            }
            return {}

    async def test_vulnerability_correlation(self) -> Dict[str, Any]:
        """Test vulnerability correlation engine."""
        logger.info("🔗 Testing Vulnerability Correlation Engine...")
        
        try:
            agent = MultiModalVulnerabilityCorrelationEngine(self.config)
            
            # Simulate discovered vulnerabilities
            context = {
                "vulnerabilities": [
                    {
                        "url": f"{self.target_url}/search?q=test",
                        "category": "sqli",
                        "severity": "high",
                        "timestamp": "2025-09-30T10:00:00Z",
                        "component": "search",
                    },
                    {
                        "url": f"{self.target_url}/login",
                        "category": "auth",
                        "severity": "medium",
                        "timestamp": "2025-09-30T10:05:00Z",
                        "component": "authentication",
                    },
                    {
                        "url": f"{self.target_url}/admin",
                        "category": "idor",
                        "severity": "high",
                        "timestamp": "2025-09-30T10:10:00Z",
                        "component": "admin",
                    },
                ],
                "target_url": self.target_url,
            }
            
            result = await agent.run(context)
            
            chains = result.get("vulnerability_chains", [])
            self.results["tests"]["vulnerability_correlation"] = {
                "status": "passed",
                "chains_identified": len(chains),
                "high_risk_chains": sum(1 for c in chains if c.get("risk_score", 0) > 0.7),
                "correlation_models_used": list(result.get("correlations", {}).keys()),
            }
            
            logger.info(f"✅ Correlation: Identified {len(chains)} vulnerability chains")
            return result
            
        except Exception as e:
            logger.error(f"❌ Correlation test failed: {e}")
            self.results["tests"]["vulnerability_correlation"] = {
                "status": "failed",
                "error": str(e),
            }
            return {}

    async def test_tool_orchestration(self) -> Dict[str, Any]:
        """Test intelligent tool orchestrator."""
        logger.info("🛠️  Testing Intelligent Tool Orchestrator...")
        
        try:
            agent = IntelligentToolOrchestrator(self.config)
            
            context = {
                "target_url": self.target_url,
                "detected_technologies": ["Apache", "PHP", "MySQL"],
                "discovered_endpoints": [f"{self.target_url}/search", f"{self.target_url}/login"],
                "vulnerability_hints": ["sqli", "xss"],
            }
            
            result = await agent.run(context)
            
            strategy = result.get("tool_strategy", {})
            self.results["tests"]["intelligent_tool_orchestration"] = {
                "status": "passed",
                "tools_recommended": len(strategy.get("tools", [])),
                "execution_plan_created": "execution_plan" in result,
                "results_correlated": "correlated_results" in result,
            }
            
            logger.info(f"✅ Orchestration: Recommended {len(strategy.get('tools', []))} tools")
            return result
            
        except Exception as e:
            logger.error(f"❌ Tool orchestration test failed: {e}")
            self.results["tests"]["intelligent_tool_orchestration"] = {
                "status": "failed",
                "error": str(e),
            }
            return {}

    async def run_all_tests(self):
        """Run all enhancement tests."""
        logger.info(f"🚀 Starting enhancement tests for {self.target_url}")
        logger.info("=" * 80)
        
        # Check for API key
        if not os.getenv("GEMINI_API_KEY"):
            logger.warning("⚠️  GEMINI_API_KEY not set - some tests may fail")
        
        # Run tests sequentially
        await self.test_bwasp_patterns()
        await self.test_attack_surface_evolution()
        await self.test_contextual_payload_generation()
        await self.test_vulnerability_correlation()
        await self.test_tool_orchestration()
        
        # Generate summary
        self._generate_summary()
        
        # Save results
        self._save_results()
        
        logger.info("=" * 80)
        logger.info("✅ All tests completed!")
        self._print_summary()

    def _generate_summary(self):
        """Generate test summary."""
        total = len(self.results["tests"])
        passed = sum(1 for t in self.results["tests"].values() if t.get("status") == "passed")
        failed = total - passed
        
        self.results["summary"] = {
            "total_tests": total,
            "passed": passed,
            "failed": failed,
            "success_rate": f"{(passed/total)*100:.1f}%" if total > 0 else "0%",
        }

    def _save_results(self):
        """Save test results to file."""
        output_file = self.output_dir / "enhancement_test_results.json"
        with open(output_file, "w") as f:
            json.dump(self.results, f, indent=2)
        logger.info(f"📄 Results saved to: {output_file}")

    def _print_summary(self):
        """Print test summary."""
        summary = self.results["summary"]
        
        print("\n" + "=" * 80)
        print("📊 TEST SUMMARY")
        print("=" * 80)
        print(f"Target:        {self.target_url}")
        print(f"Total Tests:   {summary['total_tests']}")
        print(f"Passed:        {summary['passed']} ✅")
        print(f"Failed:        {summary['failed']} ❌")
        print(f"Success Rate:  {summary['success_rate']}")
        print("=" * 80)
        
        print("\n📋 DETAILED RESULTS:")
        for test_name, test_data in self.results["tests"].items():
            status_icon = "✅" if test_data.get("status") == "passed" else "❌"
            print(f"\n{status_icon} {test_name.replace('_', ' ').title()}")
            for key, value in test_data.items():
                if key != "status":
                    print(f"   - {key}: {value}")
        
        print("\n" + "=" * 80)


async def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Test ABBH enhancements with BWASP integration"
    )
    parser.add_argument(
        "target",
        help="Target URL to test (e.g., http://testphp.vulnweb.com)",
    )
    parser.add_argument(
        "--output",
        default="./output/enhancement-tests",
        help="Output directory for test results",
    )
    
    args = parser.parse_args()
    
    # Run tests
    tester = EnhancementTester(args.target, args.output)
    await tester.run_all_tests()


if __name__ == "__main__":
    asyncio.run(main())
