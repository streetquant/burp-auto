"""
Tests for the curiosity-driven DRL enhancements.
Tests run against a live target (http://testphp.vulnweb.com/).
"""

import unittest
import asyncio
import sys
from pathlib import Path
import numpy as np

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from abbh.drl.advanced_drl_fuzzing import AdvancedDRLFuzzing
from abbh.learning.rnd_system import RNDSystem
from abbh.learning.reward import RewardShaper
from abbh.ml.core.base_rl import BaseFuzzingEnvironment, FuzzingRewardCalculator


class TestRNDSystem(unittest.TestCase):
    """Test Random Network Distillation system functionality."""

    def setUp(self):
        """Set up test fixtures."""
        config = {
            'rnd': {
                'input_dim': 128,
                'hidden_dim': 64,
                'output_dim': 32,
                'learning_rate': 0.001
            }
        }
        self.rnd_system = RNDSystem(config)

    def test_initialization(self):
        """Test that the RND system initializes correctly."""
        self.assertIsNotNone(self.rnd_system.target_network)
        self.assertIsNotNone(self.rnd_system.predictor_network)
        self.assertIsNotNone(self.rnd_system.optimizer)
        self.assertIsNotNone(self.rnd_system.criterion)

    def test_calculate_intrinsic_reward_method(self):
        """Test the calculate_intrinsic_reward method."""
        # Create sample state
        state = np.random.rand(128).astype(np.float32)
        
        # Test that reward calculation doesn't raise an exception
        try:
            reward = self.rnd_system.calculate_intrinsic_reward(state)
            calculated = True
            self.assertIsInstance(reward, float)
            # Reward should be non-negative
            self.assertGreaterEqual(reward, 0.0)
        except Exception as e:
            calculated = False
            print(f"Intrinsic reward calculation failed: {e}")
        
        self.assertTrue(calculated, "Intrinsic reward calculation should complete without exception")

    def test_update_predictor_method(self):
        """Test the update_predictor method."""
        # Create sample state
        state = np.random.rand(128).astype(np.float32)
        
        # Test that predictor update doesn't raise an exception
        try:
            loss = self.rnd_system.update_predictor(state)
            updated = True
            self.assertIsInstance(loss, float)
            # Loss should be non-negative
            self.assertGreaterEqual(loss, 0.0)
        except Exception as e:
            updated = False
            print(f"Predictor update failed: {e}")
        
        self.assertTrue(updated, "Predictor update should complete without exception")

    def test_get_average_loss_method(self):
        """Test the get_average_loss method."""
        # Initially, average loss should be 0.0
        initial_loss = self.rnd_system.get_average_loss()
        self.assertEqual(initial_loss, 0.0)
        
        # Update predictor a few times
        for _ in range(5):
            state = np.random.rand(128).astype(np.float32)
            self.rnd_system.update_predictor(state)
        
        # Average loss should now be greater than 0.0
        average_loss = self.rnd_system.get_average_loss()
        self.assertGreater(average_loss, 0.0)


class TestAdvancedDRLFuzzing(unittest.TestCase):
    """Test Advanced DRL Fuzzing system functionality."""

    def setUp(self):
        """Set up test fixtures."""
        config = {
            'drl_fuzzing': {
                'algorithm': 'dqn',
                'total_timesteps': 1000,
                'learning_rate': 0.0003,
                'batch_size': 64,
                'gamma': 0.99
            },
            'rnd': {
                'input_dim': 128,
                'hidden_dim': 64,
                'output_dim': 32,
                'learning_rate': 0.001
            }
        }
        # For this test, we'll need a mock evidence store
        class MockEvidenceStore:
            async def store_finding(self, finding):
                pass
        
        self.drl_system = AdvancedDRLFuzzing(config, MockEvidenceStore())

    def test_initialization(self):
        """Test that the DRL system initializes correctly."""
        self.assertIsNotNone(self.drl_system.env)
        self.assertIsNone(self.drl_system.model)  # Model is initialized during training
        self.assertIsNotNone(self.drl_system.rnd_system)

    def test_run_method(self):
        """Test the run method with a mock target."""
        # This is an async method, so we need to run it in an event loop
        async def run_test():
            context = {
                'target_url': 'http://testphp.vulnweb.com/'
            }
            try:
                await self.drl_system.run(context)
                ran = True
            except Exception as e:
                ran = False
                print(f"DRL system run failed: {e}")
            return ran
        
        # Run the async test
        ran = asyncio.run(run_test())
        
        # For now, we'll just check that it didn't raise an exception
        # In a real test against a live target, we would check for actual results
        self.assertTrue(ran, "DRL system run should complete without exception")


