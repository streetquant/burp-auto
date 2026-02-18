# API Reference

In addition to the CLI, ABBH exposes a programmatic API that allows you to integrate its capabilities directly into your own Python applications. This API provides fine-grained control over the scanning and analysis process.

The primary entry point for the API is the `IntegratedBurpAuto` class.

## The `IntegratedBurpAuto` Class

This class provides a unified interface to the entire ABBH system.

**Location**: `abbh.integration.unified_integration.IntegratedBurpAuto`

### `__init__(self, config_file='default.yaml')`

-   **Description**: Initializes the ABBH system.
-   **Parameters**:
    -   `config_file` (str): The name of the configuration file to load from the `configs/` directory.
-   **Example**:
    ```python
    from abbh.integration.unified_integration import IntegratedBurpAuto
    
    # Initialize with default configuration
    abbh_system = IntegratedBurpAuto()
    
    # Initialize with a custom configuration
    abbh_system_custom = IntegratedBurpAuto(config_file='stealthy_scan.yaml')
    ```

### `async run_scan(self, target_url: str) -> dict`

-   **Description**: Runs a full, comprehensive security scan on a given target URL. This method orchestrates the entire "Unified Hunter" workflow, from reconnaissance to reporting.
-   **Parameters**:
    -   `target_url` (str): The root URL of the target to scan.
-   **Returns**: A dictionary containing the scan results, including a summary and a list of all findings.
-   **Example**:
    ```python
    import asyncio

    async def main():
        abbh_system = IntegratedBurpAuto()
        target = "http://testphp.vulnweb.com/"
        results = await abbh_system.run_scan(target)
        
        print(f"Scan Summary: {results['summary']}")
        for finding in results['findings']:
            print(f"- {finding['vulnerability_name']} at {finding['location']}")

    asyncio.run(main())
    ```

### `async run_recon(self, target_url: str) -> dict`

-   **Description**: Runs only the reconnaissance phase of the scan. This is useful if you only want to map the attack surface of an application without performing active testing.
-   **Parameters**:
    -   `target_url` (str): The root URL of the target.
-   **Returns**: A dictionary representing the discovered attack surface (the Knowledge Graph).
-   **Example**:
    ```python
    async def main():
        abbh_system = IntegratedBurpAuto()
        target = "http://testphp.vulnweb.com/"
        attack_surface = await abbh_system.run_recon(target)
        
        print(f"Discovered {len(attack_surface['endpoints'])} endpoints.")
    
    asyncio.run(main())
    ```

### `async run_targeted_test(self, target_url: str, agent_name: str) -> list`

-   **Description**: Runs a single, specific testing agent against a target. This provides granular control for testing a particular vulnerability class.
-   **Parameters**:
    -   `target_url` (str): The specific URL or endpoint to test.
    -   `agent_name` (str): The name of the agent to run (e.g., "SQLiAgent", "XSSAgent").
-   **Returns**: A list of `Finding` objects discovered by the agent.
-   **Example**:
    ```python
    async def main():
        abbh_system = IntegratedBurpAuto()
        # Test only for SQL injection on a specific URL
        target_endpoint = "http://testphp.vulnweb.com/listproducts.php?cat=1"
        findings = await abbh_system.run_targeted_test(target_endpoint, "SQLiAgent")
        
        if findings:
            print(f"Found {len(findings)} SQLi vulnerabilities.")
        else:
            print("No SQLi vulnerabilities found.")
            
    asyncio.run(main())
    ```

## The `Finding` Data Class

When you interact with the API, vulnerabilities are represented as `Finding` objects.

**Location**: `abbh.agents.base.Finding`

### Attributes:
-   `vulnerability_name` (str): The name of the vulnerability.
-   `description` (str): A detailed description of the issue.
-   `location` (str): The URL or endpoint where the vulnerability was found.
-   `severity` (str): The severity level (e.g., "Critical", "High", "Medium", "Low").
-   `evidence` (str): The evidence supporting the finding (e.g., HTTP response).
-   `reproduction_steps` (str, optional): Steps to manually reproduce the issue.
-   `screenshot_path` (str, optional): The path to a screenshot of the exploit.

## Advanced API Classes and Methods

### AdvancedEvidenceCollector

The `AdvancedEvidenceCollector` class provides enhanced evidence collection capabilities:

**Location**: `abbh.evidence.advanced_evidence_collector.AdvancedEvidenceCollector`

- `collect_evidence(self, attack_vector: AttackVector, metadata: Optional[Dict[str, Any]] = None) -> str`
  - **Description**: Collects evidence for an attack vector with enhanced metadata and correlation.
  - **Parameters**:
    - `attack_vector`: The AttackVector object to collect evidence for
    - `metadata`: Additional metadata to store with the evidence
  - **Returns**: The ID of the collected evidence

- `batch_collect_evidence(self, attack_vectors: List[AttackVector], metadata: Optional[Dict[str, Any]] = None) -> List[str]`
  - **Description**: Collects evidence for multiple attack vectors in a batch.

- `get_evidence_summary(self) -> Dict[str, Any]`
  - **Description**: Gets a summary of collected evidence.

### CentralizedReasoningEngine

The `CentralizedReasoningEngine` class provides the core reasoning capabilities:

**Location**: `abbh.ai_bug_hunter.centralized_reasoning_engine.CentralizedReasoningEngine`

- `analyze_context(self, context: ReasoningContext) -> Dict[str, Any]`
  - **Description**: Analyzes all incoming data to build a comprehensive understanding of the target.

- `plan_attack_strategy(self, context: ReasoningContext) -> List[Dict[str, Any]]`
  - **Description**: Dynamically plans the attack strategy based on understanding of the target.

- `adapt_strategy_based_on_results(self, previous_results: List[Dict[str, Any]], current_context: ReasoningContext) -> Dict[str, Any]`
  - **Description**: Adapts the attack strategy based on results from previous attempts.

- `prioritize_hypotheses(self, hypotheses: List[LegacyVulnerabilityHypothesis], context: ReasoningContext) -> List[LegacyVulnerabilityHypothesis]`
  - **Description**: Uses LLM to prioritize hypotheses based on context and past results.

- `generate_learning_insights(self, all_data: Dict[str, Any]) -> Dict[str, Any]`
  - **Description**: Generates insights from all collected data for adaptive learning.

### Distributed Coordinator

The `DistributedCoordinator` class enables distributed scanning operations:

**Location**: `abbh.coordination.distributed_coordinator.DistributedCoordinator`

- `register_node(self, node_id: str, capabilities: Dict[str, Any])`
  - **Description**: Registers a worker node with the coordinator.

- `submit_task(self, task_type: str, data: Dict[str, Any], priority: int = 0) -> str`
  - **Description**: Submits a new task for distribution.

- `distribute_tasks(self, tasks: List[Dict[str, Any]]) -> Dict[str, Any]`
  - **Description**: Distributes tasks across registered nodes.

- `get_status(self) -> Dict[str, Any]`
  - **Description**: Gets the coordinator status including active nodes and pending tasks.
-   `screenshot_path` (str, optional): The path to a screenshot of the exploit.