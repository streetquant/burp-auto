"""Unit tests for Enhancements 4, 7, 8: LLM-Driven Payloads, Noise Handling, Aggressive Mode."""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from typing import List, Dict, Any

from abbh.utils.payload_manager import PayloadManager
from abbh.analyzers.anomaly.statistical import StatisticalAnomaly
from abbh.core.policy.llm_policy import LLMPolicyController
from abbh.core.config import load_config
from abbh.core.memory.pmt import PenetrationMemoryTree


@pytest.fixture
def config():
    """Mock config with enhancements enabled."""
    config = load_config("config/default.yaml")
    config.data["payloads"]["enable_llm_craft"] = True
    config.data["anomaly"]["noise_threshold"] = 0.5
    config.data["policy"]["aggressive_mode"] = True
    config.data["memory"]["enable_pmt"] = True
    return config


class TestEnh4LLMPayloads:
    """Tests for Enhancement 4: Iterative LLM payload crafting."""

    @pytest.mark.asyncio
    async def test_iterative_craft(self, config):
        """Test iterative_craft generates variants and refines based on response."""
        with patch("abbh.utils.payload_manager.EnhancedGeminiClient") as mock_gemini:
            mock_client = AsyncMock()
            mock_gemini.return_value = mock_client
            mock_response1 = "Variant1'; Variant2'; Variant3'"
            mock_response2 = "Refined: ' OR 1=1 -- evasion"
            mock_client.generate_text.side_effect = [mock_response1, mock_response2]

            pm = PayloadManager(config)
            base_payloads = ["' OR 1=1--"]
            response_analysis = "WAF blocked basic SQLi"
            crafted = await pm.iterative_craft(base_payloads, "sqli", response_analysis, max_iterations=2)

            assert len(crafted) >= 3  # Base + variants + refined
            assert any("Variant" in p for p in crafted)
            assert "Refined" in crafted[-1]
            mock_client.generate_text.assert_called()

    @pytest.mark.asyncio
    async def test_iterative_craft_stores_in_pmt(self, config):
        """Test crafted payloads stored in PMT."""
        with patch("abbh.utils.payload_manager.EnhancedGeminiClient") as mock_gemini:
            mock_client = AsyncMock()
            mock_gemini.return_value = mock_client
            mock_client.generate_text.return_value = "Test variant"

            pm = PayloadManager(config)
            await pm.iterative_craft(["base"], "sqli", "")

            # Assert PMT node added (via print or direct check)
            assert pm.pmt.nodes  # Non-empty


class TestEnh7NoiseHandling:
    """Tests for Enhancement 7: Multi-service noise filter."""

    @pytest.mark.asyncio
    async def test_web_signal_filter_llm_classify(self, config):
        """Test filter classifies web vs noise using LLM mock."""
        signals = [
            {"url": "http://example.com/api", "method": "GET", "status": 200, "content_type": "application/json"},
            {"url": "smtp://mail.example.com", "method": "N/A", "status": 25, "content_type": "N/A"},
        ]

        with patch.object(StatisticalAnomaly, "llm_client", new=AsyncMock()) as mock_llm:
            mock_llm.generate_text.return_value = '{"classifications": [{"signal_index": 0, "classification": "web", "confidence": 0.9}, {"signal_index": 1, "classification": "noise", "confidence": 0.8}]}'

            anomaly = StatisticalAnomaly(config=config)
            filtered = await anomaly.web_signal_filter(signals)

            assert len(filtered["web_signals"]) == 1
            assert len(filtered["noise_signals"]) == 1
            assert filtered["web_signals"][0]["url"] == "http://example.com/api"

    def test_web_signal_filter_heuristic_fallback(self, config):
        """Test heuristic fallback when LLM fails."""
        signals = [
            {"url": "http://example.com/page.html", "content_type": "text/html"},
            {"url": "ftp://files.example.com", "content_type": "N/A"},
        ]

        anomaly = StatisticalAnomaly(config=config)
        with patch.object(anomaly, "llm_client", new=MagicMock()):  # Force fallback
            anomaly.llm_client.generate_text.side_effect = Exception("LLM fail")
            filtered = asyncio.run(anomaly.web_signal_filter(signals))

            assert len(filtered["web_signals"]) == 1  # HTML is web
            assert len(filtered["noise_signals"]) == 1  # FTP is noise

    def test_web_signal_filter_threshold(self, config):
        """Test anomaly threshold filters web signals."""
        signals = [
            {"url": "http://example.com/api", "status": 500, "anomalies": True},  # High anomaly
            {"url": "http://example.com/normal", "status": 200, "anomalies": False},  # Low
        ]

        anomaly = StatisticalAnomaly(config=config)
        anomaly.noise_threshold = 0.3  # Low threshold for test
        with patch.object(anomaly, "_compute_simple_anomaly_score", return_value=0.6):  # Mock high score
            filtered = asyncio.run(anomaly.web_signal_filter(signals))

        assert len(filtered["web_signals"]) == 2  # Both above threshold


class TestEnh8AggressiveMode:
    """Tests for Enhancement 8: Aggressive mode toggle."""

    @pytest.mark.asyncio
    async def test_aggressive_mode_applied(self, config):
        """Test aggressive_mode boosts options and adds unsanitized payloads."""
        config["policy"]["aggressive_mode"] = True

        with patch("abbh.core.policy.llm_policy.GeminiClient") as mock_client:
            mock_gemini = AsyncMock()
            mock_client.return_value = mock_gemini
            mock_consent = "yes, ethical"
            mock_gemini.generate_text.return_value = mock_consent

            policy = LLMPolicyController(config)
            decision = await policy.decide("sqli", {"target": "http://test.com"})

            assert decision["options"]["parallel_boost"] > 1.0
            assert decision["options"].get("rate_limit", 60) > 60
            assert any("DROP" in p or "xp_cmdshell" in p for p in decision["payloads"])  # Unsanitized
            assert "Aggressive mode applied" in decision["rationale"]

    @pytest.mark.asyncio
    async def test_aggressive_mode_ethical_block(self, config):
        """Test ethical consent blocks aggressive mode."""
        config["policy"]["aggressive_mode"] = True

        with patch("abbh.core.policy.llm_policy.GeminiClient") as mock_client:
            mock_gemini = AsyncMock()
            mock_client.return_value = mock_gemini
            mock_gemini.generate_text.return_value = "no, out of scope"

            policy = LLMPolicyController(config)
            decision = await policy.decide("sqli", {"target": "http://test.com"})

            # Should not apply boosts if blocked
            assert "parallel_boost" not in decision["options"] or decision["options"]["parallel_boost"] == 1.0
            assert "Aggressive mode applied" not in decision["rationale"]

    def test_aggressive_mode_disabled(self, config):
        """Test no aggressive changes when disabled."""
        config["policy"]["aggressive_mode"] = False

        policy = LLMPolicyController(config)
        decision = asyncio.run(policy.decide("sqli", {"target": "http://test.com"}))

        assert decision["options"].get("parallel_boost", 1.0) == 1.0
        assert "Aggressive mode applied" not in decision["rationale"]


if __name__ == "__main__":
    pytest.main(["-v", __file__])