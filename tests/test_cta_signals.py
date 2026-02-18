from __future__ import annotations
from pathlib import Path
from typing import Any, Dict
import json
import pytest

from abbh.agents.graph.graph_orchestrator import GraphOrchestrator


def _write_jsonl(path: Path, objs: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for o in objs:
            f.write(json.dumps(o) + "\n")


@pytest.mark.asyncio
async def test_cta_open_redirect_influence(tmp_path):
    out = tmp_path
    interactions = out / "interactions.jsonl"
    _write_jsonl(
        interactions,
        [
            {
                "request": {
                    "url": "http://t.local/path?redirect=http://evil.example",
                    "method": "GET",
                },
                "response": {"headers": {}},
            }
        ],
    )

    cfg: Dict[str, Any] = {
        "output": {"directory": str(out)},
        "target": {"primary_url": "http://t.local"},
        "testing_strategy": {"time_budget": "5m"},
        "orchestrator": {
            "router": {"weights": {"als": 0.0, "bias": 0.0, "llm": 0.0, "cta": 1.0}},
            "enable": {
                "open_redirect": True,
                "xss": True,
                "sqli": True,
            },
        },
    }

    orch = GraphOrchestrator(cfg)
    state: Dict[str, Any] = {"memory": {}, "findings_count": 0, "discovered_params": {}}
    res = await orch._router(state)
    assert res.get("next") == "open_redirect"


@pytest.mark.asyncio
async def test_cta_csrf_influence(tmp_path):
    out = tmp_path
    interactions = out / "interactions.jsonl"
    # 7 POSTs without token-like params -> high CSRF risk
    posts = [
        {
            "request": {"url": f"http://t.local/form{i}", "method": "POST", "post_data": "username=alice&password=secret"},
            "response": {"headers": {}},
        }
        for i in range(7)
    ]
    _write_jsonl(interactions, posts)

    cfg: Dict[str, Any] = {
        "output": {"directory": str(out)},
        "target": {"primary_url": "http://t.local"},
        "testing_strategy": {"time_budget": "5m"},
        "orchestrator": {
            "router": {"weights": {"als": 0.0, "bias": 0.0, "llm": 0.0, "cta": 1.0}},
            "enable": {
                "csrf": True,
                "xss": True,
                "sqli": True,
            },
        },
    }

    orch = GraphOrchestrator(cfg)
    state: Dict[str, Any] = {"memory": {}, "findings_count": 0, "discovered_params": {}}
    res = await orch._router(state)
    assert res.get("next") == "csrf"


@pytest.mark.asyncio
async def test_cta_cors_influence(tmp_path):
    out = tmp_path
    interactions = out / "interactions.jsonl"
    _write_jsonl(
        interactions,
        [
            {
                "request": {"url": "http://t.local/api", "method": "GET"},
                "response": {
                    "headers": {
                        "Access-Control-Allow-Origin": "*",
                        "Access-Control-Allow-Credentials": "true",
                    }
                },
            }
        ],
    )

    cfg: Dict[str, Any] = {
        "output": {"directory": str(out)},
        "target": {"primary_url": "http://t.local"},
        "testing_strategy": {"time_budget": "5m"},
        "orchestrator": {
            "router": {"weights": {"als": 0.0, "bias": 0.0, "llm": 0.0, "cta": 1.0}},
            "enable": {
                "cors": True,
                "xss": True,
                "sqli": True,
            },
        },
    }

    orch = GraphOrchestrator(cfg)
    state: Dict[str, Any] = {"memory": {}, "findings_count": 0, "discovered_params": {}}
    res = await orch._router(state)
    assert res.get("next") == "cors"


@pytest.mark.asyncio
async def test_cta_bias_mix_ordering(tmp_path):
    out = tmp_path
    interactions = out / "interactions.jsonl"
    findings = out / "findings.jsonl"

    # CTA favors open_redirect
    _write_jsonl(
        interactions,
        [
            {"request": {"url": "http://t.local/path?redirect=http://evil.example", "method": "GET"}, "response": {"headers": {}}}
        ],
    )
    # Bias favors XSS via posture 'missing security headers' (security_posture category)
    _write_jsonl(
        findings,
        [
            {
                "category": "security_posture",
                "details": {"suspicions": ["Missing security headers", "Missing security headers", "Missing security headers"]},
                "severity": "low",
                "ts": "2025-01-01T00:00:00+00:00",
            }
        ],
    )

    cfg: Dict[str, Any] = {
        "output": {"directory": str(out)},
        "target": {"primary_url": "http://t.local"},
        "testing_strategy": {"time_budget": "5m"},
        "orchestrator": {
            # ALS disabled for deterministic mixing; test bias vs CTA
            "router": {"weights": {"als": 0.0, "bias": 0.25, "llm": 0.0, "cta": 0.1}},
            "enable": {
                "open_redirect": True,
                "xss": True,
            },
        },
    }

    orch = GraphOrchestrator(cfg)
    state: Dict[str, Any] = {"memory": {}, "findings_count": 0, "discovered_params": {}}
    res = await orch._router(state)
    # Bias should outweigh small CTA in this mix -> expect xss
    assert res.get("next") == "xss"


@pytest.mark.asyncio
async def test_cta_als_bias_mix(tmp_path):
    out = tmp_path
    interactions = out / "interactions.jsonl"
    findings = out / "findings.jsonl"

    # CTA favors open_redirect (redirect param + absolute URL)
    _write_jsonl(
        interactions,
        [
            {"request": {"url": "http://t.local/path?redirect=http://evil.example", "method": "GET"}, "response": {"headers": {}}}
        ],
    )
    # Bias + ALS features via posture 'missing security headers'
    _write_jsonl(
        findings,
        [
            {
                "category": "security_posture",
                "details": {"suspicions": ["Missing security headers", "Missing security headers", "Missing security headers"]},
                "severity": "low",
                "ts": "2025-01-01T00:00:00+00:00",
            }
        ],
    )

    # Seed ALS state to favor xss on missing_headers feature
    host = "t.local"
    als_state = {
        "version": 1,
        "arms": {
            "xss": {"weights": {"missing_headers": 1.0}, "count": 10},
            "open_redirect": {"weights": {}, "count": 0},
        },
    }
    (out / f"learning_state-{host}.json").write_text(json.dumps(als_state), encoding="utf-8")

    cfg: Dict[str, Any] = {
        "output": {"directory": str(out)},
        "target": {"primary_url": f"http://{host}"},
        "testing_strategy": {"time_budget": "5m"},
        "learning": {"enabled": True},
        "orchestrator": {
            # combine ALS + bias + CTA
            "router": {"weights": {"als": 0.6, "bias": 0.25, "llm": 0.0, "cta": 0.1}},
            "enable": {
                "open_redirect": True,
                "xss": True,
            },
        },
    }

    orch = GraphOrchestrator(cfg)
    state: Dict[str, Any] = {"memory": {}, "findings_count": 0, "discovered_params": {}}
    res = await orch._router(state)
    # ALS + bias towards xss should outweigh CTA open_redirect
    assert res.get("next") == "xss"
