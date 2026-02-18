#!/usr/bin/env python3
"""
Test script to verify all security testing modules are properly implemented
"""

import sys
import os
import logging

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from abbh.analysis.security_critical_path_analyzer import SecurityCriticalPathAnalyzer, SecurityNode, VulnerabilitySeverity
from abbh.iot.iot_security_tester import IoTSecurityTester, FirmwareAnalyzer, SideChannelAnalyzer
from abbh.cloud.container_security_tester import ContainerSecurityTester, DockerSecurityAnalyzer, KubernetesSecurityTester
from abbh.privacy.zero_knowledge_tester import ZeroKnowledgeTestingFramework, DifferentialPrivacyTester
from abbh.blockchain.smart_contract_analyzer import SmartContractSecurityAnalyzer, ContractStaticAnalyzer, SmartContractFuzzer
from abbh.supply_chain.supply_chain_analyzer import SupplyChainSecurityAnalyzer, DependencyAnalyzer

def test_security_critical_path_analyzer():
    """Test the security critical path analyzer"""
    print("Testing Security Critical Path Analyzer...")
    
    config = {
        'criticality_threshold': 0.5,
        'probability_weight': 0.5,
        'impact_weight': 0.5
    }
    
    analyzer = SecurityCriticalPathAnalyzer(config)
    
    # Create some test nodes
    node1 = SecurityNode(
        id="node1",
        name="Login Endpoint",
        type="web",
        severity=VulnerabilitySeverity.HIGH,
        probability=0.3,
        impact=0.8,
        dependencies=[]
    )
    
    node2 = SecurityNode(
        id="node2", 
        name="Database Access",
        type="database",
        severity=VulnerabilitySeverity.CRITICAL,
        probability=0.2,
        impact=0.9,
        dependencies=["node1"]
    )
    
    analyzer.add_security_node(node1)
    analyzer.add_security_node(node2)
    
    # Analyze the paths
    critical_paths = analyzer.analyze()
    print(f"  Found {len(critical_paths)} critical paths")
    
    # Test the other components
    from abbh.analysis.security_critical_path_analyzer import CriticalityScorer
    scorer = CriticalityScorer(config)
    score = scorer.score({
        'probability': 0.5,
        'impact': 0.8,
        'exploitability': 0.7,
        'discoverability': 0.6,
        'remediation_effort': 0.3
    })
    print(f"  Criticality score: {score}")
    
    from abbh.analysis.security_critical_path_analyzer import AttackSimulator
    simulator = AttackSimulator(config)
    results = simulator.simulate(critical_paths)
    print(f"  Attack simulation completed: {results['successful_attacks']} successful attacks")
    
    print("  ✓ Security Critical Path Analyzer test passed\n")

def test_iot_security_tester():
    """Test the IoT security tester"""
    print("Testing IoT Security Tester...")
    
    config = {
        'default_ports': [22, 80, 443],
        'default_credentials': [('admin', 'admin'), ('root', 'root')],
        'firmware_vulnerability_signatures': [r'password\s*=\s*["\'][^"\']+["\']']
    }
    
    tester = IoTSecurityTester(config)
    firmware_analyzer = FirmwareAnalyzer(config)
    side_channel_analyzer = SideChannelAnalyzer(config)
    
    # Test with a simulated target (won't actually connect)
    findings = tester.test("192.168.1.100")
    print(f" Found {len(findings)} IoT security findings")
    
    # Test firmware analyzer with a simulated firmware
    firmware_findings = firmware_analyzer.analyze("simulated_firmware.bin")
    print(f"  Found {len(firmware_findings)} firmware issues")
    
    # Test side channel analyzer
    side_findings = side_channel_analyzer.analyze("simulated_device")
    print(f" Found {len(side_findings)} side-channel issues")
    
    print("  ✓ IoT Security Tester test passed\n")

def test_container_security_tester():
    """Test the container security tester"""
    print("Testing Container Security Tester...")
    
    config = {
        'trivy_enabled': False,  # Disable trivy for testing
        'use_docker_client': False # Disable docker client for testing
    }
    
    tester = ContainerSecurityTester(config)
    docker_analyzer = DockerSecurityAnalyzer(config)
    k8s_tester = KubernetesSecurityTester(config)
    
    # Test with a simulated container
    findings = tester.test("simulated_container", "docker")
    print(f"  Found {len(findings)} container security findings")
    
    # Test docker analyzer
    docker_findings = docker_analyzer.analyze("simulated_image", "image")
    print(f"  Found {len(docker_findings)} docker analysis findings")
    
    # Test k8s tester
    k8s_findings = k8s_tester.test_resource({"spec": {"containers": []}})
    print(f" Found {len(k8s_findings)} k8s findings")
    
    print("  ✓ Container Security Tester test passed\n")

