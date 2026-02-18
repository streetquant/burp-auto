# Glossary

-   **ABBH (AI Bug Bounty Hunter)**: The name of the project. A next-generation, AI-powered web application security testing framework.

-   **Agent (Autonomous Agent)**: A specialized, semi-autonomous component designed to perform a specific task within the security testing workflow (e.g., `SQLiAgent`, `IntelligentCrawlerAgent`).

-   **Attack Surface**: The complete set of points (endpoints, parameters, services) where an unauthorized user can try to enter data to or extract data from an environment.

-   **Central Reasoning Engine**: The "brain" of the system, powered by a Large Language Model (LLM), responsible for high-level strategy, hypothesis generation, and decision-making.

-   **Constraint Solving**: A technique used by the FANDANGO fuzzer to generate inputs that satisfy specific semantic conditions, not just syntactic rules.

-   **DRL (Deep Reinforcement Learning)**: A type of machine learning used in the fuzzing engine where an agent learns to perform actions (generate fuzzing inputs) in an environment to maximize a cumulative reward (finding interesting code paths).

-   **FANDANGO**: The integrated, grammar-based fuzzing engine used by ABBH to generate sophisticated and valid test cases.

-   **Finding**: A potential vulnerability discovered by the system.

-   **Fitness Function**: In the context of evolutionary fuzzing, a function that evaluates how "good" a given input is at achieving a goal, such as triggering new code coverage or causing a slow response.

-   **Fuzzing (Fuzz Testing)**: An automated software testing technique that involves providing invalid, unexpected, or random data as inputs to a computer program.

-   **GAN (Generative Adversarial Network)**: A class of machine learning frameworks used by the payload generator, where two neural networks (the "generator" and the "discriminator") contest with each other to produce new, synthetic data.

-   **Grammar-Based Fuzzing**: An advanced fuzzing technique that uses a formal grammar of the target's input language to generate test cases that are syntactically correct.

-   **Hypothesis**: An educated guess about a potential vulnerability, formed by the Central Reasoning Engine based on reconnaissance data.

-   **IDOR (Insecure Direct Object Reference)**: A type of access control vulnerability where an application uses user-supplied input to access objects directly.

-   **Knowledge Graph**: A dynamic, real-time database that stores the system's understanding of the target application, including its endpoints, technologies, and their relationships.

-   **LLM (Large Language Model)**: A large, general-purpose language model, such as Google's Gemini, that can be adapted for a wide variety of tasks. It powers the Central Reasoning Engine.

-   **LSTM (Long Short-Term Memory)**: A type of recurrent neural network (RNN) architecture used in the GAN-based payload generator, well-suited to learning from sequences of data.

-   **Neural Fuzzing**: The application of neural networks and other machine learning techniques to improve the efficiency and effectiveness of fuzz testing.

-   **Pipeline Orchestrator**: The component that manages the end-to-end security testing workflow, translating high-level strategies from the Central Reasoning Engine into concrete steps for the agents.

-   **Unified Hunter**: The core design philosophy of ABBH, referring to a single, cohesive workflow that intelligently orchestrates all phases of bug hunting, creating a powerful feedback loop between reconnaissance, testing, and analysis.

-   **XSS (Cross-Site Scripting)**: A type of security vulnerability typically found in web applications, which enables attackers to inject client-side scripts into web pages viewed by other users.