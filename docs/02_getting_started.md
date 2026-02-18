# Getting Started with ABBH

This guide will help you set up and start using ABBH for automated security testing.

## 1. Installation

### Prerequisites
- Python 3.8+
- `pip` package manager
- A virtual environment (recommended)
- Gemini API key (for AI features)
- Docker (for containerized deployment, optional)

### Setup Steps

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd burp-auto
    ```

2.  **Create a virtual environment:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate # On Windows: venv\Scripts\activate
    ```

3.  **Install dependencies:**
    ```bash
    # Upgrade pip
    pip install --upgrade pip

    # Install core dependencies
    pip install -r requirements.txt
    pip install -r requirements-ai.txt

    # Install browser automation dependencies
    pip install playwright
    playwright install
    ```

4.  **Set up environment variables:**
    ```bash
    # Copy environment template
    cp .env.example .env

    # Edit .env and add your Gemini API key
    # GEMINI_API_KEY=your_api_key_here
    ```

5.  **Run the setup scripts:**
    ```bash
    python scripts/setup_ai_bug_hunter.py
    python scripts/setup_enhanced.py
    ```

## 2. Configuration

ABBH is configured using YAML files in the `configs/` directory. The main configuration file is `config/default.yaml`. You can create custom configurations for different scenarios.

Key configuration sections include:
- **LLM Settings**: Controls AI model selection and parameters.
- **Scanning Settings**: Controls crawling and scanning behavior.
- **ML Settings**: Controls neural fuzzing and ML-based testing.
- **Agent Settings**: Controls autonomous agent behavior.
- **Storage Settings**: Controls evidence storage and database settings.

For a detailed guide on configuration, see the [CONFIGURATION.md](CONFIGURATION.md) file.

## 3. Running Your First Scan

The primary way to use ABBH is through the `hunt` command, which orchestrates the entire autonomous testing process.

### Basic Autonomous Hunt

```bash
# Run a complete assessment with default settings
python main.py hunt http://testphp.vulnweb.com/
```

This command will:
1.  Perform reconnaissance to discover the application's attack surface.
2.  Use the Gemini LLM to form hypotheses about potential vulnerabilities.
3.  Execute targeted testing using specialized agents.
4.  Generate comprehensive reports with findings.

### Aggressive Scan (with caution)

For authorized testing, you can enable a more aggressive mode.

```bash
# Enable force-allow for faster testing (only on authorized targets!)
python main.py hunt http://testphp.vulnweb.com/ \
  --force-allow-all \
  --parallel-agents 3 \
  --aggressive-mode
```

### Programmatic Usage

You can also use ABBH programmatically in your own Python scripts.

```python
import asyncio
from abbh.integration.unified_integration import IntegratedBurpAuto

async def main():
    # Initialize the integrated system
    integrated_system = IntegratedBurpAuto()
    
    # Run comprehensive security scan
    target = "http://testphp.vulnweb.com/"
    results = await integrated_system.run_scan(target)
    
    # Print summary
    print(f"Scan completed with {results['summary']['total_findings']} findings")
    print(f"Duration: {results['summary']['duration_seconds']:.2f} seconds")

if __name__ == "__main__":
    asyncio.run(main())
```

## 4. Understanding the Output

After a scan, check the `output/` directory for the following artifacts:

-   `findings.jsonl`: A line-delimited JSON file containing all discovered vulnerabilities.
-   `interactions.jsonl`: A log of all HTTP interactions made during the scan.
-   `entry_catalog.json`: A map of the discovered attack surface.
-   `aggregate_status.json`: A summary of the scan status.
-   `screenshots/`: Visual evidence of certain vulnerabilities (e.g., XSS).
-   `reports/`: Generated reports in various formats (HTML, PDF, etc.).

## 5. Next Steps

-   **Review Findings**: Manually review the `findings.jsonl` file to validate the discovered vulnerabilities.
-   **Explore Documentation**: Read through the `docs/` directory to understand the architecture, advanced features, and other components.
-   **Customize Scans**: Create custom YAML configuration files to tailor the scanning process to your specific needs.
-   **Contribute**: We welcome contributions! See the main `README.md` for guidelines.