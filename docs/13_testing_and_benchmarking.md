# Testing and Benchmarking

To ensure the reliability, accuracy, and performance of ABBH, the project includes a comprehensive suite of unit tests, integration tests, and performance benchmarks.

## Unit and Integration Testing

The test suite is located in the `tests/` directory and uses the `pytest` framework.

### Running the Tests

To run the full test suite, use the following command from the root of the project:

```bash
pytest
```

### Test Categories

-   **`tests/unit/`**: These tests focus on individual components in isolation. For example, a unit test might verify that a specific payload generation function produces the correct output for a given input, without making any network requests.

-   **`tests/integration/`**: These tests verify that different components of the system work correctly together. For example, an integration test might run a miniature scan against a local test server to ensure that the crawler, the LLM, and the SQLi agent can collaborate to find a vulnerability.

-   **`tests/enhanced/`**: This directory contains tests for the most advanced features, such as the neural fuzzing engine, the dynamic collaboration model, and the advanced agent behaviors.

### Key Integration Tests

-   **`test_comprehensive_integration.py`**: Runs an end-to-end test of the entire "Unified Hunter" workflow against a vulnerable test application.
-   **`test_ml_fuzzing_complete_workflow.py`**: Specifically tests the integration of the ML-enhanced fuzzing components, ensuring the ML models are loaded and used correctly.
-   **`test_crawler_standalone.py`**: Tests the intelligent crawler's ability to handle complex, modern web applications.

## Performance Benchmarking

Performance is critical for a security scanning tool. The ABBH project includes a benchmarking suite to track and improve the system's speed and efficiency.

### Running the Benchmarks

The benchmarking suite can be run using the `run-benchmark` CLI command.

```bash
python main.py run-benchmark [--suite <suite_name>]
```

### Benchmark Suites

-   **`web_security`**: This is the primary suite. It runs ABBH against a set of well-known vulnerable web applications (like DVWA and Juice Shop) and measures:
    -   **Time to find first vulnerability**: How quickly the system can identify the first critical issue.
    -   **Total vulnerabilities found**: The percentage of known vulnerabilities that the system successfully identifies.
    -   **False positive rate**: The number of non-existent vulnerabilities that are incorrectly reported.
    -   **Requests per second**: The overall throughput of the scanner.

-   **`ml_performance`**: This suite specifically benchmarks the performance of the machine learning components. It measures:
    -   **Payload generation speed**: How many unique payloads the LSTM-GAN can generate per second.
    -   **Fuzzing throughput**: The number of fuzzing iterations per second the DRL engine can achieve.

-   **`crawler_performance`**: This suite measures the performance of the intelligent crawler on a set of complex, JavaScript-heavy websites. It tracks:
    -   **Pages crawled per minute**.
    -   **Memory usage over time**.

### Reviewing Benchmark Results

The results of each benchmark run are saved as a JSON file in the `output/benchmark_results/` directory. These results can be tracked over time to identify performance regressions or to validate the impact of new optimizations.

By maintaining a rigorous testing and benchmarking culture, the ABBH project ensures that it is not only powerful and intelligent but also stable, reliable, and efficient.