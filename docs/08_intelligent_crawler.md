# Intelligent Crawler

The Intelligent Crawler is a core component of the reconnaissance phase in ABBH. Unlike traditional crawlers that exhaustively follow every link, the Intelligent Crawler uses a combination of heuristics and machine learning to efficiently map the application's attack surface and prioritize interesting areas for testing.

## Key Features

### 1. Technology-Aware Crawling
-   The crawler doesn't just see a web page; it understands the underlying technology. It identifies the web server (e.g., Nginx, Apache), backend language (e.g., PHP, Java, Node.js), and frontend framework (e.g., React, Angular).
-   This information is used to tailor the crawling strategy. For example, if it detects a WordPress site, it knows to specifically look for `wp-admin` and `wp-content` directories.

### 2. LLM-Powered Path Prioritization
-   The crawler works in conjunction with the Central Reasoning Engine (LLM) to prioritize its crawl path.
-   As the crawler discovers new links and endpoints, it sends them to the LLM, which provides a "priority score" based on how likely the path is to lead to a vulnerability.
-   For example, links containing keywords like `admin`, `debug`, `test`, `id`, `user`, or `file` will be assigned a higher priority and explored first.

### 3. Dynamic and Adaptive Crawling
-   The crawler adapts its behavior based on what it finds. If it discovers a directory that is returning a large number of 403 Forbidden errors, it will de-prioritize that path.
-   Conversely, if it finds a section of the site with many forms and input parameters, it will focus more of its resources there.

### 4. Handling Modern Web Applications
-   **JavaScript Rendering**: The crawler integrates a headless browser (Playwright) to render JavaScript-heavy applications. This allows it to discover links, buttons, and API endpoints that are only created after the initial page load, which is crucial for testing modern Single-Page Applications (SPAs).
-   **API Endpoint Discovery**: It is specifically designed to find and catalog API endpoints, including RESTful and GraphQL APIs. It does this by listening for `fetch` and `XMLHttpRequest` events in the browser and by parsing JavaScript files for API routes.

### 5. Session Management and Authentication
-   The crawler can be configured with authentication credentials (e.g., cookies, tokens) to perform an authenticated crawl.
-   It includes logic to detect when a session has expired and can automatically re-authenticate to continue the crawl, ensuring comprehensive coverage of user-only areas.

### 6. Resumable and Distributed Crawling
-   **Resumable**: Crawl state is continuously saved to the database. If a crawl is interrupted, it can be resumed from the exact point where it left off, saving significant time on large applications.
-   **Distributed**: The crawling workload can be distributed across multiple worker nodes, allowing for the rapid mapping of very large and complex websites.

## How It Works: The Crawling Loop

1.  **Seed URL**: The crawl begins with one or more seed URLs provided by the user.
2.  **Fetch and Render**: The crawler fetches the page. If it's a modern web app, it uses the headless browser to fully render the page and execute JavaScript.
3.  **Extract Links and Endpoints**: It extracts all `<a>` tags, form actions, and API endpoints discovered through network interception.
4.  **Prioritize with LLM**: The list of new URLs is sent to the Central Reasoning Engine, which returns a prioritized list.
5.  **Add to Queue**: The prioritized URLs are added to the crawl queue.
6.  **Update Knowledge Graph**: Information about the current page (technologies, parameters, etc.) is added to the central Knowledge Graph.
7.  **Repeat**: The crawler takes the highest-priority URL from the queue and repeats the process.

This intelligent, feedback-driven approach ensures that the most critical and potentially vulnerable parts of an application are tested first, maximizing the efficiency and effectiveness of the entire security assessment.