class TestRewardShaperWithRND(unittest.TestCase):
    """Test Reward Shaper with RND integration."""

    def setUp(self):
        """Set up test fixtures."""
        # For this test, we'll need a mock config
        self.config = {}

    def test_shape_method_with_intrinsic_reward(self):
        """Test the shape method with intrinsic reward from RND."""
        # Create a mock RND system
        class MockRNDSystem:
            def calculate_intrinsic_reward(self, state):
                # Return a fixed intrinsic reward for testing
                return 0.5
        
        # Create state with mock RND system
        state = {
            'discovered_params': {},
            'rnd_system': MockRNDSystem()
        }
        
        # Test reward shaping with intrinsic reward
        try:
            reward, params_total = RewardShaper.shape(
                self.config,
                since_ts="2023-01-01T00:00:00",
                state=state,
                intrinsic_reward=0.5  # Explicit intrinsic reward
            )
            shaped = True
            self.assertIsInstance(reward, float)
            self.assertIsInstance(params_total, int)
            # With intrinsic reward, total reward should be higher
            self.assertGreaterEqual(reward, 0.5)  # At least the intrinsic reward
        except Exception as e:
            shaped = False
            print(f"Reward shaping with intrinsic reward failed: {e}")
        
        self.assertTrue(shaped, "Reward shaping with intrinsic reward should complete without exception")


class TestFuzzingRewardCalculator(unittest.TestCase):
    """Test Fuzzing Reward Calculator functionality."""

    def setUp(self):
        """Set up test fixtures."""
        config = {}
        self.calculator = FuzzingRewardCalculator(config)

    def test_calculate_reward_method(self):
        """Test the calculate_reward method."""
        # Test with various inputs
        coverage_increase = 0.1
        crash_found = False
        novelty_score = 0.5
        execution_time = 0.1
        
        # Test that reward calculation doesn't raise an exception
        try:
            reward = self.calculator.calculate_reward(
                coverage_increase, crash_found, novelty_score, execution_time
            )
            calculated = True
            self.assertIsInstance(reward, float)
        except Exception as e:
            calculated = False
            print(f"Reward calculation failed: {e}")
        
        self.assertTrue(calculated, "Reward calculation should complete without exception")

    def test_calculate_reward_with_crash(self):
        """Test reward calculation when a crash is found."""
        coverage_increase = 0.05
        crash_found = True
        novelty_score = 0.8
        execution_time = 0.05
        
        # Test that reward calculation with crash doesn't raise an exception
        try:
            reward = self.calculator.calculate_reward(
                coverage_increase, crash_found, novelty_score, execution_time
            )
            calculated = True
            self.assertIsInstance(reward, float)
            # Reward should be significantly higher when a crash is found
            self.assertGreater(reward, 1.0)
        except Exception as e:
            calculated = False
            print(f"Reward calculation with crash failed: {e}")
        
        self.assertTrue(calculated, "Reward calculation with crash should complete without exception")


class TestBaseFuzzingEnvironment(unittest.TestCase):
    """Test Base Fuzzing Environment functionality."""

    def setUp(self):
        """Set up test fixtures."""
        # For this test, we'll create a simple mock environment
        class MockFuzzingEnvironment(BaseFuzzingEnvironment):
            def __init__(self, config):
                super().__init__(config)
                self.max_steps = 100
                self.episode_step = 0
            
            def reset(self):
                self.episode_step = 0
                return np.zeros(128, dtype=np.float32)
            
            def step(self, action):
                self.episode_step += 1
                # Simple reward based on action
                reward = float(np.sum(action)) / len(action)
                done = self.episode_step >= self.max_steps
                info = {'steps': self.episode_step}
                return np.zeros(128, dtype=np.float32), reward, done, info
        
        config = {}
        self.env = MockFuzzingEnvironment(config)

    def test_reset_method(self):
        """Test the reset method."""
        try:
            state = self.env.reset()
            reset = True
            self.assertIsInstance(state, np.ndarray)
            self.assertEqual(state.shape, (128,))
            self.assertEqual(self.env.episode_step, 0)
        except Exception as e:
            reset = False
            print(f"Environment reset failed: {e}")
        
        self.assertTrue(reset, "Environment reset should complete without exception")

    def test_step_method(self):
        """Test the step method."""
        # First reset the environment
        self.env.reset()
        
        # Take a step with a simple action
        action = np.array([0.1, 0.2, 0.3, 0.4, 0.5])
        
        try:
            state, reward, done, info = self.env.step(action)
            stepped = True
            self.assertIsInstance(state, np.ndarray)
            self.assertIsInstance(reward, float)
            self.assertIsInstance(done, bool)
            self.assertIsInstance(info, dict)
            self.assertEqual(state.shape, (128,))
            self.assertEqual(self.env.episode_step, 1)
        except Exception as e:
            stepped = False
            print(f"Environment step failed: {e}")
        
        self.assertTrue(stepped, "Environment step should complete without exception")


if __name__ == '__main__':
    # Run the tests
    unittest.main()