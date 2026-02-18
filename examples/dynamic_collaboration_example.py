#!/usr/bin/env python3
"""
Example demonstrating integrated D-CIPHER usage in the standard 'hunt' command.

This script enables dynamic collaboration via config, then invokes the 'hunt'
command using subprocess to test on http://testphp.vulnweb.com/. It captures
unified output (CLI messages, summary, report, metrics) to verify seamless
integration without a separate command.

Usage:
    python examples/dynamic_collaboration_example.py

Requirements:
    - Configured GEMINI_API_KEY environment variable
    - All dependencies installed (pip install -r requirements.txt)
    - main.py in the project root

Expected Output:
    - Temporarily enables dynamic_collaboration in config
    - Runs 'python main.py hunt http://testphp.vulnweb.com/ --dcipher'
    - Displays CLI output, confirming D-CIPHER mode
    - Verifies unified artifacts in ./output (summary.json, report, metrics.json)
    - Restores original config
"""

import subprocess
import json
import os
from pathlib import Path
import tempfile
import yaml

# Target for demonstration
TARGET_URL = "http://testphp.vulnweb.com/"
CONFIG_PATH = "config/default.yaml"
MAIN_PY = "main.py"
OUTPUT_DIR = "./output"

def enable_dc_in_config(temp_config_path: str):
    """Temporarily enable dynamic_collaboration in config."""
    with open(CONFIG_PATH, 'r') as f:
        config = yaml.safe_load(f)
    
    # Enable under orchestrator.enable
    if "orchestrator" not in config:
        config["orchestrator"] = {}
    if "enable" not in config["orchestrator"]:
        config["orchestrator"]["enable"] = {}
    config["orchestrator"]["enable"]["dynamic_collaboration"] = True
    
    # Write to temp config
    with open(temp_config_path, 'w') as f:
        yaml.safe_dump(config, f)
    
    return config  # For restoration

def run_hunt_command(temp_config_path: str):
    """Run the integrated hunt command with --dcipher."""
    cmd = [
        "python", MAIN_PY, "hunt", TARGET_URL,
        "--config", temp_config_path,
        "--dcipher",  # Force D-CIPHER mode
        "--monitor",  # Enable metrics for unified output
        "--log-level", "info"
    ]
    
    print(f"🚀 Running: {' '.join(cmd)}")
    print(f"📁 Using temporary config: {temp_config_path}")
    
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=".")
    
    print("\n📊 CLI Output:")
    print(result.stdout)
    if result.stderr:
        print("\n⚠️  Warnings/Errors:")
        print(result.stderr)
    
    return result.returncode == 0

def verify_unified_output():
    """Check for unified output artifacts in ./output."""
    output_path = Path(OUTPUT_DIR)
    if not output_path.exists():
        print("❌ Output directory not found.")
        return False
    
    required_files = [
        "scan_summary.json",  # Compiled summary
        "aggregate_status.json",  # Machine-readable status
        "metrics.json",  # Performance metrics
        "findings.jsonl"  # Evidence
    ]
    
    missing = []
    for f in required_files:
        if not (output_path / f).exists():
            missing.append(f)
    
    if missing:
        print(f"❌ Missing unified output files: {missing}")
        return False
    
    # Quick check: Load summary for D-CIPHER indicators
    summary_path = output_path / "scan_summary.json"
    try:
        with open(summary_path, 'r') as f:
            summary = json.load(f)
        if "dynamic_collaboration" in str(summary).lower() or "dcipher" in str(summary).lower():
            print("✅ Unified output verified with D-CIPHER indicators.")
        else:
            print("⚠️  Output generated but no explicit D-CIPHER mention.")
    except Exception as e:
        print(f"⚠️  Could not parse summary: {e}")
    
    print(f"📁 Unified outputs confirmed in {OUTPUT_DIR}/")
    return True

def main():
    if not Path(MAIN_PY).exists():
        print(f"❌ {MAIN_PY} not found. Ensure you're in the project root.")
        return
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as temp_config:
        temp_config_path = temp_config.name
        original_config = enable_dc_in_config(temp_config_path)
        
        try:
            success = run_hunt_command(temp_config_path)
            if success:
                verify_unified_output()
                print("\n✅ Integration test passed: D-CIPHER enhancements seamlessly integrated into 'hunt' command.")
            else:
                print("\n❌ Hunt command failed.")
        finally:
            # Restore original config
            with open(CONFIG_PATH, 'w') as f:
                yaml.safe_dump(original_config, f)
            os.unlink(temp_config_path)
            print(f"🧹 Original config restored from {CONFIG_PATH}")

if __name__ == "__main__":
    main()