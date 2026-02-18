# Extensibility and Integration

ABBH is designed to be a flexible and extensible framework. Its modular architecture makes it easy to add new capabilities, create custom agents, and integrate the system into a wider security ecosystem.

## Creating a New Agent

The autonomous agent framework is the primary mechanism for extending the testing capabilities of ABBH. Creating a new agent is a straightforward process.

### Steps to Create a New Agent:

1.  **Define the Agent Class**:
    -   Create a new Python file in the `abbh/agents/` directory (or a suitable subdirectory).
    -   Define a new class that inherits from the base `Agent` class (`from abbh.agents.base import Agent`).

2.  **Implement the `run` Method**:
    -   The core logic of your agent goes into the `run` method. This is an asynchronous method that receives a `target` and a `context` object.
    -   The `run` method should perform the specific testing task of the agent and return a list of `Finding` objects.

3.  **Register the Agent**:
    -   To make the system aware of your new agent, you need to register it in the agent registry, which is typically located in `abbh/agents/__init__.py`.

### Example: A Simple Header-Checking Agent

Let's create a simple agent that checks for the presence of the `X-Frame-Options` security header.

**1. Create the file `abbh/agents/custom/header_checker_agent.py`:**

```python
from abbh.agents.base import Agent, Finding
from abbh.utils.http import send_request

class HeaderCheckerAgent(Agent):
    """
    An agent that checks for the presence of the X-Frame-Options header.
    """
    async def run(self, target: str, context: dict) -> list[Finding]:
        findings = []
        
        # Send a GET request to the target URL
        response = await send_request('GET', target)
        
        # Check if the header is missing
        if 'X-Frame-Options' not in response.headers:
            finding = Finding(
                vulnerability_name="Missing X-Frame-Options Header",
                description="The application is missing the X-Frame-Options header, which makes it vulnerable to Clickjacking attacks.",
                location=target,
                severity="Medium",
                evidence=f"Headers: {response.headers}"
            )
            findings.append(finding)
            
        return findings
```

**2. Register the agent in `abbh/agents/__init__.py`:**

```python
# ... other agent imports
from .custom.header_checker_agent import HeaderCheckerAgent

# Add the new agent to the registry
AGENT_REGISTRY = {
    # ... other agents
    "HeaderCheckerAgent": HeaderCheckerAgent,
}
```

Now, the `HeaderCheckerAgent` can be invoked by the Central Reasoning Engine just like any other built-in agent.

## CI/CD Integration

Integrating automated security testing into your CI/CD pipeline is a critical practice for DevSecOps. ABBH can be easily integrated into pipelines (like Jenkins, GitLab CI, or GitHub Actions) to provide security feedback on every build.

### Key Integration Points:

-   **Triggering Scans**: Use the ABBH CLI to trigger a scan as a build step in your pipeline. You can target the staging environment where the latest code has been deployed.
-   **Failing the Build**: The CLI can be configured to exit with a non-zero status code if vulnerabilities of a certain severity (e.g., "High" or "Critical") are found. This can automatically fail the build, preventing vulnerable code from being promoted to production.
-   **Machine-Readable Reports**: Use the JSON report format (`--report-formats json`) to programmatically parse the scan results within your pipeline.

### Example: GitHub Actions Workflow

This example workflow runs an ABBH scan whenever code is pushed to the `main` branch.

```yaml
name: ABBH Security Scan

on:
  push:
    branches: [ main ]

jobs:
  security-scan:
    runs-on: ubuntu-latest
    steps:
    - name: Checkout code
      uses: actions/checkout@v2

    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'

    - name: Install ABBH dependencies
      run: |
        pip install -r requirements.txt
        pip install -r requirements-ai.txt

    - name: Run ABBH Scan
      run: |
        python main.py hunt ${{ secrets.STAGING_URL }} --report-formats json --fail-on-severity High
      env:
        GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}

    - name: Upload results
      uses: actions/upload-artifact@v2
      with:
        name: abbh-scan-results
        path: output/
```

## SIEM and Alerting Integration

### Distributed Coordination System

ABBH includes a distributed coordination system that enables scaling security testing across multiple nodes. This system allows for:

- **Task Distribution**: Distributing security testing tasks across multiple worker nodes to increase throughput
- **Node Management**: Registering, monitoring, and managing worker nodes in a distributed environment
- **Load Balancing**: Automatically balancing the workload across available nodes based on their capabilities
- **Result Aggregation**: Collecting and aggregating results from all distributed nodes
- **Fault Tolerance**: Handling node failures and reassigning tasks to ensure continuous operation

The distributed coordination system uses Redis as a message broker and includes features like heartbeat monitoring, task prioritization, and result correlation.

### Configuration for Distributed Operation

To enable distributed operation, configure the coordination settings in your configuration file:

```yaml
coordination:
  enabled: true
  redis_url: "redis://localhost:6379/0"
  max_concurrent_agents: 10
  heartbeat_interval: 30
```

Worker nodes can be registered with the coordinator to participate in distributed testing operations.

You can integrate ABBH's findings with your Security Information and Event Management (SIEM) system for centralized monitoring and alerting.

-   **Webhook System**: ABBH includes a webhook system that can send real-time notifications for critical events, such as the discovery of a new vulnerability. You can configure it to send a POST request with the finding details to a URL provided by your SIEM or alerting tool (e.g., Splunk, Slack, PagerDuty).
-   **Log Parsing**: Configure your log forwarder (e.g., Filebeat, Splunk Universal Forwarder) to monitor the `findings.jsonl` file. New findings can then be ingested directly into your SIEM, where you can create custom dashboards and alerts.