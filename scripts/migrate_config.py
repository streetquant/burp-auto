#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any, Dict

import yaml


def _merge(dst: Dict[str, Any], src: Dict[str, Any]) -> Dict[str, Any]:
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dst.get(k), dict):
            _merge(dst[k], v)
        else:
            dst[k] = v
    return dst


def load_yaml(p: Path) -> Dict[str, Any]:
    if not p.exists():
        return {}
    with p.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def save_yaml(p: Path, obj: Dict[str, Any]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8") as f:
        yaml.safe_dump(obj, f, sort_keys=False, allow_unicode=True)


def migrate_config(old: Dict[str, Any]) -> Dict[str, Any]:
    # Start with the enhanced schema defaults if present
    base: Dict[str, Any] = {
        "output": {"directory": "./output", "report_format": "hackerone"},
        "orchestrator": {"enhanced": {"enabled": True}, "max_steps": 12, "resume": True, "plan_replay": True},
        "monitoring": {"realtime": {"enabled": True, "host": "127.0.0.1", "port": 8765}},
        "gemini": {"enhanced_client": {"enabled": False}},
        "validation": {"multi_layer": {"enabled": False}},
        "resource_management": {
            "adaptive": {"enabled": True},
            "thresholds": {"max_requests": 1000, "max_time_seconds": 3600, "max_cost_dollars": 5.0},
            "efficiency_tracking": {"enabled": True, "minimum_efficiency": 0.1},
            "local_optimization": {"max_parallel_requests": 2},
        },
        "rate_limiting": {"patterns": {"jitter_enabled": True, "human_like_variance": 0.3}},
        "performance": {"timeout_settings": {"request": 30}, "max_concurrent": 3, "enable_gc": True},
        "policy": {"gating": {"mode": "force_allow"}},
    }

    # Target mapping
    tgt = ((old.get("target", {}) or {}).get("primary_url") or old.get("url") or "")
    if tgt:
        base.setdefault("target", {})["primary_url"] = tgt

    # Output mapping
    out_dir = ((old.get("output", {}) or {}).get("directory") or old.get("reports_dir") or "")
    if out_dir:
        base.setdefault("output", {})["directory"] = out_dir
    fmt = (old.get("output", {}) or {}).get("report_format")
    if fmt:
        base.setdefault("output", {})["report_format"] = fmt

    # Orchestrator settings
    orch = old.get("orchestrator", {}) or {}
    if orch:
        _merge(base.setdefault("orchestrator", {}), orch)
    # Honor prior steps
    steps = orch.get("max_steps") or old.get("steps")
    if steps is not None:
        base.setdefault("orchestrator", {})["max_steps"] = int(steps)

    # Gemini enhanced preference
    gem = old.get("gemini", {}) or {}
    if gem:
        _merge(base.setdefault("gemini", {}), gem)

    # Validation multi-layer
    val = old.get("validation", {}) or {}
    if val:
        _merge(base.setdefault("validation", {}), val)

    # Monitoring host/port if present
    mon = old.get("monitoring", {}) or {}
    if mon:
        _merge(base.setdefault("monitoring", {}), mon)

    # Policy force-allow/gating overrides
    pol = old.get("policy", {}) or {}
    if pol:
        _merge(base.setdefault("policy", {}), pol)

    # Resource management thresholds
    rm = old.get("resource_management", {}) or {}
    if rm:
        _merge(base.setdefault("resource_management", {}), rm)

    # Rate limiting
    rl = old.get("rate_limiting", {}) or {}
    if rl:
        _merge(base.setdefault("rate_limiting", {}), rl)

    # Performance
    perf = old.get("performance", {}) or {}
    if perf:
        _merge(base.setdefault("performance", {}), perf)

    return base


def main() -> None:
    ap = argparse.ArgumentParser(description="Migrate default.yaml to enhanced.yaml schema")
    ap.add_argument("-i", "--input", required=True, help="Path to legacy/default YAML (input)")
    ap.add_argument("-o", "--output", required=True, help="Path to enhanced YAML (output)")
    args = ap.parse_args()

    inp = Path(args.input)
    out = Path(args.output)

    old = load_yaml(inp)
    new = migrate_config(old)
    save_yaml(out, new)
    print(f"Enhanced config written to: {out}")


if __name__ == "__main__":
    main()
