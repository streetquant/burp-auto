#!/usr/bin/env python3
"""Verification script for ML-based fuzzing implementation.

Verifies that all components are properly installed and functional.
Run with: python scripts/verify_ml_fuzzing.py
"""
import sys
import importlib
from typing import List, Tuple

# Color codes for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_status(message: str, status: str):
    """Print a status message with color."""
    if status == "OK":
        print(f"{GREEN}✓{RESET} {message}")
    elif status == "FAIL":
        print(f"{RED}✗{RESET} {message}")
    elif status == "WARN":
        print(f"{YELLOW}⚠{RESET} {message}")
    elif status == "INFO":
        print(f"{BLUE}ℹ{RESET} {message}")

def check_import(module_path: str) -> bool:
    """Check if a module can be imported."""
    try:
        importlib.import_module(module_path)
        return True
    except ImportError as e:
        print(f"    Error: {e}")
        return False

def verify_dependencies() -> List[Tuple[str, bool]]:
    """Verify Python dependencies."""
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}Checking Dependencies{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")
    
    dependencies = [
        ('torch', 'PyTorch (CPU)'),
        ('numpy', 'NumPy'),
        ('asyncio', 'AsyncIO'),
    ]
    
    results = []
    for module, name in dependencies:
        try:
            mod = importlib.import_module(module)
            version = getattr(mod, '__version__', 'unknown')
            print_status(f"{name}: {version}", "OK")
            results.append((name, True))
        except ImportError:
            print_status(f"{name}: NOT FOUND", "FAIL")
            results.append((name, False))
    
    return results

def verify_ml_components() -> List[Tuple[str, bool]]:
    """Verify ML fuzzing components."""
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}Checking ML Fuzzing Components{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")
    
    components = [
        ('abbh.agents.fuzzing.neural_fuzzing_engine', 'Neural Fuzzing Engine'),
        ('abbh.agents.fuzzing.seed_scheduler', 'Thompson Sampling Scheduler'),
        ('abbh.agents.tactical.lstm_gan_payload_generator', 'LSTM-GAN Generator'),
        ('abbh.agents.fuzzing.seq2seq_protocol_fuzzer', 'Seq2Seq Protocol Fuzzer'),
        ('abbh.agents.fuzzing.char_rnn_fuzzer', 'Char-RNN Fuzzer'),
        ('abbh.agents.fuzzing.pcsg_fuzzer', 'PCSG Fuzzer'),
        ('abbh.classification.advanced_vulnerability_classifier', 'Vulnerability Classifier'),
        ('abbh.mapping.attack_surface_mapper', 'Attack Surface Mapper'),
        ('abbh.agents.fuzzing.curiosity_driven_explorer', 'Curiosity Explorer'),
        ('abbh.detection.memory_corruption_detector', 'Memory Corruption Detector'),
        ('abbh.distributed.distributed_fuzzing_coordinator', 'Distributed Coordinator'),
        ('abbh.evidence.advanced_evidence_collector', 'Evidence Collector'),
        ('abbh.mlops.adaptive_coordinator', 'Adaptive Coordinator'),
    ]
    
    results = []
    for module_path, name in components:
        if check_import(module_path):
            print_status(f"{name}", "OK")
            results.append((name, True))
        else:
            print_status(f"{name}", "FAIL")
            results.append((name, False))
    
    return results

def verify_config():
    """Verify configuration file."""
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}Checking Configuration{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")
    
    try:
        import yaml
        with open('config/default.yaml', 'r') as f:
            config = yaml.safe_load(f)
        
        # Check neural fuzzing config
        if 'neural_fuzzing' in config:
            nf = config['neural_fuzzing']
            print_status("neural_fuzzing section found", "OK")
            
            if nf.get('enabled'):
                print_status("  neural_fuzzing.enabled = true", "OK")
            else:
                print_status("  neural_fuzzing.enabled = false", "WARN")
            
            # Check subsections
            subsections = ['gradient_guided', 'lstm_gan_payloads', 'thompson_sampling']
            for section in subsections:
                if section in nf:
                    print_status(f"  {section} configured", "OK")
                else:
                    print_status(f"  {section} missing", "WARN")
        else:
            print_status("neural_fuzzing section NOT FOUND", "FAIL")
        
        # Check hardware config
        if 'hardware' in config:
            hw = config['hardware']
            mode = hw.get('mode', 'auto')
            print_status(f"hardware.mode = {mode}", "OK")
            
            if mode == 'cpu':
                print_status("  CPU-only mode (per requirements)", "OK")
            elif mode == 'auto':
                print_status("  Auto mode (will use CPU)", "OK")
            else:
                print_status(f"  Mode {mode} may require GPU", "WARN")
        
        # Check LLM gating
        if 'policy' in config:
            policy = config['policy']
            if policy.get('llm_gate'):
                print_status("LLM gating enabled", "OK")
            if policy.get('force_allow_all'):
                print_status("Force-allow mode enabled (per requirements)", "OK")
        
        return True
        
    except FileNotFoundError:
        print_status("config/default.yaml NOT FOUND", "FAIL")
        return False
    except Exception as e:
        print_status(f"Config error: {e}", "FAIL")
        return False

def verify_hardware():
    """Verify hardware configuration."""
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}Checking Hardware Configuration{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")
    
    try:
        from abbh.utils.hardware_manager import HardwareManager
        
        config = {'hardware': {'mode': 'cpu'}}
        hw_manager = HardwareManager(config)
        
        device = hw_manager.get_device()
        device_type = hw_manager.get_device_type()
        
        print_status(f"Device: {device}", "INFO")
        print_status(f"Device type: {device_type}", "INFO")
        
        if device_type == 'cpu':
            print_status("CPU-only mode verified (per requirements)", "OK")
            return True
        else:
            print_status(f"Unexpected device type: {device_type}", "WARN")
            return False
            
    except ImportError:
        print_status("HardwareManager not available", "WARN")
        print_status("  (This is OK - will use CPU by default)", "INFO")
        return True
    except Exception as e:
        print_status(f"Hardware check error: {e}", "FAIL")
        return False

def verify_tests():
    """Verify test files exist."""
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}Checking Test Files{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")
    
    import os
    
    test_files = [
        'tests/integration/test_ml_fuzzing_complete_workflow.py',
        'examples/ml_fuzzing_complete_demo.py',
    ]
    
    results = []
    for test_file in test_files:
        if os.path.exists(test_file):
            print_status(f"{test_file}", "OK")
            results.append(True)
        else:
            print_status(f"{test_file} NOT FOUND", "FAIL")
            results.append(False)
    
    return all(results)

def verify_documentation():
    """Verify documentation files exist."""
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}Checking Documentation{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")
    
    import os
    
    docs = [
        'docs/ML_FUZZING_IMPLEMENTATION_STATUS.md',
        'docs/ML_FUZZING_USAGE_GUIDE.md',
        'docs/ML_FUZZING_COMPLETE_SUMMARY.md',
    ]
    
    results = []
    for doc in docs:
        if os.path.exists(doc):
            print_status(f"{doc}", "OK")
            results.append(True)
        else:
            print_status(f"{doc} NOT FOUND", "FAIL")
            results.append(False)
    
    return all(results)

def main():
    """Run all verification checks."""
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}ML-Based Fuzzing Implementation Verification{RESET}")
    print(f"{BLUE}{'='*60}{RESET}")
    
    # Run all checks
    deps_ok = all(result for _, result in verify_dependencies())
    components_ok = all(result for _, result in verify_ml_components())
    config_ok = verify_config()
    hardware_ok = verify_hardware()
    tests_ok = verify_tests()
    docs_ok = verify_documentation()
    
    # Summary
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}Verification Summary{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")
    
    checks = [
        ("Dependencies", deps_ok),
        ("ML Components", components_ok),
        ("Configuration", config_ok),
        ("Hardware Setup", hardware_ok),
        ("Test Files", tests_ok),
        ("Documentation", docs_ok),
    ]
    
    for check_name, result in checks:
        if result:
            print_status(f"{check_name}", "OK")
        else:
            print_status(f"{check_name}", "FAIL")
    
    # Overall result
    all_ok = all(result for _, result in checks)
    
    print(f"\n{BLUE}{'='*60}{RESET}")
    if all_ok:
        print(f"{GREEN}✓ ALL CHECKS PASSED{RESET}")
        print(f"{BLUE}{'='*60}{RESET}")
        print(f"\n{GREEN}ML-based fuzzing is ready to use!{RESET}\n")
        print("Next steps:")
        print("  1. Run demo: python examples/ml_fuzzing_complete_demo.py")
        print("  2. Run tests: pytest tests/integration/test_ml_fuzzing_complete_workflow.py -v")
        print("  3. Start hunt: python main.py hunt <target>")
        print()
        return 0
    else:
        print(f"{RED}✗ SOME CHECKS FAILED{RESET}")
        print(f"{BLUE}{'='*60}{RESET}")
        print(f"\n{YELLOW}Please review the errors above and fix them.{RESET}\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
