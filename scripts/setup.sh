#!/bin/bash
# ABBH Local Setup Script (Bash wrapper)
# Activates venv, installs optional deps, runs Python preload script.
# Idempotent and local-only.
# Usage: ./scripts/setup.sh

set -e  # Exit on error

echo "ABBH Local Setup (Bash): Activating environment and preloading..."

# Ensure .venv exists
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate venv
source .venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install core requirements (if not done)
if [ -f "requirements.txt" ]; then
    echo "Installing core dependencies..."
    pip install -r requirements.txt
fi

# Install optional requirements
if [ -f "requirements-optional.txt" ]; then
    echo "Installing optional dependencies..."
    pip install -r requirements-optional.txt
fi

# Run Python preload script
if [ -f "scripts/setup_local.py" ]; then
    echo "Running Python preload steps..."
    python scripts/setup_local.py
else
    echo "Warning: scripts/setup_local.py not found. Skipping preloads."
fi

# Ethical note
echo ""
echo "ℹ️  Ethical Note: Use only on authorized targets (e.g., http://testphp.vulnweb.com/)."
echo "   Ensure compliance with bug bounty rules. Aggressive mode: Check config/default.yaml."

echo ""
echo "✅ Bash setup complete. Venv activated."
echo "Deactivate with: deactivate"
echo "Next: Run 'python main.py hunt http://testphp.vulnweb.com/' from activated venv."