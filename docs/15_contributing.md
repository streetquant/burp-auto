# Contributing to ABBH

We welcome contributions from the community to help make ABBH an even more powerful and effective security tool. Whether you're a developer, a security researcher, or a documentation enthusiast, there are many ways to contribute.

## Ways to Contribute

-   **Reporting Bugs**: If you find a bug in the tool, please open an issue on our GitHub repository. Provide as much detail as possible, including the steps to reproduce the bug, the expected behavior, and the actual behavior.
-   **Suggesting Enhancements**: If you have an idea for a new feature or an improvement to an existing one, please open an issue to discuss it.
-   **Writing Code**: You can contribute by writing code to fix bugs, add new features, or create new agents.
-   **Improving Documentation**: If you find that the documentation is unclear, incomplete, or incorrect, you can submit a pull request to improve it.
-   **Submitting Test Cases**: If you have a web application or a code snippet that demonstrates a vulnerability that ABBH currently misses, you can contribute it as a new test case for our benchmark suite.

## Development Setup

To get started with developing for ABBH, you'll need to set up a development environment.

1.  **Fork and Clone the Repository**:
    ```bash
    git clone <your-fork-url>
    cd burp-auto
    ```

2.  **Install Development Dependencies**:
    -   In addition to the standard dependencies, you'll need to install the development-specific packages, which include tools like `pytest` for testing and `black` for code formatting.
    ```bash
    pip install -r requirements-dev.txt
    ```

3.  **Install Pre-Commit Hooks**:
    -   We use pre-commit hooks to automatically format code and run basic checks before you commit your code. This helps maintain a consistent code style across the project.
    ```bash
    pre-commit install
    ```

## Submitting a Pull Request

Once you have made your changes, you can submit them as a pull request.

1.  **Create a New Branch**:
    -   Create a new branch for your feature or bug fix. Use a descriptive name.
    ```bash
    git checkout -b feature/my-new-agent
    ```

2.  **Make Your Changes**:
    -   Write your code and any accompanying tests.
    -   Ensure that all existing tests still pass by running `pytest`.
    -   Make sure your code is formatted correctly (the pre-commit hooks should handle this automatically).

3.  **Push Your Changes and Open a Pull Request**:
    -   Push your branch to your forked repository.
    ```bash
    git push origin feature/my-new-agent
    ```
    -   Go to the original ABBH repository on GitHub and open a pull request. Provide a clear title and a detailed description of the changes you have made.

## Coding Style and Conventions

-   **Code Formatting**: We use `black` for code formatting and `isort` for sorting imports. The pre-commit hooks will enforce this automatically.
-   **Type Hinting**: All new code should include type hints. We use `mypy` to check for type correctness.
-   **Testing**: All new features should be accompanied by unit or integration tests that verify their correctness. All bug fixes should include a test that demonstrates the bug and proves that the fix works.
-   **Documentation**: If you are adding a new feature, be sure to update the relevant documentation in the `docs/` directory.

Thank you for your interest in contributing to ABBH!