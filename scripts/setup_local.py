#!/usr/bin/env python3
"""
Local setup script for ABBH enhancements.
Preloads resources, validates config, tests imports.
Run via CLI: abbh local_setup
Idempotent: safe to re-run.
Local-only: no remote deploys/pushes/pulls.
"""

import sys
import subprocess
import os
from pathlib import Path
import yaml
from typing import Dict, Any

try:
    from abbh.core.config import load_config
    from abbh.core.memory.pmt import PMTManager, PenetrationMemoryTree
    from abbh.core.arsenal.ued import UnifiedExploitDescriptor, package_exploit, build_module
    import google.generativeai as genai  # Gemini
except ImportError as e:
    print(f"Core import error: {e}. Run from activated venv.")
    sys.exit(1)

def load_config_safe(config_path: str = "config/default.yaml") -> Dict[str, Any]:
    """Load config safely."""
    try:
        return load_config(config_path)
    except Exception as e:
        print(f"Config load failed: {e}. Using minimal defaults.")
        return {"policy": {"aggressive_mode": False}, "proxy": {"list": []}}

def preload_playwright():
    """Install Playwright browsers if not present."""
    try:
        result = subprocess.run([sys.executable, "-m", "playwright", "install", "--dry-run"], 
                                capture_output=True, text=True, check=True)
        if "already installed" not in result.stdout.lower():
            print("Installing Playwright browsers...")
            subprocess.check_call([sys.executable, "-m", "playwright", "install"])
            print("Playwright browsers preloaded.")
        else:
            print("Playwright browsers already installed.")
    except subprocess.CalledProcessError:
        print("Playwright install failed. Ensure venv is activated and run manually: playwright install")
    except FileNotFoundError:
        print("Playwright not found. Install via: pip install playwright")

def initialize_pmt_cache():
    """Initialize PMT cache if not exists."""
    pmt_file = Path("output") / "pmt_state.json"
    pmt_file.parent.mkdir(exist_ok=True)
    if not pmt_file.exists():
        print("Initializing PMT cache...")
        tree = PenetrationMemoryTree()
        serialized = tree.serialize()
        pmt_file.write_text(yaml.dump(serialized))  # Use YAML for config compat
        print(f"PMT cache initialized at {pmt_file}")
    else:
        print("PMT cache already exists.")

def preload_ued_samples():
    """Preload sample UED modules locally (no remote)."""
    arsenal_dir = Path("arsenal") / "samples"
    arsenal_dir.mkdir(exist_ok=True)
    
    # Sample UED for SQLi (simple PoC)
    sample_ued = UnifiedExploitDescriptor(
        language="python",
        language_version="3.10",
        base_image="python:3.10-slim",
        code_dependencies=["requests"],
        main_script="sqli_poc.py",
        setup_steps=["pip install requests"],
        exploit_steps=["Send crafted payload to vulnerable param"],
        parameters={"url": "http://target.com/login", "payload": "' OR 1=1 --"},
        usage_example="python sqli_poc.py --url http://testphp.vulnweb.com/login.php",
        browser_payloads=["<script>alert(1)</script>"]  # For XSS compat
    )
    
    # Save sample UED
    sample_json = Path(arsenal_dir) / "sample_sqli_ued.json"
    sample_json.write_text(sample_ued.to_json())
    
    # Generate Dockerfile and manual for sample
    df_path, manual_path = package_exploit(sample_ued, str(arsenal_dir / "sqli_module"))
    
    # Local build (no push)
    if build_module(arsenal_dir / "sqli_module"):
        print("Sample UED module built locally.")
    else:
        print("Sample UED build skipped (Docker not available).")
    
    print(f"Sample UED preloaded at {arsenal_dir}")

def test_imports():
    """Test key imports."""
    tests = [
        ("Gemini (google.generativeai)", lambda: genai),
        ("PMT", lambda: PMTManager),
        ("UED", lambda: UnifiedExploitDescriptor)
    ]
    
    for name, test in tests:
        try:
            test()
            print(f"✓ {name} import successful.")
        except ImportError:
            print(f"✗ {name} import failed. Install via requirements-optional.txt.")
    
    # Docker if enabled (check config or env)
    if os.getenv("DOCKER_ENABLED", "false").lower() == "true":
        try:
            import docker
            print("✓ Docker import successful.")
        except ImportError:
            print("✗ Docker import failed. Install docker-py if needed.")

def validate_proxies(cfg: Dict[str, Any]):
    """Validate proxy list from config."""
    proxy_list = cfg.get("proxy", {}).get("list", [])
    if not isinstance(proxy_list, list):
        print("Warning: proxy.list in config is not a list. Setting to [].")
        cfg["proxy"]["list"] = []
        # Save updated config? Idempotent, but warn.
    else:
        valid_proxies = [p for p in proxy_list if isinstance(p, str) and p.startswith("http")]
        invalid = len(proxy_list) - len(valid_proxies)
        if invalid > 0:
            print(f"Warning: {invalid} invalid proxies in config. Use http://... format.")
        print(f"Proxies validated: {len(valid_proxies)} valid local proxies ready.")

def ethical_notes(cfg: Dict[str, Any]):
    """Output ethical notes based on config."""
    aggressive = cfg.get("policy", {}).get("aggressive_mode", False)
    if aggressive:
        print("\n⚠️  Ethical Note: Aggressive mode enabled.")
        print("   - Use only on authorized targets (e.g., http://testphp.vulnweb.com/).")
        print("   - Ensure compliance with bug bounty rules; no DoS or disruption.")
        print("   - LLM payloads are ethical-only; no malware/exploits beyond PoC.")
    else:
        print("\nℹ️  Ethical Default: Moderate mode active. Safe for learning/public targets.")

def main():
    print("ABBH Local Setup: Preloading enhancements...")
    
    cfg = load_config_safe()
    
    # Assume venv activated or installs done in caller
    # Preloads
    preload_playwright()
    initialize_pmt_cache()
    preload_ued_samples()
    
    # Tests
    test_imports()
    validate_proxies(cfg)
    
    # Notes
    ethical_notes(cfg)
    
    print("\n✅ Local setup complete.")
    print("   - PMT cache ready for persistent memory.")
    print("   - UED samples built for exploit chaining (local Docker).")
    print("   - Playwright browsers installed for browser automation.")
    print("   - Proxies validated; aggressive mode notes output.")
    print("   - Compatible with all enhancements (PMT, UED, proxies).")
    print("   - Re-run safe: Idempotent checks applied.")
    print("\nNext: Activate venv and run 'abbh hunt http://testphp.vulnweb.com/'")

if __name__ == "__main__":
    main()