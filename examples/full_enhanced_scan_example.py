#!/usr/bin/env python3
"""
Full Enhanced Scan Example - Demonstrates all BWASP-integrated enhancements.

This example shows how to use all enhancement modules together in a complete
security assessment workflow.
"""

import asyncio
import logging
from pathlib import Path
from typing import Dict, Any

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

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class EnhancedSecurityAssessment:
    """
    Complete security assessment using all BWASP-integrated enhancements.
    """

    def __init__(self, target_url: str, output_dir: str = "./output"):
        self.target_url = target_url
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize evidence store
        self.evidence_store = EvidenceStore(str(self.output_dir))
        
        # Configuration
        self.config = self._create_config()
        
        # Initialize all enhancement agents
        self.bwasp_agent = BWASPAttackPatternIntegration(self.config)
        self.evolution_tracker = AttackSurfaceEvolutionTracker(self.config)
        self.payload_generator = ContextualPayloadGenerator(self.config)
        self.tool_orchestrator = IntelligentToolOrchestrator(self.config)
        self.correlation_engine = MultiModalVulnerabilityCorrelationEngine(self.config)
        
        # Assessment state
        self.assessment_data = {
            "target": target_url,
            "recon_data": {},
            "attack_vectors": [],
            "vulnerabilities": [],
            "attack_surface": {},
            "vulnerability_chains": [],
        }

    def _create_config(self) -> Dict[str, Any]:
        """Create configuration for all modules."""
        return {
            "target_url": self.target_url,
            "vulnerability_correlation": {
                "enabled": True,
                "models": {
                    "temporal": {"enabled": True},
                    "spatial": {"enabled": True},
                    "behavioral": {"enabled": True},
                    "semantic": {"enabled": True},
                },
            },
            "attack_surface_evolution": {"enabled": True},
            "contextual_payload_generation": {
                "enabled": True,
                "ai_generation": {"use_gemini": True},
            },
            "intelligent_tool_orchestration": {"enabled": True},
            "bwasp_integration": {"enabled": True},
        }

    async def phase_1_reconnaissance(self):
        """
        Phase 1: Reconnaissance using BWASP patterns and evolution tracking.
        """
        logger.info("=" * 80)
        logger.info("Phase 1: Reconnaissance")
        logger.info("=" * 80)
        
        # Step 1: Run BWASP attack pattern detection
        logger.info("🔍 Running BWASP attack pattern detection...")
        
        recon_context = {
            "target_url": self.target_url,
            "discovered_endpoints": [
                f"{self.target_url}/",
                f"{self.target_url}/login.php",
                f"{self.target_url}/search.php",
                f"{self.target_url}/artists.php",
                f"{self.target_url}/guestbook.php",
            ],
            "http_responses": [],  # Would be populated by actual crawler
        }
        
        bwasp_result = await self.bwasp_agent.run(recon_context)
        self.assessment_data["attack_vectors"] = bwasp_result.get("attack_vectors", [])
        
        logger.info(f"   Found {len(self.assessment_data['attack_vectors'])} attack vectors")
        
        # Step 2: Track attack surface evolution
        logger.info("📊 Tracking attack surface evolution...")
        
        evolution_context = {
            "target_url": self.target_url,
            "discovered_endpoints": recon_context["discovered_endpoints"],
            "detected_technologies": ["Apache", "PHP", "MySQL"],
            "parameters": {
                "search": {"q": "text"},
                "login": {"username": "text", "password": "password"},
            },
        }
        
        evolution_result = await self.evolution_tracker.run(evolution_context)
        self.assessment_data["attack_surface"] = evolution_result.get("current_surface", {})
        
        logger.info(f"   Tracked {len(self.assessment_data['attack_surface'].get('endpoints', []))} endpoints")
        
        # Extract recon data for next phase
        self.assessment_data["recon_data"] = {
            "attack_vectors": self.assessment_data["attack_vectors"],
            "endpoints": evolution_context["discovered_endpoints"],
            "technologies": evolution_context["detected_technologies"],
        }

    async def phase_2_tactical_testing(self):
        """
        Phase 2: Tactical testing using tool orchestration and contextual payloads.
        """
        logger.info("\n" + "=" * 80)
        logger.info("Phase 2: Tactical Testing")
        logger.info("=" * 80)
        
        # Step 1: Get tool orchestration strategy
        logger.info("🛠️  Planning tool orchestration strategy...")
        
        orchestration_context = {
            "target_url": self.target_url,
            "detected_technologies": self.assessment_data["recon_data"]["technologies"],
            "discovered_endpoints": self.assessment_data["recon_data"]["endpoints"],
            "attack_vectors": [av.get("type") for av in self.assessment_data["attack_vectors"]],
        }
        
        orchestration_result = await self.tool_orchestrator.run(orchestration_context)
        tool_strategy = orchestration_result.get("tool_strategy", {})
        
        logger.info(f"   Recommended tools: {', '.join(tool_strategy.get('tools', []))}")
        
        # Step 2: Generate contextual payloads for each attack vector
        logger.info("🎯 Generating contextual payloads...")
        
        vulnerabilities_found = []
        
        for attack_vector in self.assessment_data["attack_vectors"][:3]:  # Test top 3
            av_type = attack_vector.get("type", "").lower()
            
            # Map BWASP types to vulnerability types
            vuln_type = "sqli" if "sql" in av_type else "xss" if "xss" in av_type else "ssrf"
            
            payload_context = {
                "vulnerability_type": vuln_type,
                "url": attack_vector.get("url", self.target_url),
                "parameter": attack_vector.get("param", "q"),
                "method": attack_vector.get("method", "GET"),
                "response_headers": {"Server": "Apache", "X-Powered-By": "PHP"},
                "detected_technologies": self.assessment_data["recon_data"]["technologies"],
            }
            
            payload_result = await self.payload_generator.run(payload_context)
            payloads = payload_result.get("payloads", [])
            
            logger.info(f"   Generated {len(payloads)} payloads for {vuln_type} at {attack_vector.get('url')}")
            
            # Simulate vulnerability discovery (in real scenario, test each payload)
            if payloads:
                vulnerabilities_found.append({
                    "url": attack_vector.get("url"),
                    "category": vuln_type,
                    "severity": "high" if attack_vector.get("impact_rate", 0) >= 2 else "medium",
                    "component": attack_vector.get("url", "").split("/")[-1],
                    "payloads_tested": len(payloads),
                    "top_payload": payloads[0].get("value") if payloads else None,
                })
        
        self.assessment_data["vulnerabilities"] = vulnerabilities_found
        logger.info(f"   Total vulnerabilities found: {len(vulnerabilities_found)}")

    async def phase_3_analysis_and_correlation(self):
        """
        Phase 3: Vulnerability correlation and chain analysis.
        """
        logger.info("\n" + "=" * 80)
        logger.info("Phase 3: Analysis & Correlation")
        logger.info("=" * 80)
        
        logger.info("🔗 Analyzing vulnerability correlations...")
        
        correlation_context = {
            "vulnerabilities": self.assessment_data["vulnerabilities"],
            "target_url": self.target_url,
            "attack_surface": self.assessment_data["attack_surface"],
        }
        
        correlation_result = await self.correlation_engine.run(correlation_context)
        self.assessment_data["vulnerability_chains"] = correlation_result.get(
            "vulnerability_chains", []
        )
        
        logger.info(
            f"   Identified {len(self.assessment_data['vulnerability_chains'])} vulnerability chains"
        )
        
        # Display high-risk chains
        high_risk_chains = [
            c for c in self.assessment_data["vulnerability_chains"]
            if c.get("risk_score", 0) > 0.7
        ]
        
        if high_risk_chains:
            logger.info(f"   🚨 Found {len(high_risk_chains)} HIGH-RISK chains")
            for idx, chain in enumerate(high_risk_chains[:3], 1):
                logger.info(f"      Chain {idx}: Risk Score {chain.get('risk_score', 0):.2f}")
                logger.info(f"      Path: {' → '.join(chain.get('exploit_path', []))}")

    async def phase_4_reporting(self):
        """
        Phase 4: Generate comprehensive report.
        """
        logger.info("\n" + "=" * 80)
        logger.info("Phase 4: Reporting")
        logger.info("=" * 80)
        
        logger.info("📄 Generating comprehensive report...")
        
        report = {
            "target": self.target_url,
            "summary": {
                "attack_vectors_found": len(self.assessment_data["attack_vectors"]),
                "vulnerabilities_found": len(self.assessment_data["vulnerabilities"]),
                "vulnerability_chains": len(self.assessment_data["vulnerability_chains"]),
                "high_risk_chains": sum(
                    1 for c in self.assessment_data["vulnerability_chains"]
                    if c.get("risk_score", 0) > 0.7
                ),
            },
            "attack_vectors": self.assessment_data["attack_vectors"],
            "vulnerabilities": self.assessment_data["vulnerabilities"],
            "vulnerability_chains": self.assessment_data["vulnerability_chains"],
            "attack_surface": self.assessment_data["attack_surface"],
        }
        
        # Save to evidence store
        import json
        report_file = self.output_dir / "enhanced_assessment_report.json"
        with open(report_file, "w") as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"   Report saved to: {report_file}")
        
        self._print_summary(report)

    def _print_summary(self, report: Dict[str, Any]):
        """Print assessment summary."""
        print("\n" + "=" * 80)
        print("📊 ENHANCED SECURITY ASSESSMENT SUMMARY")
        print("=" * 80)
        print(f"Target: {report['target']}")
        print(f"\n🔍 Reconnaissance:")
        print(f"   - Attack vectors found: {report['summary']['attack_vectors_found']}")
        print(f"   - Endpoints tracked: {len(report['attack_surface'].get('endpoints', []))}")
        print(f"\n🎯 Tactical Testing:")
        print(f"   - Vulnerabilities found: {report['summary']['vulnerabilities_found']}")
        print(f"\n🔗 Correlation Analysis:")
        print(f"   - Vulnerability chains: {report['summary']['vulnerability_chains']}")
        print(f"   - High-risk chains: {report['summary']['high_risk_chains']}")
        
        if report['summary']['high_risk_chains'] > 0:
            print(f"\n🚨 CRITICAL: {report['summary']['high_risk_chains']} high-risk exploitation paths identified!")
        
        print("=" * 80)

    async def run_full_assessment(self):
        """Run the complete enhanced security assessment."""
        logger.info("🚀 Starting Enhanced Security Assessment")
        logger.info(f"Target: {self.target_url}")
        logger.info("=" * 80)
        
        try:
            # Run all phases
            await self.phase_1_reconnaissance()
            await self.phase_2_tactical_testing()
            await self.phase_3_analysis_and_correlation()
            await self.phase_4_reporting()
            
            logger.info("\n✅ Assessment completed successfully!")
            
        except Exception as e:
            logger.error(f"❌ Assessment failed: {e}", exc_info=True)
            raise


async def main():
    """Main entry point."""
    # Example usage with testphp.vulnweb.com
    target = "http://testphp.vulnweb.com"
    output_dir = "./output/enhanced-scan"
    
    assessment = EnhancedSecurityAssessment(target, output_dir)
    await assessment.run_full_assessment()


if __name__ == "__main__":
    asyncio.run(main())
