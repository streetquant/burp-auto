# CLI Reference

The primary way to interact with ABBH is through its command-line interface (CLI), accessed via `main.py`. The CLI is built using Python's `argparse` and provides a set of commands and options to control the security testing process.

## Main Command: `hunt`

The `hunt` command is the main entry point for running a complete, autonomous security assessment.

### Usage

```bash
python main.py hunt <target_url> [options]
```

### Arguments

-   **`<target_url>`** (Required): The root URL of the target application to be tested.

### Options

-   **`--config <config_name>`**:
    -   Specifies a custom YAML configuration file to use from the `configs/` directory (without the `.yaml` extension).
    -   Example: `--config stealthy_scan`

-   **`--parallel-agents <number>`**:
    -   Sets the number of tactical agents that can run concurrently.
    -   Overrides the `agents.parallel_agents` setting in the configuration file.
    -   Example: `--parallel-agents 4`

-   **`--aggressive-mode`**:
    -   A boolean flag that enables a more aggressive scanning profile. This may include more intrusive payloads and a higher request rate.
    -   **Use with caution and only on authorized targets.**

-   **`--force-allow-all`**:
    -   A boolean flag that bypasses many of the LLM's safety heuristics. This allows the AI to test potentially destructive paths (like logout functions) that it would normally avoid.
    -   **Use with extreme caution and only on non-production, authorized targets.**

-   **`--output-dir <directory>`**:
    -   Specifies a custom directory for storing scan outputs.
    -   Overrides the `storage.output_dir` setting in the configuration file.
    -   Example: `--output-dir /tmp/scan_results`

-   **`--resume-scan <scan_id>`**:
    -   Resumes a previously interrupted scan from its last known state. The `scan_id` corresponds to the output directory name.
    -   Example: `--resume-scan http_testphp_vulnweb_com_1678886400`

-   **`--no-db`**:
    -   A boolean flag that disables database logging. The Knowledge Graph will be stored in-memory only and will not persist between runs.

-   **`--report-formats <formats>`**:
    -   A comma-separated list of report formats to generate.
    -   Available formats: `html`, `pdf`, `json`, `xml`.
    -   Example: `--report-formats html,pdf`

## Utility Commands

In addition to the main `hunt` command, the CLI provides several utility commands for managing the system.

### `test-config`

Validates a configuration file to ensure it is well-formed and all required parameters are present.

#### Usage
```bash
python main.py test-config [--config <config_name>]
```

### `list-agents`

Lists all available autonomous agents and a brief description of their function.

#### Usage
```bash
python main.py list-agents
```

### `run-benchmark`

Executes the benchmarking suite to evaluate the system's performance against a set of standardized tests.

#### Usage
```bash
python main.py run-benchmark [--suite <suite_name>]
```
-   **`--suite`**: Specifies which benchmark suite to run (e.g., `web_security`, `ml_performance`).

## Examples

**1. Standard Hunt**
Run a standard security assessment on a target URL.
```bash
python main.py hunt http://testphp.vulnweb.com/
```

**2. Aggressive Hunt with Custom Config**
Run an aggressive scan using a custom configuration file and 4 parallel agents.
```bash
python main.py hunt http://testphp.vulnweb.com/ --config aggressive_profile --parallel-agents 4 --aggressive-mode
```

**3. Resuming a Scan**
Resume a scan that was previously stopped.
```bash
python main.py hunt http://testphp.vulnweb.com/ --resume-scan http_testphp_vulnweb_com_1678886400
```

**4. Generating Multiple Report Formats**
Run a scan and generate both HTML and PDF reports.
```bash
python main.py hunt http://testphp.vulnweb.com/ --report-formats html,pdf