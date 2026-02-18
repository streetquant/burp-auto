#!/usr/bin/env python3
"""Verification script for ML-enhanced ABBH implementation.

This script verifies that all ML components are properly installed and functional.

Usage:
    python scripts/verify_ml_implementation.py
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

def check_imports():
    """Check that all ML modules can be imported."""
    print("\n" + "=" * 70)
    print("STEP 1: Verifying ML Module Imports")
    print("=" * 70)
    
    modules = [
        ('DRL Fuzzing', 'abbh.ml.drl.advanced_drl_fuzzing', 'AdvancedDRLFuzzing'),
        ('TML Fuzzing', 'abbh.ml.tml.advanced_tml_fuzzing', 'AdvancedTMLFuzzing'),
        ('Hybrid Fuzzer', 'abbh.ml.hybrid.hybrid_fuzzer', 'HybridMLFuzzer'),
        ('Gradient System', 'abbh.ml.gradient.gradient_guided_system', 'GradientGuidedSystem'),
        ('Fitness Functions', 'abbh.ml.fitness.multi_objective_fitness', 'MultiObjectiveFitnessEvaluator'),
        ('Coverage Optimizer', 'abbh.ml.coverage.coverage_optimizer', 'CoverageOptimizer'),
        ('IoT Tester', 'abbh.ml.iot.iot_security_tester', 'IoTSecurityTester'),
        ('Blockchain Analyzer', 'abbh.ml.blockchain.smart_contract_analyzer', 'SmartContractSecurityAnalyzer'),
        ('Quantum Tester', 'abbh.ml.quantum.quantum_security_tester', 'QuantumSecurityTester'),
        ('Privacy Framework', 'abbh.ml.privacy.zero_knowledge_tester', 'ZeroKnowledgeTestingFramework'),
        ('Supply Chain Analyzer', 'abbh.ml.supply_chain.supply_chain_analyzer', 'SupplyChainSecurityAnalyzer'),
        ('Container Tester', 'abbh.ml.cloud.container_security_tester', 'ContainerSecurityTester'),
    ]
    
    passed = 0
    failed = 0
    
    for name, module_path, class_name in modules:
        try:
            module = __import__(module_path, fromlist=[class_name])
            cls = getattr(module, class_name)
            print(f"  ✅ {name}: {class_name}")
            passed += 1
        except Exception as e:
            print(f"  ❌ {name}: {e}")
            failed += 1
    
    print(f"\nResult: {passed}/{len(modules)} modules passed")
    return failed == 0


def check_dependencies():
    """Check that required dependencies are installed."""
    print("\n" + "=" * 70)
    print("STEP 2: Verifying Dependencies")
    print("=" * 70)
    
    dependencies = [
        ('NumPy', 'numpy'),
        ('PyTorch', 'torch'),
        ('scikit-learn', 'sklearn'),
        ('Gym', 'gym'),
        ('NetworkX', 'networkx'),
        ('Pandas', 'pandas'),
        ('Matplotlib', 'matplotlib'),
    ]
    
    passed = 0
    failed = 0
    optional_failed = []
    
    for name, module_name in dependencies:
        try:
            module = __import__(module_name)
            version = getattr(module, '__version__', 'unknown')
            print(f"  ✅ {name}: {version}")
            passed += 1
        except ImportError:
            if name in ['Gym', 'stable-baselines3']:
                print(f"  ⚠️  {name}: Not installed (optional for DRL)")
                optional_failed.append(name)
            else:
                print(f"  ❌ {name}: Not installed")
                failed += 1
    
    # Check optional dependencies
    optional_deps = [
        ('stable-baselines3', 'stable_baselines3'),
        ('TensorBoard', 'tensorboard'),
    ]
    
    for name, module_name in optional_deps:
        try:
            module = __import__(module_name)
            version = getattr(module, '__version__', 'unknown')
            print(f"  ✅ {name}: {version} (optional)")
        except ImportError:
            print(f"  ⚠️  {name}: Not installed (optional)")
            optional_failed.append(name)
    
    print(f"\nResult: {passed}/{len(dependencies)} required dependencies installed")
    if optional_failed:
        print(f"Optional: {len(optional_failed)} optional dependencies missing")
    
    return failed == 0


def check_configuration():
    """Check that configuration files exist and are valid."""
    print("\n" + "=" * 70)
    print("STEP 3: Verifying Configuration")
    print("=" * 70)
    
    from abbh.core.config import load_config
    
    config_files = [
        'config/default.yaml',
    ]
    
    passed = 0
    failed = 0
    
    for config_file in config_files:
        try:
            if not Path(config_file).exists():
                print(f"  ❌ {config_file}: File not found")
                failed += 1
                continue
            
            cfg = load_config(config_file)
            
            # Check for ML sections
            has_drl = 'drl_fuzzing' in cfg
            has_tml = 'tml_fuzzing' in cfg
            has_hybrid = 'hybrid_fuzzing' in cfg
            
            if has_drl and has_tml and has_hybrid:
                print(f"  ✅ {config_file}: Valid ML configuration")
                passed += 1
            else:
                print(f"  ⚠️  {config_file}: Missing ML sections (can be added)")
                passed += 1
        
        except Exception as e:
            print(f"  ❌ {config_file}: {e}")
            failed += 1
    
    print(f"\nResult: {passed}/{len(config_files)} configuration files valid")
    return failed == 0


def check_file_structure():
    """Check that all required files exist."""
    print("\n" + "=" * 70)
    print("STEP 4: Verifying File Structure")
    print("=" * 70)
    
    required_dirs = [
        'abbh/ml',
        'abbh/ml/core',
        'abbh/ml/drl',
        'abbh/ml/tml',
        'abbh/ml/hybrid',
        'abbh/ml/gradient',
        'abbh/ml/fitness',
        'abbh/ml/coverage',
        'abbh/ml/iot',
        'abbh/ml/blockchain',
        'abbh/ml/quantum',
        'abbh/ml/privacy',
        'abbh/ml/supply_chain',
        'abbh/ml/cloud',
    ]
    
    required_files = [
        'abbh/ml/__init__.py',
        'abbh/ml/drl/advanced_drl_fuzzing.py',
        'abbh/ml/tml/advanced_tml_fuzzing.py',
        'abbh/ml/hybrid/hybrid_fuzzer.py',
        'examples/ml_fuzzing_demo.py',
        'docs/ML_ENHANCED_FUZZING_GUIDE.md',
        'docs/ML_DEPLOYMENT_GUIDE.md',
        'ML_IMPLEMENTATION_SUMMARY.md',
    ]
    
    passed = 0
    failed = 0
    
    # Check directories
    for dir_path in required_dirs:
        if Path(dir_path).is_dir():
            passed += 1
        else:
            print(f"  ❌ Directory missing: {dir_path}")
            failed += 1
    
    # Check files
    for file_path in required_files:
        if Path(file_path).is_file():
            passed += 1
        else:
            print(f"  ❌ File missing: {file_path}")
            failed += 1
    
    total = len(required_dirs) + len(required_files)
    if failed == 0:
        print(f"  ✅ All {total} required directories and files present")
    
    print(f"\nResult: {passed}/{total} files/directories present")
    return failed == 0


def run_quick_tests():
    """Run quick functional tests."""
    print("\n" + "=" * 70)
    print("STEP 5: Running Quick Functional Tests")
    print("=" * 70)
    
    import asyncio
    from abbh.ml.tml.advanced_tml_fuzzing import PayloadFeatureExtractor
    from abbh.ml.fitness.multi_objective_fitness import CoverageFitnessFunction
    import numpy as np
    
    tests_passed = 0
    tests_failed = 0
    
    # Test 1: Feature extraction
    try:
        extractor = PayloadFeatureExtractor()
        features = extractor.extract("' OR '1'='1'")
        assert len(features) > 0
        assert features[0] > 0  # Length feature
        print("  ✅ Payload feature extraction")
        tests_passed += 1
    except Exception as e:
        print(f"  ❌ Feature extraction failed: {e}")
        tests_failed += 1
    
    # Test 2: Fitness function
    try:
        fitness = CoverageFitnessFunction({})
        score = fitness.calculate("test", np.array([1, 0, 1, 0, 1]))
        assert 0 <= score <= 1
        print("  ✅ Coverage fitness calculation")
        tests_passed += 1
    except Exception as e:
        print(f"  ❌ Fitness calculation failed: {e}")
        tests_failed += 1
    
    # Test 3: TML fuzzer initialization
    try:
        from abbh.ml.tml.advanced_tml_fuzzing import AdvancedTMLFuzzing
        config = {'tml_fuzzing': {'n_estimators': 10}}
        fuzzer = AdvancedTMLFuzzing(config)
        assert fuzzer.n_estimators == 10
        print("  ✅ TML fuzzer initialization")
        tests_passed += 1
    except Exception as e:
        print(f"  ❌ TML fuzzer init failed: {e}")
        tests_failed += 1
    
    # Test 4: Hybrid fuzzer initialization
    try:
        from abbh.ml.hybrid.hybrid_fuzzer import HybridMLFuzzer
        config = {'hybrid_fuzzing': {'enable_drl': False}}
        fuzzer = HybridMLFuzzer(config)
        assert fuzzer.enable_drl == False
        print("  ✅ Hybrid fuzzer initialization")
        tests_passed += 1
    except Exception as e:
        print(f"  ❌ Hybrid fuzzer init failed: {e}")
        tests_failed += 1
    
    print(f"\nResult: {tests_passed}/4 functional tests passed")
    return tests_failed == 0


def main():
    """Run all verification checks."""
    print("\n" + "=" * 70)
    print("ML-ENHANCED ABBH VERIFICATION SCRIPT")
    print("=" * 70)
    print("\nThis script will verify that all ML components are properly installed.")
    
    results = []
    
    # Run all checks
    results.append(("Module Imports", check_imports()))
    results.append(("Dependencies", check_dependencies()))
    results.append(("Configuration", check_configuration()))
    results.append(("File Structure", check_file_structure()))
    results.append(("Functional Tests", run_quick_tests()))
    
    # Summary
    print("\n" + "=" * 70)
    print("VERIFICATION SUMMARY")
    print("=" * 70)
    
    all_passed = True
    for name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"  {name}: {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 70)
    
    if all_passed:
        print("✅ ALL CHECKS PASSED - ML-enhanced ABBH is ready to use!")
        print("\nNext steps:")
        print("  1. Run demo: python examples/ml_fuzzing_demo.py")
        print("  2. Run tests: pytest tests/ml/ -v")
        print("  3. Start fuzzing: python main.py ml-hybrid-fuzz --url <target>")
        print("\nDocumentation:")
        print("  - docs/ML_ENHANCED_FUZZING_GUIDE.md")
        print("  - docs/ML_DEPLOYMENT_GUIDE.md")
        print("  - ML_IMPLEMENTATION_SUMMARY.md")
        return 0
    else:
        print("❌ SOME CHECKS FAILED")
        print("\nPlease review the errors above and:")
        print("  1. Install missing dependencies: pip install -r requirements.txt")
        print("  2. Verify file structure")
        print("  3. Re-run this script")
        return 1


if __name__ == "__main__":
    sys.exit(main())
