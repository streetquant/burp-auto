# Use Case Examples

This section provides practical, real-world examples of how to use ABBH to tackle different security testing scenarios.

## Use Case 1: Comprehensive Black-Box Test of a Web Application

This is the most common use case. You have the URL of a web application and want to perform a comprehensive, automated security assessment.

**Goal**: Find as many vulnerabilities as possible in `http://testphp.vulnweb.com/`.

**Command**:
```bash
python main.py hunt http://testphp.vulnweb.com/ --parallel-agents 3 --report-formats html,json
```

**Workflow**:
1.  **Reconnaissance**: The `IntelligentCrawlerAgent` will map the entire application, and the `AttackSurfaceMapperAgent` will identify its technologies (PHP, MySQL, Apache).
2.  **Hypothesis**: The Central Reasoning Engine will analyze the attack surface and form hypotheses. It will notice parameters like `cat`, `id`, and `artist` and prioritize testing for SQL Injection. It will see the `search.php` and `guestbook.php` pages and prioritize testing for XSS.
3.  **Testing**: The Pipeline Orchestrator will dispatch the `SQLiAgent` and `XSSAgent` to test the prioritized targets. The `NeuralFuzzerAgent` may be used to fuzz file upload functionalities or other complex inputs.
4.  **Reporting**: Once the scan is complete, a detailed HTML report will be generated in `output/reports/`, and the raw findings will be available in `output/findings.jsonl`.

## Use Case 2: Aggressive, Authenticated Scan of a Staging Environment

You are a developer and want to run a fast, aggressive scan against your application in a staging environment before a production release. You have authentication credentials.

**Goal**: Quickly find critical vulnerabilities in a trusted, non-production environment.

**Configuration (`configs/staging_scan.yaml`)**:
```yaml
# configs/staging_scan.yaml
scanner:
  # Provide authentication cookies
  auth_cookies:
    - name: "session_id"
      value: "a1b2c3d4e5f6g7h8"
      domain: "staging.myapp.com"

agents:
  parallel_agents: 5 # Use more agents for a faster scan
```

**Command**:
```bash
python main.py hunt https://staging.myapp.com/ --config staging_scan --aggressive-mode --force-allow-all
```

**Workflow**:
1.  **Authenticated Crawl**: The crawler will use the provided session cookie to access parts of the application that are only available to logged-in users.
2.  **Aggressive Testing**:
    -   `--aggressive-mode`: The agents will use a more intrusive set of payloads.
    -   `--force-allow-all`: The LLM will not hold back from testing potentially destructive functions, such as "delete account" or "reset password", since this is a safe staging environment.
3.  **Fast Feedback**: With 5 parallel agents, the scan will complete much faster, providing rapid feedback to the development team.

## Use Case 3: Targeted API Security Testing

You want to focus specifically on the security of your new RESTful API.

**Goal**: Find vulnerabilities in the API located at `https://api.myapp.com/v2/`.

**Configuration (`configs/api_test.yaml`)**:
```yaml
# configs/api_test.yaml
scanner:
  # Tell the crawler to focus only on paths under /v2/
  allowed_paths:
    - "/v2/"
  # Provide an API key for authentication
  auth_headers:
    - name: "X-API-Key"
      value: "supersecretapikey"

# Focus on API-specific agents
enabled_agents:
  - "APISecurityTesterAgent"
  - "AuthBypassAgent"
  - "SQLiAgent"
```

**Command**:
```bash
python main.py hunt https://api.myapp.com/v2/ --config api_test
```

**Workflow**:
1.  **Focused Reconnaissance**: The crawler will ignore any frontend pages and focus exclusively on discovering endpoints under the `/v2/` path.
2.  **API-Specific Testing**: The `APISecurityTesterAgent` will be activated. This specialized agent knows how to test for common API vulnerabilities like mass assignment, broken object-level authorization, and excessive data exposure.
3.  **Authentication and Authorization Testing**: The `AuthBypassAgent` will work to ensure that one user cannot access or modify the data of another user by manipulating IDs in the API requests (testing for IDOR).

## Use Case 4: CI/CD Pipeline Integration

You want to automatically run a security scan every time a developer pushes code to the `develop` branch.

**Goal**: Fail the CI/CD build if any "Critical" vulnerabilities are found.

**CI/CD Script (e.g., in `.gitlab-ci.yml`)**:
```yaml
security_test:
  stage: test
  script:
    - |
      # Run the scan, and fail the job if any Critical vulns are found
      python main.py hunt $STAGING_URL --fail-on-severity Critical --report-formats json
  artifacts:
    paths:
      - output/
```

**Workflow**:
1.  **Automated Scan**: After the code is built and deployed to a staging environment, the CI/CD runner executes the ABBH command.
2.  **Build Failure**: The `--fail-on-severity Critical` flag tells the CLI to exit with a non-zero status code if any vulnerabilities marked as "Critical" are discovered. This automatically fails the pipeline job.
3.  **Review Results**: The developer is notified of the failed build. They can then download the artifacts (the `output/` directory) to review the `findings.jsonl` file and understand the vulnerability that caused the failure.