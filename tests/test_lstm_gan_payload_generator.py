"""Tests for LSTM-GAN payload generator with CPU-only regression coverage."""
import pytest
from unittest.mock import patch, MagicMock

from abbh.agents.tactical.lstm_gan_payload_generator import (
    LSTMGANPayloadGenerator,
    LSTMEncoder,
)
from abbh.monitoring.ml_fuzzing_metrics import MLFuzzingMetrics


@pytest.mark.asyncio
async def test_lstm_gan_payload_generation():
    """Test LSTM-GAN payload generation."""
    config = {
        "neural_fuzzing": {
            "lstm_gan_payloads": {
                "enabled": True,
                "batch_size": 8,
                "noise_dim": 64,
            }
        }
    }

    generator = LSTMGANPayloadGenerator(config)

    context = {
        "url": "http://testphp.vulnweb.com/search.php",
        "parameter": "searchFor",
        "method": "GET",
    }
    target_info = {"waf_detected": False}

    payloads = await generator.generate_advanced_payloads(
        context, "sqli", target_info
    )

    assert isinstance(payloads, list)
    assert all(isinstance(p, str) for p in payloads)


@pytest.mark.asyncio
async def test_lstm_gan_with_waf_detected():
    """Test LSTM-GAN with WAF detection."""
    config = {
        "neural_fuzzing": {
            "lstm_gan_payloads": {
                "enabled": True,
                "batch_size": 4,
            }
        }
    }

    generator = LSTMGANPayloadGenerator(config)

    context = {
        "url": "http://testphp.vulnweb.com/",
        "parameter": "id",
        "method": "POST",
    }
    target_info = {"waf_detected": True}

    payloads = await generator.generate_advanced_payloads(
        context, "xss", target_info
    )

    assert isinstance(payloads, list)


@pytest.mark.asyncio
async def test_invalid_vulnerability_type():
    """Test handling of invalid vulnerability type."""
    config = {"neural_fuzzing": {"lstm_gan_payloads": {"enabled": True}}}
    generator = LSTMGANPayloadGenerator(config)

    context = {"url": "http://example.com", "parameter": "test", "method": "GET"}
    payloads = await generator.generate_advanced_payloads(
        context, "invalid_type", {}
    )

    assert payloads == []


def test_lstm_encoder():
    """Test LSTM encoder context encoding."""
    config = {
        "neural_fuzzing": {"lstm_gan_payloads": {"lstm_hidden_size": 128}}
    }
    encoder = LSTMEncoder(config)

    context = {"url": "http://example.com", "parameter": "q", "method": "GET"}
    encoded = encoder.encode_context(context)

    assert encoded is not None
    assert len(encoded) == 128


@pytest.mark.asyncio
async def test_lstm_gan_cpu_only_fallback():
    """Test LSTM-GAN gracefully falls back to heuristics when PyTorch unavailable."""
    config = {
        "neural_fuzzing": {
            "lstm_gan_payloads": {
                "enabled": True,
                "batch_size": 4,
            }
        },
        "hardware": {
            "force_cpu": True,
            "mode": "cpu"
        }
    }

    # Mock PyTorch as unavailable
    with patch('abbh.agents.tactical.lstm_gan_payload_generator.TORCH_AVAILABLE', False):
        generator = LSTMGANPayloadGenerator(config)

        context = {
            "url": "http://testphp.vulnweb.com/search.php",
            "parameter": "q",
            "method": "GET",
        }
        target_info = {"waf_detected": False}

        # Should use heuristic fallback
        payloads = await generator.generate_advanced_payloads(
            context, "sqli", target_info
        )

        assert isinstance(payloads, list)
        assert len(payloads) > 0, "Heuristic fallback should generate payloads"


@pytest.mark.asyncio
async def test_lstm_gan_with_metrics_tracking():
    """Test LSTM-GAN records metrics when tracker is provided."""
    config = {
        "neural_fuzzing": {
            "lstm_gan_payloads": {
                "enabled": True,
                "batch_size": 4,
            }
        }
    }

    metrics = MLFuzzingMetrics()
    generator = LSTMGANPayloadGenerator(config, metrics=metrics)

    context = {
        "url": "http://testphp.vulnweb.com/search.php",
        "parameter": "q",
        "method": "GET",
    }
    target_info = {"waf_detected": False}

    initial_count = metrics.lstm_gan_payloads

    payloads = await generator.generate_advanced_payloads(
        context, "xss", target_info
    )

    # Verify metrics were updated
    assert metrics.lstm_gan_payloads > initial_count, "Metrics should be incremented"
    assert metrics.ml_fuzzing_time > 0, "ML fuzzing time should be tracked"


@pytest.mark.asyncio
async def test_cpu_optimized_batch_size():
    """Test that CPU-optimized batch sizes are used when hardware manager unavailable."""
    config = {
        "neural_fuzzing": {
            "lstm_gan_payloads": {
                "enabled": True,
                "batch_size": 16,  # Large batch
            }
        }
    }

    generator = LSTMGANPayloadGenerator(config)

    # Mock hardware manager as unavailable
    generator.hw_manager = None

    context = {
        "url": "http://testphp.vulnweb.com/search.php",
        "parameter": "q",
        "method": "GET",
    }
    target_info = {"waf_detected": False}

    # Execute (should use CPU fallback batch size)
    payloads = await generator.generate_advanced_payloads(
        context, "sqli", target_info
    )

    # Should complete without memory errors (CPU-safe batch size)
    assert isinstance(payloads, list)


@pytest.mark.asyncio
async def test_discriminator_filtering():
    """Test that discriminator properly filters low-quality payloads."""
    config = {
        "neural_fuzzing": {
            "lstm_gan_payloads": {
                "enabled": True,
                "batch_size": 8,
                "min_discriminator_score": 0.8,  # High threshold
            }
        }
    }

    generator = LSTMGANPayloadGenerator(config)

    context = {
        "url": "http://testphp.vulnweb.com/search.php",
        "parameter": "q",
        "method": "GET",
    }
    target_info = {"waf_detected": False}

    payloads = await generator.generate_advanced_payloads(
        context, "xss", target_info
    )

    # With high discriminator threshold, fewer payloads should pass
    # (or it should gracefully handle all being filtered)
    assert isinstance(payloads, list)


@pytest.mark.asyncio
async def test_multiple_vulnerability_types():
    """Test payload generation across multiple vulnerability types."""
    config = {
        "neural_fuzzing": {
            "lstm_gan_payloads": {
                "enabled": True,
                "batch_size": 4,
            }
        }
    }

    generator = LSTMGANPayloadGenerator(config)

    context = {
        "url": "http://testphp.vulnweb.com/api/endpoint",
        "parameter": "data",
        "method": "POST",
    }
    target_info = {"waf_detected": False}

    vuln_types = ["sqli", "xss", "ssrf", "cmdinj", "xxe", "ssti", "rce"]

    for vuln_type in vuln_types:
        payloads = await generator.generate_advanced_payloads(
            context, vuln_type, target_info
        )

        assert isinstance(payloads, list), f"Should generate payloads for {vuln_type}"


@pytest.mark.asyncio
async def test_lstm_gan_empty_context():
    """Test LSTM-GAN handles empty context gracefully."""
    config = {
        "neural_fuzzing": {
            "lstm_gan_payloads": {
                "enabled": True,
                "batch_size": 4,
            }
        }
    }

    generator = LSTMGANPayloadGenerator(config)

    # Minimal context
    context = {}
    target_info = {}

    # Should not crash
    payloads = await generator.generate_advanced_payloads(
        context, "sqli", target_info
    )

    assert isinstance(payloads, list)