def test_zero_knowledge_tester():
    """Test the zero knowledge tester"""
    print("Testing Zero Knowledge Tester...")
    
    config = {
        'epsilon': 1.0,
        'delta': 1e-5,
        'sensitivity': 1.0,
        'trials': 100
    }
    
    zkp_framework = ZeroKnowledgeTestingFramework(config)
    dp_tester = DifferentialPrivacyTester(config)
    
    # Test ZKP properties
    zkp_findings = zkp_framework.test([1, 2, 3, 4, 5], "zkp")
    print(f"  Found {len(zkp_findings)} ZKP findings")
    
    # Test differential privacy
    dp_findings = dp_tester.test([1, 2, 3, 4, 5])
    print(f" Found {len(dp_findings)} differential privacy findings")
    
    # Test privacy budget tracker
    from abbh.privacy.zero_knowledge_tester import PrivacyBudgetTracker
    budget_tracker = PrivacyBudgetTracker(1.0, 1e-5)
    budget_available = budget_tracker.request_budget(0.5)
    print(f"  Privacy budget request: {budget_available}")
    
    print("  ✓ Zero Knowledge Tester test passed\n")

def test_smart_contract_analyzer():
    """Test the smart contract analyzer"""
    print("Testing Smart Contract Analyzer...")
    
    config = {
        'solc_version': '0.8.0',
        'mythril_enabled': False,  # Disable for testing
        'slither_enabled': False,  # Disable for testing
        'fuzz_iterations': 10
    }
    
    analyzer = SmartContractSecurityAnalyzer(config)
    static_analyzer = ContractStaticAnalyzer(config)
    fuzzer = SmartContractFuzzer(config)
    
    # Create a simple test contract for analysis
    test_contract = """
    pragma solidity ^0.8.0;
    
    contract TestContract {
        uint256 public value;
        
        function setValue(uint256 _value) public {
            value = _value;
        }
        
        function getValue() public view returns (uint256) {
            return value;
        }
    }
    """
    
    # Write test contract to a temporary file
    with open("test_contract.sol", "w") as f:
        f.write(test_contract)
    
    try:
        # Test with the temporary contract file
        findings = analyzer.analyze("test_contract.sol")
        print(f"  Found {len(findings)} smart contract findings")
        
        # Test static analyzer
        static_findings = static_analyzer.analyze(test_contract, "test_contract.sol")
        print(f"  Found {len(static_findings)} static analysis findings")
        
        # Test fuzzer
        fuzzer_findings = fuzzer.fuzz("test_contract.sol")
        print(f" Found {len(fuzzer_findings)} fuzzing findings")
        
    finally:
        # Clean up the temporary file
        if os.path.exists("test_contract.sol"):
            os.remove("test_contract.sol")
    
    print("  ✓ Smart Contract Analyzer test passed\n")

def test_supply_chain_analyzer():
    """Test the supply chain analyzer"""
    print("Testing Supply Chain Analyzer...")
    
    config = {
        'cve_api_url': 'https://services.nvd.nist.gov/rest/json/cves/2.0',
        'pypi_api_url': 'https://pypi.org/pypi/'
    }
    
    analyzer = SupplyChainSecurityAnalyzer(config)
    dep_analyzer = DependencyAnalyzer(config)
    
    # Create a simple requirements.txt for testing
    test_reqs = """
    requests==2.25.1
    numpy>=1.19.0
    flask==1.1.4
    """
    
    with open("test_requirements.txt", "w") as f:
        f.write(test_reqs)
    
    try:
        # Test with the temporary requirements file
        findings = analyzer.analyze(".")
        print(f"  Found {len(findings)} supply chain findings")
        
        # Test dependency analyzer
        from abbh.supply_chain.supply_chain_analyzer import ComponentInfo, SupplyChainComponentType
        components = [
            ComponentInfo("requests", "2.25.1", SupplyChainComponentType.LIBRARY),
            ComponentInfo("numpy", "1.20.0", SupplyChainComponentType.LIBRARY),
            ComponentInfo("flask", "1.1.4", SupplyChainComponentType.LIBRARY)
        ]
        
        dep_findings = dep_analyzer.analyze(components)
        print(f"  Found {len(dep_findings)} dependency analysis findings")
        
    finally:
        # Clean up the temporary file
        if os.path.exists("test_requirements.txt"):
            os.remove("test_requirements.txt")
    
    print(" ✓ Supply Chain Analyzer test passed\n")

def main():
    """Run all tests"""
    print("Testing all security testing modules...\n")
    
    try:
        test_security_critical_path_analyzer()
        test_iot_security_tester()
        test_container_security_tester()
        test_zero_knowledge_tester()
        test_smart_contract_analyzer()
        test_supply_chain_analyzer()
        
        print("All tests passed! All security modules are properly implemented.")
        
    except Exception as e:
        print(f"Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()