"""Tests for neural fuzzing engine."""
import pytest

from abbh.agents.fuzzing.neural_fuzzing_engine import (
    NeuralFuzzingEngine,
    GradientGuidedOptimizer,
    ProgramSmoother,
)


@pytest.mark.asyncio
async def test_gradient_guided_generation():
    """Test gradient-guided input generation."""
    config = {
        "neural_fuzzing": {
            "gradient_guided": {
                "enabled": True,
                "learning_rate": 0.01,
                "mutation_intensity": 0.3,
            }
        }
    }

    engine = NeuralFuzzingEngine(config)

    seed_inputs = ["test", "input", "data"]
    results = await engine.generate_gradient_guided_inputs(
        "http://testphp.vulnweb.com/search.php",
        seed_inputs,
        "sqli",
    )

    assert len(results) > len(seed_inputs)
    assert all(isinstance(r, dict) for r in results)
    assert all("payload" in r for r in results)
    assert all("mutation_score" in r for r in results)
    assert all("technique" in r for r in results)


@pytest.mark.asyncio
async def test_empty_seed_inputs():
    """Test handling of empty seed inputs."""
    config = {"neural_fuzzing": {"gradient_guided": {"enabled": True}}}
    engine = NeuralFuzzingEngine(config)

    results = await engine.generate_gradient_guided_inputs(
        "http://testphp.vulnweb.com/",
        [],
        "xss",
    )

    assert results == []


@pytest.mark.asyncio
async def test_program_smoother():
    """Test program smoothing approximation."""
    config = {"neural_fuzzing": {"gradient_guided": {"smoothing_factor": 0.5}}}
    smoother = ProgramSmoother(config)

    seeds = ["test1", "test2", "test3"]
    model = await smoother.create_approximation("http://example.com", seeds)

    assert model is not None
    assert hasattr(model, "weights")


def test_gradient_optimizer():
    """Test gradient computation."""
    config = {"neural_fuzzing": {"gradient_guided": {"learning_rate": 0.01}}}
    optimizer = GradientGuidedOptimizer(config)

    import numpy as np

    encoded = np.array([1.0, 2.0, 3.0])
    from abbh.agents.fuzzing.neural_fuzzing_engine import SmoothProgramApproximation

    model = SmoothProgramApproximation(np.array([0.5, 0.5, 0.5]))
    coverage_pred = np.array([0.1, 0.2, 0.3])

    gradient = optimizer.compute_gradient("test", model, coverage_pred)

    assert isinstance(gradient, np.ndarray)
    assert gradient.size > 0


@pytest.mark.asyncio
async def test_neural_fuzzing_with_different_vuln_types():
    """Test fuzzing with different vulnerability types."""
    config = {"neural_fuzzing": {"gradient_guided": {"enabled": True}}}
    engine = NeuralFuzzingEngine(config)

    vuln_types = ["sqli", "xss", "ssrf", "cmdinj"]

    for vuln_type in vuln_types:
        results = await engine.generate_gradient_guided_inputs(
            "http://testphp.vulnweb.com/",
            ["test"],
            vuln_type,
        )
        assert len(results) > 0
        assert all(r["vulnerability_type"] == vuln_type for r in results)
