"""Comprehensive ML Fuzzing Demo

Demonstrates all ML-enhanced fuzzing capabilities:
- DRL-based fuzzing
- Traditional ML fuzzing
- Hybrid approaches
- Specialized testers

Usage:
    python examples/ml_fuzzing_demo.py
"""
import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from abbh.core.config import load_config
from abbh.core.storage.evidence_store import EvidenceStore
from abbh.ml.drl.advanced_drl_fuzzing import AdvancedDRLFuzzing
from abbh.ml.tml.advanced_tml_fuzzing import AdvancedTMLFuzzing
from abbh.ml.hybrid.hybrid_fuzzer import HybridMLFuzzer
from abbh.ml.gradient.gradient_guided_system import GradientGuidedSystem


async def demo_drl_fuzzing():
    """Demonstrate DRL-based fuzzing."""
    print("\n" + "=" * 70)
    print("DEMO 1: Deep Reinforcement Learning Fuzzing")
    print("=" * 70)
    
    config = {
        'drl_fuzzing': {
            'algorithm': 'dqn',
            'total_timesteps': 1000,
            'learning_rate': 0.0003,
            'batch_size': 32,
        },
        'hardware': {'mode': 'cpu'},
    }
    
    fuzzer = AdvancedDRLFuzzing(config)
    await fuzzer.run({'target_url': 'http://testphp.vulnweb.com'})
    
    print("\n✅ DRL Fuzzing Demo Complete")


async def demo_tml_fuzzing():
    """Demonstrate Traditional ML fuzzing."""
    print("\n" + "=" * 70)
    print("DEMO 2: Traditional Machine Learning Fuzzing")
    print("=" * 70)
    
    config = {
        'tml_fuzzing': {
            'n_estimators': 50,
            'max_depth': 10,
        },
        'hardware': {'mode': 'cpu'},
    }
    
    fuzzer = AdvancedTMLFuzzing(config)
    await fuzzer.run({'target_url': 'http://testphp.vulnweb.com'})
    
    print("\n✅ TML Fuzzing Demo Complete")


async def demo_hybrid_fuzzing():
    """Demonstrate Hybrid ML fuzzing."""
    print("\n" + "=" * 70)
    print("DEMO 3: Hybrid ML Fuzzing (DRL + TML + Neural)")
    print("=" * 70)
    
    config = {
        'hybrid_fuzzing': {
            'enable_drl': True,
            'enable_tml': True,
            'enable_neural': True,
            'use_meta_learning': True,
            'use_ensemble': True,
            'num_rounds': 5,
        },
        'hardware': {'mode': 'cpu'},
    }
    
    fuzzer = HybridMLFuzzer(config)
    await fuzzer.run({'target_url': 'http://testphp.vulnweb.com'})
    
    print("\n✅ Hybrid Fuzzing Demo Complete")


async def demo_gradient_guided():
    """Demonstrate Gradient-guided fuzzing."""
    print("\n" + "=" * 70)
    print("DEMO 4: Gradient-Guided Fuzzing")
    print("=" * 70)
    
    config = {
        'gradient_guided': {
            'learning_rate': 0.01,
            'mutation_intensity': 0.35,
            'num_mutations_per_seed': 10,
        },
        'hardware': {'mode': 'cpu'},
    }
    
    system = GradientGuidedSystem(config)
    await system.run({
        'target_url': 'http://testphp.vulnweb.com',
        'seeds': ['test', 'admin', 'search']
    })
    
    print("\n✅ Gradient-Guided Fuzzing Demo Complete")


async def main():
    """Run all demos."""
    print("\n" + "=" * 70)
    print("ML-ENHANCED FUZZING COMPREHENSIVE DEMO")
    print("=" * 70)
    print("\nThis demo showcases all ML-based fuzzing capabilities.")
    print("Each demo runs independently and demonstrates different approaches.\n")
    
    try:
        # Run all demos
        await demo_drl_fuzzing()
        await demo_tml_fuzzing()
        await demo_hybrid_fuzzing()
        await demo_gradient_guided()
        
        print("\n" + "=" * 70)
        print("ALL DEMOS COMPLETED SUCCESSFULLY")
        print("=" * 70)
        print("\nKey Takeaways:")
        print("1. DRL: Learns optimal fuzzing strategies through trial and error")
        print("2. TML: Uses ensemble methods for crash prediction")
        print("3. Hybrid: Combines multiple approaches for best results")
        print("4. Gradient: Uses neural network gradients to guide mutations")
        print("\nFor production use, configure these in config/default.yaml")
        print("=" * 70)
    
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
