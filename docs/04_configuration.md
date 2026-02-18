# Configuration Guide

ABBH is highly configurable, allowing you to tailor its behavior for different targets and testing scenarios. Configuration is managed through YAML files located in the `configs/` directory.

## Configuration Layers

The system uses a layered configuration approach:
1.  **`config/default.yaml`**: The base configuration file containing default settings for all parameters.
2.  **Custom Configuration Files**: You can create your own YAML files (e.g., `my_config.yaml`) to override specific settings from the default configuration.
3.  **Command-Line Arguments**: Many configuration parameters can be overridden at runtime using command-line flags.

When the application starts, it merges these layers, with command-line arguments taking the highest precedence.

## Main Configuration File (`config/default.yaml`)

This file is the central point for configuring the entire system. Below is a breakdown of the key sections.

### `llm` Section

This section configures the Large Language Model (LLM) used by the Central Reasoning Engine.

```yaml
llm:
  provider: "gemini"
  model: "gemini-1.5-pro-latest"
  temperature: 0.7
  max_output_tokens: 4096
  # Controls the "aggressiveness" of the AI's hypotheses
  force_allow:
    # If true, allows the LLM to test endpoints that might otherwise be blocked
    enabled: false
    # A list of specific checks to bypass (e.g., "is_logout_path")
    toggles: []
```

-   `provider`: The LLM provider (currently supports "gemini").
-   `model`: The specific model to use.
-   `temperature`: Controls the creativity of the LLM's responses (0.0 for deterministic, >1.0 for highly creative).
-   `max_output_tokens`: The maximum number of tokens the LLM can generate in a single response.
-   `force_allow`: Settings to bypass certain safety checks, useful for authorized and aggressive scanning.

### `scanner` Section

This section controls the behavior of the web crawler and scanner.

```yaml
scanner:
  # Maximum depth for the crawler
  max_depth: 5
  # Maximum number of pages to crawl
  max_pages: 100
  # User-Agent string to use for requests
  user_agent: "ABBH/1.0"
  # List of file extensions to ignore during crawling
  exclude_extensions:
    - ".css"
    - ".js"
    - ".png"
    - ".jpg"
  # Rate limiting for requests (requests per second)
  rate_limit: 10
```

### `ml` Section

This section configures the machine learning components, particularly the Neural Fuzzing engine.

```yaml
ml:
  neural_fuzzing:
    enabled: true
    # Number of fuzzing iterations per parameter
    iterations: 1000
    # The ML model to use for generating fuzzing inputs
    model: "lstm_gan" # Can be "lstm_gan" or "drl"
  anomaly_detection:
    enabled: true
    # The sensitivity threshold for detecting anomalies
    threshold: 0.95
```

### `agents` Section

This section allows for fine-tuning the behavior of the autonomous agents.

```yaml
agents:
  # The number of tactical agents that can run in parallel
  parallel_agents: 2
  # Per-agent configuration overrides
  agent_configs:
    SQLiAgent:
      # Use a more aggressive set of payloads for the SQLi agent
      payload_set: "aggressive"
    XSSAgent:
      # Enable headless browser validation for all potential XSS findings
      use_browser: true
```

### `storage` Section

This section defines where and how the system stores its data.

```yaml
storage:
  # The main directory for all scan outputs
  output_dir: "output/"
  # Database connection string for storing persistent data (e.g., Knowledge Graph)
  database_uri: "sqlite:///abbh_data.db"
  evidence:
    # The directory to store evidence files (screenshots, logs, etc.)
    store_path: "output/evidence/"
    # Whether to encrypt sensitive evidence
    encrypt: false
```

## Creating Custom Configurations

To create a custom configuration, simply create a new YAML file in the `configs/` directory and specify only the parameters you want to override.

**Example: `configs/stealthy_scan.yaml`**

```yaml
# A configuration for a slow, stealthy scan
scanner:
  user_agent: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
  rate_limit: 1 # 1 request per second

llm:
  temperature: 0.2 # Be less creative and more deterministic
```

## Using Custom Configurations

You can specify a custom configuration file using the `--config` command-line argument.

```bash
# Run a hunt using the stealthy_scan configuration
python main.py hunt http://testphp.vulnweb.com/ --config stealthy_scan
```

The system will load `default.yaml` first, and then merge the settings from `stealthy_scan.yaml` on top of it.

## Advanced Configuration Options

ABBH includes many advanced configuration options for fine-tuning the security testing process:

### Neural Fuzzing Configuration
```yaml
neural_fuzzing:
  enabled: true
  gradient_guided:
    enabled: true
    learning_rate: 0.01
    mutation_intensity: 0.35
  lstm_gan_payloads:
    enabled: true
    generator_layers: 3
    discriminator_layers: 2
    lstm_hidden_size: 128
  seq2seq_protocol:
    enabled: true
    encoder_layers: 3
    decoder_layers: 3
    hidden_dim: 128
  char_rnn:
    enabled: true
    lstm_layers: 3
    char_embedding_dim: 128
  pcsg:
    enabled: true
    max_context_depth: 10
  thompson_sampling:
    enabled: true
    alpha: 1.0
    beta: 1.0
  parallel_fuzzing:
    max_workers: 4
```

### Distributed Coordination Configuration
```yaml
coordination:
  enabled: true
  redis_url: "redis://localhost:6379/0"
  max_concurrent_agents: 10
  heartbeat_interval: 30
  task_timeout: 300
```

### Evidence Collection Configuration
```yaml
evidence_collection:
  enabled: true
  chain_of_custody: true
  cryptographic_hashing: true
  hash_algorithm: "sha256"
  evidence_types:
    http: true
    screenshots: true
    videos: true
    network_captures: true
    memory_dumps: true
  encryption:
    enabled: true
    algorithm: "AES-256-GCM"
    key_rotation: true
```

### Application Context Engine (ACE) Configuration
```yaml
ace:
  enabled: true
  enable_history: true
  max_history_length: 25000
  summarization_threshold: 0.8
```

### Vulnerability Classification Configuration
```yaml
vulnerability_classification:
  enabled: true
  cnn_classifier:
    enabled: true
    input_channels: 256
    num_vulnerability_types: 50
  lstm_classifier:
    enabled: true
    hidden_size: 256
    num_layers: 3
    bidirectional: true
  ensemble:
    enabled: true
    voting_strategy: "weighted"
    weights:
      cnn: 0.4
      lstm: 0.3
      heuristic: 0.3
  severity_prediction:
    use_context: true
    historical_weight: 0.3
  exploitability:
    cvss_version: "3.1"
```

These advanced configuration options allow for fine-grained control over ABBH's behavior and capabilities.
```yaml
ace:
  enabled: true
  enable_history: true
  max_history_length: 25000
  summarization_threshold: 0.8
```

### Vulnerability Classification Configuration
```yaml
vulnerability_classification:
  enabled: true
  cnn_classifier:
    enabled: true
    input_channels: 256
    num_vulnerability_types: 50
  lstm_classifier:
    enabled: true
    hidden_size: 256
    num_layers: 3
    bidirectional: true
  ensemble:
    enabled: true
    voting_strategy: "weighted"
    weights:
      cnn: 0.4
      lstm: 0.3
      heuristic: 0.3
  severity_prediction:
    use_context: true
    historical_weight: 0.3
  exploitability:
    cvss_version: "3.1"
```

These advanced configuration options allow for fine-grained control over ABBH's behavior and capabilities.
python main.py hunt http://testphp.vulnweb.com/ --config stealthy_scan
```

The system will load `default.yaml` first, and then merge the settings from `stealthy_scan.yaml` on top of it.