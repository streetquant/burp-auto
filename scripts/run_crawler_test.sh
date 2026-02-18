#!/bin/bash
# Test runner for ABBH Crawler Integration Tests
# Runs in the local virtual environment

set -e

# Activate virtual environment
source .venv/bin/activate

# Ensure output directory exists
mkdir -p test_output

# Run the integration test
echo "==================================="
echo "Running ABBH Crawler Integration Test"
echo "Target: http://testphp.vulnweb.com/"
echo "==================================="
echo ""

# Check if Gemini API key is set
if [ -z "$GEMINI_API_KEY" ]; then
    echo "WARNING: GEMINI_API_KEY not set. Some LLM features may not work."
    echo "Set with: export GEMINI_API_KEY=your_key_here"
    echo ""
fi

# Run pytest with verbose output
pytest tests/integration/test_complete_crawler.py -v -s --tb=short

echo ""
echo "==================================="
echo "Test Complete!"
echo "Check test_output/ for results"
echo "==================================="
