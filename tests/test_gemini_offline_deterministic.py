import asyncio

from abbh.integrations.llm.gemini_client import GeminiClient


def test_analyze_vulnerability_offline_deterministic_next_action():
    cfg = {"gemini": {"api_key": ""}}  # Force offline
    g = GeminiClient(cfg)
    ctx = {
        "available_actions": [
            {"tool": "xss"},
            {"tool": "sqli"},
            {"tool": "cors"},
        ],
        "previous_results": {"sqli": {"findings": 0}},
    }

    res = asyncio.run(g.analyze_vulnerability(ctx))
    assert isinstance(res, dict)
    # Priority order has sqli before xss, but sqli already executed, so expect xss next
    assert res.get("next_action", {}).get("tool") == "xss"
    assert "suggested_order" in res
