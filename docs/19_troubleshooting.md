# Troubleshooting

This guide provides solutions to common problems you might encounter while using ABBH.

## Installation Issues

**Problem: `pip install` fails with errors related to a specific package.**

-   **Solution 1: Update `pip` and `setuptools`**. Outdated versions can cause issues with dependency resolution.
    ```bash
    pip install --upgrade pip setuptools
    ```
-   **Solution 2: Missing System Dependencies**. Some Python packages rely on system-level libraries. Check the error message for clues (e.g., `libxml2-dev`, `python3-dev`). On Debian/Ubuntu, you can install them with `sudo apt-get install <package-name>`.
-   **Solution 3: Use a Virtual Environment**. To avoid conflicts with system-wide packages, always install ABBH inside a Python virtual environment.

**Problem: `playwright install` fails.**

-   **Solution**: This command downloads browser binaries. A failure is often due to network issues or firewalls. Try running it again. If it persists, you may need to configure a proxy for Playwright.

## Running Scans

**Problem: The scan fails immediately with an error about the Gemini API key.**

-   **Solution**:
    1.  Ensure you have a valid Gemini API key.
    2.  Make sure you have created a `.env` file in the root of the project (`cp .env.example .env`).
    3.  Verify that your API key is correctly entered in the `.env` file under the `GEMINI_API_KEY` variable.

**Problem: The crawler doesn't find any pages or only finds the homepage.**

-   **Solution 1: Modern JavaScript Application**. The target may be a Single-Page Application (SPA) that loads content dynamically. Ensure the headless browser is enabled in your configuration so that JavaScript is rendered.
-   **Solution 2: Authentication Required**. The rest of the site may require authentication. Provide session cookies or tokens in your configuration file to allow the crawler to perform an authenticated scan.
-   **Solution 3: Aggressive Rate Limiting**. The target server might be rate-limiting or blocking your IP address. Try using a "stealthy" configuration with a lower request rate (`scanner.rate_limit`).

**Problem: The scan is very slow.**

-   **Solution 1: Increase Parallel Agents**. If your machine has sufficient resources, you can increase the number of parallel agents using the `--parallel-agents` flag.
    ```bash
    python main.py hunt <target> --parallel-agents 4
    ```
-   **Solution 2: Network Latency**. The slowness may be due to a high-latency connection to the target server. There is little that can be done in this case, but focusing the scan on specific paths can help reduce the overall time.
-   **Solution 3: Underpowered Machine**. The AI and ML features of ABBH can be resource-intensive. Running on a machine with more CPU cores and RAM will significantly improve performance.

**Problem: The scan crashes with an `OutOfMemoryError`.**

-   **Solution**: This can happen when scanning very large websites.
    1.  **Reduce `max_pages`**: Limit the number of pages the crawler will explore in your configuration file.
    2.  **Run on a machine with more RAM**.
    3.  **Disable in-memory database**: If you are not using the `--no-db` flag, the Knowledge Graph is stored in a database on disk, which uses less RAM than the in-memory alternative.

## Interpreting Results

**Problem: A vulnerability was reported, but I think it's a false positive.**

-   **Solution**:
    1.  **Review the Evidence**: Carefully examine the HTTP request and response in the finding's evidence.
    2.  **Attempt Manual Reproduction**: Follow the reproduction steps provided in the report to see if you can trigger the vulnerability manually.
    3.  **Report the Issue**: If you are confident it is a false positive, please open an issue on our GitHub repository, providing the details of the finding. This helps us improve the accuracy of our detection agents.

**Problem: I know a vulnerability exists, but ABBH didn't find it.** (A false negative)

-   **Solution**:
    1.  **Check Scan Configuration**: Was the scan comprehensive enough? Did the crawler reach the part of the application where the vulnerability exists? Was an authenticated scan required?
    2.  **Review Agent Configuration**: Is the agent responsible for that vulnerability class enabled?
    3.  **Contribute a Test Case**: This is the most valuable outcome. If you can, contribute a test case to our benchmark suite that demonstrates the missed vulnerability. This allows us to improve the tool and ensure it is found in the future.