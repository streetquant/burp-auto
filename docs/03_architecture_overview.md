# Architecture Overview

This document provides a high-level overview of the ABBH (AI Bug Bounty Hunter) architecture, designed for comprehensive and intelligent security testing.

## Core Philosophy: The Unified Hunter

The central architectural theme is the **"Unified Hunter,"** a single, cohesive workflow that intelligently orchestrates all phases of the bug hunting process. This eliminates the need for separate, disjointed modes and ensures that insights from one phase are seamlessly passed to the next, creating a powerful feedback loop that improves the effectiveness of the entire system.

The architecture is built on a modular, scalable, and extensible foundation, allowing for the integration of new technologies and techniques as they emerge.

## High-Level Architecture Diagram

The following diagram illustrates the major components and their interactions within the ABBH framework.

*(A more detailed logic map can be found in `logic_map.png`)*

```
+-------------------------------------------------+
|               Unified Hunter Interface          |
|                  (CLI / API)                    |
+------------------------+------------------------+
                         |
           +-------------v-------------+
           |  Central Reasoning Engine |
           |        (Gemini LLM)       |
           +-------------+-------------+
                         |
           +-------------v-------------+
           |  Pipeline Orchestrator    |
           +-------------+-------------+
                         |
+------------------------+------------------------+
|                        |                        |
v                        v                        v
+------------+      +------------+      +------------+
| Reconnaissance |      |  Testing   |      | Reporting  |
| Agents     |      | Agents     |      | Agents     |
+------------+      +------------+      +------------+
| - Crawler  |      | - Fuzzer   |      | - Evidence |
| - Mapper   |      | - Scanner  |      | - Notifier |
| - Profiler |      | - Exploiter|      |            |
+------------+      +------------+      +------------+
```

## Key Architectural Components

### 1. Central Reasoning Engine
-   **Description**: The "brain" of the system, powered by the Gemini Large Language Model (LLM). It is responsible for high-level strategic decision-making, hypothesis generation, and coordinating the overall testing process.
-   **Responsibilities**:
    -   Analyzing reconnaissance data to understand the target application.
    -   Forming hypotheses about potential vulnerabilities.
    -   Selecting the appropriate testing agents for a given task.
    -   Refining testing strategies based on incoming results.

### 2. Pipeline Orchestrator
-   **Description**: A sophisticated state machine that manages the end-to-end security testing workflow. It translates the high-level strategies from the Central Reasoning Engine into concrete, actionable steps.
-   **Responsibilities**:
    -   Managing the lifecycle of different testing phases (recon, testing, reporting).
    -   Dispatching tasks to the appropriate agents.
    -   Aggregating results and feeding them back to the Central Reasoning Engine.
    -   Ensuring a seamless flow of information between components.

### 3. Autonomous Agents
-   **Description**: A collection of specialized agents, each designed to perform a specific task within the security testing workflow. These agents operate semi-autonomously, guided by the Pipeline Orchestrator.
-   **Agent Categories**:
    -   **Reconnaissance Agents**: Discover and map the application's attack surface (e.g., `IntelligentCrawlerAgent`, `AttackSurfaceMapperAgent`).
    -   **Testing Agents**: Actively probe for vulnerabilities (e.g., `NeuralFuzzerAgent`, `SQLiAgent`, `XSSAgent`).
    -   **Exploitation Agents**: Attempt to validate and exploit discovered vulnerabilities (e.g., `ExploitEngineAgent`).
    -   **Support Agents**: Perform auxiliary tasks like evidence collection, reporting, and monitoring (e.g., `EvidenceCollectorAgent`, `ReportingAgent`).

### 4. Application Context Engine (ACE)
-   **Description**: The Application Context Engine (ACE) is a critical component that builds and maintains a comprehensive understanding of the target application's structure, behavior, and business logic. It creates lightweight application graphs and extracts features from HTTP interactions to provide deeper context to other components.
-   **Responsibilities**:
    -   Building application graphs that represent the structure and relationships within the target application
    -   Extracting features from HTTP requests and responses for deeper analysis
    -   Maintaining navigation state and session information across requests
    -   Tracking authentication flows and identifying potential authorization issues
    -   Inferring business logic patterns to identify high-value testing targets
    -   Providing context to agents for more targeted and effective testing
    -   Managing conversation history for multi-agent coordination

### 5. Knowledge Graph
-   **Description**: A dynamic, real-time representation of the target application and the system's understanding of it. It stores information about endpoints, parameters, technologies, potential vulnerabilities, and their relationships.
-   **Responsibilities**:
    -   Providing a centralized repository of contextual information for all agents.
    -   Enabling advanced analysis, such as identifying critical paths and attack vectors.
    -   Persisting state between scans, allowing for continuous learning.

### 6. Evidence and Reporting System
-   **Description**: A secure and robust system for collecting, storing, and presenting evidence of vulnerabilities.
-   **Responsibilities**:
    -   Capturing detailed information for each potential finding, including HTTP requests/responses, screenshots, and logs.
    -   Ensuring the integrity of evidence through a chain of custody.
    -   Generating comprehensive, human-readable reports in various formats.

## Data Flow and Interaction

1.  The user initiates a hunt via the **Unified Hunter Interface**.
2.  The **Central Reasoning Engine** analyzes the target and creates an initial testing plan.
3.  The **Pipeline Orchestrator** executes the plan, starting with reconnaissance agents.
4.  Reconnaissance agents populate the **Knowledge Graph** with information about the target.
5.  The Central Reasoning Engine uses this information to form hypotheses and directs the Orchestrator to deploy testing agents.
6.  Testing agents probe for vulnerabilities, sending their results back to the Orchestrator and updating the Knowledge Graph.
7.  The **Evidence Collector** captures detailed proof for any potential findings.
8.  This cycle continues, with the Central Reasoning Engine refining its strategy based on real-time feedback.
9.  Once the testing is complete, the **Reporting Agent** generates a final report summarizing the findings.