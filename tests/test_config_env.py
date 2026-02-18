from __future__ import annotations
import os

from abbh.core.config import load_config


def test_env_interpolation(monkeypatch):
    # Ensure placeholder gets replaced from env
    monkeypatch.setenv("GEMINI_API_KEY", "dummy-test-key")
    cfg = load_config("config/default.yaml")
    assert cfg.get("gemini", {}).get("api_key") == "dummy-test-key"


def test_env_default_missing(monkeypatch):
    # Unset UPSTREAM_PROXY; default should be empty string via ${VAR:-}
    monkeypatch.delenv("UPSTREAM_PROXY", raising=False)
    cfg = load_config("config/default.yaml")
    upstream = ((cfg.get("integrations", {}) or {}).get("interception", {}) or {}).get("upstream_proxy")
    assert upstream is None
