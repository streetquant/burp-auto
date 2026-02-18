from __future__ import annotations
import json
import os
from pathlib import Path

from fastapi.testclient import TestClient

from abbh.monitoring.api import api
from abbh.core.config import load_config


def _out_dir() -> Path:
    cfg = load_config(os.getenv("ABBH_CONFIG", "config/default.yaml"))
    return Path((cfg.get("output", {}) or {}).get("directory", "./output"))


def test_ui_serves_html():
    with TestClient(api) as client:
        r = client.get("/ui")
    assert r.status_code == 200
    assert "BBH Live Graph" in r.text
    # Chart.js script included
    assert "cdn.jsdelivr.net/npm/chart.js" in r.text


def test_oob_event_flow():
    with TestClient(api) as client:
        token = "unittest-token-123"
        r1 = client.get(f"/oob/{token}")
        assert r1.status_code in (200, 307, 308)
        r2 = client.get(f"/oob_events?token={token}")
        assert r2.status_code == 200
        data = r2.json()
        assert data["count"] >= 1
        assert any(item.get("token") == token for item in data.get("items", []))


def test_findings_screenshot_url_augmented(tmp_path: Path):
    # Prepare a synthetic screenshot finding
    out = _out_dir()
    out.mkdir(parents=True, exist_ok=True)
    shots = out / "screenshots"
    shots.mkdir(parents=True, exist_ok=True)
    img = shots / "example.png"
    img.write_bytes(b"\x89PNG\r\n\x1a\n")
    findings = out / "findings.jsonl"
    rec = {
        "type": "finding",
        "ts": "2025-01-01T00:00:00Z",
        "url": "http://testphp.vulnweb.com/",
        "category": "evidence.screenshot",
        "title": "Test shot",
        "details": {"screenshot_path": str(img)},
        "severity": "info",
        "confidence": 30,
    }
    # Append
    with findings.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")

    with TestClient(api) as client:
        r = client.get("/findings?category=evidence.screenshot")
    assert r.status_code == 200
    data = r.json()
    assert data["count"] >= 1
    # ensure screenshot_url is present for at least one record
    assert any((item.get("details") or {}).get("screenshot_url") for item in data.get("items", []))
