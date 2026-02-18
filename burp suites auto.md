<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

# is the burp suites' code open source and present in github?

No, **Burp Suite is not open source**, and its source code is not available on GitHub. It is a proprietary commercial software product developed by **PortSwigger**.

While you may find repositories with "Burp Suite" in the title on GitHub, these are typically extensions, configuration files, or unauthorized "cracks," not the actual source code of the software engine.

### Licensing \& Source Code Availability

* **Closed Source:** Both the **Community Edition** (free) and **Professional Edition** (paid) are closed-source. You cannot view, modify, or redistribute the core code.[^1_1]
* **Proprietary License:** The software is protected by a proprietary license agreement that explicitly restricts reverse engineering or decompiling the code.[^1_2]
* **GitHub Presence:** PortSwigger has an official GitHub account, but it is used for:
    * **BApps (Extensions):** Many extensions available in the BApp Store are open source and hosted here.
    * **Extender API:** The interface allows you to write your own plugins (in Java, Python, or Ruby).[^1_3]
    * **Dastardly:** A lightweight web application scanner for CI/CD pipelines, which is free but also not fully open source in terms of the core engine.


### Important Warning Regarding GitHub Repositories

If you search for "Burp Suite" on GitHub, you will likely encounter third-party repositories offering "loaders," "keygens," or "cracked" versions of Burp Suite Professional.[^1_4][^1_5]

* **Security Risk:** Downloading these files is highly dangerous. They often contain **malware**, backdoors, or cryptominers disguised as security tools.
* **Illegality:** These repositories violate PortSwigger's software license agreement and copyright laws.


### Open Source Alternatives

If you require a tool that is genuinely open source (where you can audit and modify the code), the industry standard alternative is:

* **OWASP ZAP (Zed Attack Proxy):** This is the most comparable tool to Burp Suite that is fully free and open source. It is maintained by the community (and previously Checkmarx) and offers similar features like an intercepting proxy, active scanner, and fuzzer.[^1_6]
<span style="display:none">[^1_10][^1_11][^1_12][^1_13][^1_14][^1_15][^1_7][^1_8][^1_9]</span>

<div align="center">⁂</div>

[^1_1]: https://portswigger.net/support/burp-suite-software-faqs

[^1_2]: https://portswigger.net/burp/eula/community

[^1_3]: https://en.wikipedia.org/wiki/Burp_Suite

[^1_4]: https://github.com/denoyey/BurpsuitePro

[^1_5]: https://github.com/HackWithSumit/BurpSuiteProfessional-2024

[^1_6]: https://www.stackhawk.com/blog/top-5-burp-suite-alternatives/

[^1_7]: https://portswigger.net/burp/communitydownload

[^1_8]: https://www.reddit.com/r/bugbounty/comments/my3625/open_source_alternative_to_burpsuite/

[^1_9]: https://qodex.ai/blog/what-is-burp-suite-and-10-burp-suite-alternatives-and-competitors

[^1_10]: https://www.youtube.com/watch?v=ceFHdmFR_aQ

[^1_11]: https://www.kali.org/tools/burpsuite/

[^1_12]: https://github.com/NoobGajen/BurpSuite_pro

[^1_13]: https://www.e-spincorp.com/documentation/exploring-the-differences-between-burp-suite-free-and-paid-versions-a-comprehensive-analysis/

[^1_14]: https://portswigger.net/burp/documentation/desktop/getting-started/activating-burp-license

[^1_15]: https://www.reddit.com/r/Hacking_Tutorials/comments/1dfvywj/basics_series_burp_suite_vs_burp_suite_pro_which/


---

# what are all the different functionalities provided by the burp suite

Burp Suite offers a comprehensive suite of tools designed for web application security testing. These tools work together, allowing you to pass requests between them as your testing progresses. Below is a detailed breakdown of every functionality.[^2_1]

## Core Traffic Interception

### Proxy

The **Proxy** sits at the heart of Burp Suite's workflow. It acts as a man-in-the-middle between your browser and the target web application, letting you intercept, inspect, and modify raw HTTP/HTTPS and WebSocket traffic passing in both directions. You can also set up **match and replace rules** to automatically modify HTTP messages for both requests and responses.[^2_2][^2_1]

### Burp's Built-in Browser

Burp Suite ships with a preconfigured Chromium-based browser that works with all of Burp's functionality right out of the box. This eliminates the need to manually configure proxy settings or install certificates in an external browser.[^2_1]

## Reconnaissance \& Mapping

### Target (Site Map)

The **Target** tool automatically builds a hierarchical site map of the pages you visit within your defined scope. It contains detailed information about your target applications and lets you drive the testing process by managing what's in scope and discovering the application's attack surface.[^2_3][^2_1]

### Dashboard

The **Dashboard** tab is a central hub for monitoring and controlling all automated tasks in your project, such as vulnerability scans or live tasks. It gives you a real-time view of crawl and audit progress.[^2_1]

## Automated Scanning

### Scanner (Professional/Enterprise only)

The **Scanner** is an advanced web vulnerability scanner that can automatically crawl content and audit for numerous types of vulnerabilities. Key capabilities include:[^2_1]

- **Passive scanning:** Analyzes traffic as you browse and flags issues like information disclosure or insecure headers without sending additional requests.[^2_4]
- **Active scanning:** Sends crafted payloads to the application to detect vulnerabilities like SQL injection, XSS, and command injection.[^2_4]
- Scans JavaScript-heavy single-page applications (SPAs) using the built-in browser.[^2_2]
- Supports scanning **OpenAPI, GraphQL, and SOAP APIs** from definition files.[^2_2]
- Custom scan checks can be written using **BChecks**, a purpose-built scripting language.[^2_2]


## Manual Testing Tools

### Repeater

The **Repeater** lets you manually manipulate and resend individual HTTP requests, then analyze the server's response. It is commonly used to reproduce and confirm vulnerabilities — for example, modifying a parameter to test for XSS or SQL injection and immediately seeing the result. It also supports AI-powered prompts to investigate behavior or look for security issues.[^2_5][^2_4][^2_1]

### Intruder

The **Intruder** is a powerful tool for carrying out automated, customized attacks against web applications. You define payload positions in a request and supply wordlists or payload sets, then Burp iterates through them. Common use cases include:[^2_1]

- Brute-forcing login forms
- Fuzzing parameters for injection vulnerabilities
- Enumerating valid usernames, IDs, or directories
- Testing for rate-limiting bypass


### Sequencer

The **Sequencer** analyzes the quality of randomness in session tokens or other data items that are intended to be unpredictable. It applies statistical tests (e.g., FIPS tests, bit-level analysis) to determine whether tokens are sufficiently random or could be predicted by an attacker.[^2_1]

## Specialized Vulnerability Tools

### Collaborator (Professional only)

**Burp Collaborator** is a tool for identifying **out-of-band (OAST) vulnerabilities** — cases where a payload triggers the server to make an external interaction (DNS lookup, HTTP request, etc.) that wouldn't be visible in the normal response. You generate Collaborator payloads, inject them, and then poll the Collaborator server to check for any resulting interactions.[^2_6][^2_1]

### DOM Invader

**DOM Invader** is a browser-based tool for finding **DOM-based XSS vulnerabilities**. It simplifies the process of identifying dangerous DOM sinks and tracing how user-controllable sources flow into them within client-side JavaScript.[^2_1]

### Clickbandit

**Clickbandit** generates **clickjacking** proof-of-concept attacks. It records your interactions with a page and then produces an HTML page with an invisible iframe overlay to demonstrate the vulnerability.[^2_1]

### Infiltrator

**Infiltrator** detects whether Burp's input is passed to potentially unsafe APIs on the server side. It works by instrumenting the target application's code to identify dangerous data flows.[^2_1]

## Utility \& Productivity Tools

| Tool | Purpose |
| :-- | :-- |
| **Decoder** | Manually or automatically decode/encode data (Base64, URL encoding, hex, HTML entities, etc.) [^2_1] |
| **Comparer** | Perform a visual "diff" between two items of data, such as comparing HTTP responses to spot subtle differences [^2_1] |
| **Logger** | Record and analyze all HTTP traffic generated by Burp Suite [^2_1] |
| **Inspector** | Analyze and edit HTTP and WebSocket messages with structured breakdowns of parameters, headers, and cookies [^2_1] |
| **Message Editor** | View and edit HTTP requests and responses throughout all Burp tools, with automatic pretty-printing for JSON, XML, HTML, CSS, and JavaScript [^2_1][^2_2] |
| **Organizer** | Store and annotate interesting HTTP messages for later investigation [^2_1] |
| **Search** | Perform text searches across all captured traffic in Burp Suite [^2_1] |
| **Command Palette** | Quickly find and run Burp commands using keyboard shortcuts [^2_1] |
| **Engagement Tools** | Configure various engagement-related tasks like scheduling scans or generating reports [^2_1] |

## Extensibility

Burp Suite's extensibility is one of its most powerful aspects. The **BApp Store** hosts over 300 community-created extensions. You can also create custom extensions using the **Montoya API** in Java, Python (Jython), or Ruby (JRuby). Some popular extensions include:[^2_2]

- **Turbo Intruder** — sends thousands of requests per second for high-speed fuzzing
- **Autorize** — automates testing for broken access controls
- **Hackvertor** — converts between various encodings
- **Param Miner** — discovers hidden/unkeyed parameters for cache poisoning attacks
- **HTTP Request Smuggler** — tests for request smuggling vulnerabilities
- **Bambdas** — allows customization of Burp using small Java snippets[^2_2]


## Community vs. Professional

Not all features are available in every edition. The **Community Edition** (free) includes the Proxy, Repeater, Intruder (throttled), Decoder, Comparer, and Sequencer. The **Professional Edition** adds the full Scanner, Collaborator, Infiltrator, project files, automated reporting, unlimited Intruder speed, and access to all BApp Store extensions.[^2_6][^2_2]
<span style="display:none">[^2_10][^2_11][^2_12][^2_13][^2_14][^2_15][^2_7][^2_8][^2_9]</span>

<div align="center">⁂</div>

[^2_1]: https://portswigger.net/burp/documentation/desktop/tools

[^2_2]: https://portswigger.net/burp/pro/features

[^2_3]: https://www.evolvesecurity.com/blog-posts/tools-of-the-trade-taming-burp-suite

[^2_4]: https://www.vaadata.com/blog/introduction-to-burp-suite-the-tool-dedicated-to-web-application-security/

[^2_5]: https://portswigger.net/burp/documentation/desktop/tools/repeater

[^2_6]: https://infosecwriteups.com/2-different-burp-suite-tools-guide-for-burp-suite-7c5aa2ad05ed

[^2_7]: https://portswigger.net/solutions/penetration-testing/penetration-testing-tools

[^2_8]: https://dataspaceacademy.com/blog/burp-suite-overview-features-tools-and-benefits

[^2_9]: https://www.shadecoder.com/topics/burp-suite-a-comprehensive-guide-for-2025

[^2_10]: https://portswigger.net/burp/releases/professional-community-2025-10-1

[^2_11]: https://www.yeswehack.com/learn-bug-bounty/smart-automation-with-burp-suite

[^2_12]: https://portswigger.net/blog/the-year-so-far-how-burp-suite-dast-is-leveling-up-enterprise-security-in-2025

[^2_13]: https://portswigger.net/blog/new-repeater-features-to-help-you-test-more-efficiently

[^2_14]: https://portswigger.net/burp/documentation

[^2_15]: https://strike.sh/pt/blog/burp-suite-nmap-and-zap-why-these-tools-still-rule-in-2025?trk=public_post-text


---

# List down all the functionalities exhaustively

Here is an exhaustive breakdown of every functionality and feature available within Burp Suite, organized by category.

***

## 1. Traffic Interception \& Browsing

### Proxy

The central tool that operates as a **man-in-the-middle** between your browser and the target application. Its sub-features include:[^3_1]

- **Intercept tab** — pause, inspect, modify, drop, or forward individual HTTP/HTTPS/WebSocket requests and responses in real time
- **HTTP history** — a full log of all requests and responses that have passed through the proxy
- **WebSockets history** — a dedicated log for WebSocket messages
- **Match and replace rules** — automatically rewrite specific patterns in requests or responses (e.g., swap headers, inject cookies)[^3_2]
- **Invisible proxying** — support for non-proxy-aware clients
- **TLS pass-through** — selectively pass certain hosts without intercepting TLS
- **Response interception rules** — configure which responses to intercept based on status code, MIME type, etc.
- **Client-side TLS certificates** — configure client certificates for mutual TLS authentication


### Burp's Built-in Browser

A preconfigured **Chromium-based browser** that works out of the box with all Burp functionality — no manual proxy or certificate setup needed.[^3_1]

***

## 2. Reconnaissance \& Target Mapping

### Target

Drives the entire testing process with these sub-components:[^3_1]

- **Site map** — a hierarchical tree-view of all discovered content (URLs, parameters, directories) built from proxy traffic and crawling[^3_3]
- **Scope settings** — define which hosts and URL paths are in-scope; all other tools respect this scope to avoid testing unauthorized targets[^3_3]
- **Issue definitions** — a reference library of all vulnerability types that Burp Scanner can detect


### Dashboard

A central monitoring hub that displays:[^3_1]

- **Issue activity** — real-time feed of discovered vulnerabilities
- **Advisory panel** — detailed descriptions and remediation advice for selected issues
- **Task list** — all running/paused/completed crawl and audit tasks
- **Event log** — system-level events like errors, warnings, and network issues
- **New scan / New live task** — launch points for automated scanning or live passive/active auditing

***

## 3. Automated Scanning (Professional/Enterprise)

### Scanner

Burp's automated vulnerability detection engine, split into two phases:[^3_1]

**Crawling:**

- Uses the built-in browser to navigate JavaScript-heavy SPAs and single-page applications[^3_2]
- Detects and follows links, submits forms, handles multi-step sequences
- Supports crawling behind authenticated sessions using recorded login sequences

**Auditing (Active \& Passive):**

- **Passive scanning** — flags issues from observed traffic without sending extra requests (e.g., missing headers, information leakage, insecure cookies)[^3_4]
- **Active scanning** — sends crafted payloads to test for SQL injection, XSS, OS command injection, path traversal, SSRF, XXE, and hundreds more[^3_4]
- **API scanning** — import OpenAPI, GraphQL, or SOAP definitions and scan API endpoints[^3_2]
- **Out-of-band detection (OAST)** — integrates with Burp Collaborator to detect blind vulnerabilities
- **Scan configurations** — fine-tune scan speed, insertion points, issue types, and scan scope
- **Reported issues** — each finding includes a confidence level, severity rating, request/response evidence, and remediation advice
- **Reporting** — export scan results as HTML, XML, or custom reports


### Custom Scan Checks (BChecks)

Extend Burp Scanner with your own detection logic using the **BCheck language** or Java. Features include:[^3_5]

- Write checks for product-specific vulnerabilities not covered by built-in scans[^3_6]
- Syntax highlighting and formatting in the BChecks editor[^3_6]
- A testing tool to validate BChecks against proxy history items[^3_6]
- A public GitHub repository of community-contributed BChecks[^3_6]

***

## 4. Manual Testing Tools

### Repeater

Manually craft, modify, and resend individual HTTP requests and study responses:[^3_1]

- Edit any part of a request (method, URL, headers, body, parameters)
- View responses with automatic pretty-printing for JSON, XML, HTML, CSS, and JavaScript[^3_2]
- **Send group** — send multiple tabs simultaneously for testing race conditions
- **AI-powered actions** — use AI prompts to investigate behavior or look for security issues[^3_7]
- Follow redirects and track response chains
- Supports HTTP/1, HTTP/2, and WebSocket messages


### Intruder

Automated, customizable attack engine  with the following capabilities:[^3_1]

- **Attack types:** Sniper (single position), Battering ram (same payload everywhere), Pitchfork (synchronized lists), Cluster bomb (all permutations)
- **Payload types:** Simple list, numbers, dates, brute forcer, character substitution, recursive grep, extension-generated, and many more
- **Payload processing:** rules to encode, hash, add prefix/suffix, match/replace, or skip payloads
- **Grep — match/extract** — flag responses that contain (or don't contain) specific strings or regex patterns
- **Result columns** — response status, length, timers, error indicators, custom grep columns
- Use cases: credential brute-forcing, parameter fuzzing, directory enumeration, token testing, rate-limit testing


### Sequencer

Sophisticated statistical analysis of token randomness:[^3_1]

- **Live capture** — automatically resend a request and collect tokens from responses
- **Manual load** — paste or load a set of tokens for analysis
- **Character-level analysis** — per-character entropy breakdown
- **Bit-level analysis** — FIPS monobit, poker, runs, and long runs tests
- **Overall result** — quality rating (excellent, reasonable, poor) with detailed statistics

***

## 5. Specialized Vulnerability Tools

### Collaborator (Professional only)

Detects **out-of-band (OAST)** vulnerabilities where the payload triggers the server to make an external interaction invisible in the normal response:[^3_1]

- Generates unique Collaborator payloads (DNS, HTTP, SMTP)
- **Polling** — checks the Collaborator server for any interactions triggered by your payloads
- Supports both the PortSwigger-hosted server and self-hosted private Collaborator servers


### DOM Invader

Browser-based tool for finding **DOM-based XSS**:[^3_1]

- Identifies dangerous DOM sinks (e.g., `innerHTML`, `eval`, `document.write`)
- Traces user-controllable sources (URL, cookies, `postMessage`) to sinks
- Canary-based injection to highlight data flow
- Supports testing of **DOM clobbering** and **prototype pollution**


### Clickbandit

Generates **clickjacking proof-of-concept** exploits:[^3_1]

- Records your clicks on the target page
- Produces an HTML file with an invisible iframe overlay to demonstrate the attack


### Infiltrator

Instruments the target application's code to detect whether Burp's input reaches **potentially unsafe server-side APIs**. Helps identify real injection points by observing data flow inside the application.[^3_1]

***

## 6. Engagement Tools (Professional only)

Accessible via right-click context menu throughout Burp:[^3_8]


| Tool | What It Does |
| :-- | :-- |
| **Find References** | Searches all Burp tools for HTTP responses that link to a selected item [^3_8] |
| **Discover Content** | Brute-forces directories and files that aren't linked from visible content [^3_8] |
| **Schedule Task** | Automates start/stop of tasks (scans, saves) at defined times and intervals [^3_8][^3_9] |
| **Target Analyzer** | Estimates testing effort by analyzing the attack surface of the target [^3_8] |
| **Generate CSRF PoC** | Creates an HTML page that, when opened in a browser, replays the selected request — proving a CSRF vulnerability [^3_8] |


***

## 7. Utility \& Data Manipulation Tools

### Decoder

Encode and decode data in multiple formats:[^3_1]

- Supported formats: URL encoding, HTML entities, Base64, ASCII hex, hex, octal, binary, gzip
- Hash functions: MD5, SHA-1, SHA-256, SHA-384, SHA-512
- **Smart decode** — automatically detects and applies the correct decoding


### Comparer

Visual **diff** between two data items:[^3_1]

- Word-level and byte-level comparison
- Highlights additions, deletions, and modifications
- Useful for spotting subtle differences in responses (e.g., different error messages for valid vs. invalid usernames)


### Logger

Records **all HTTP traffic** generated by every Burp tool:[^3_1]

- Filterable by tool, status code, MIME type, extension, search terms
- Capture filter to control what gets logged
- Supports Bambda-based custom filters


### Inspector

Structured breakdown and editing of HTTP/WebSocket messages:[^3_1]

- Parses and displays request attributes, query parameters, body parameters, cookies, and headers
- Automatically decodes multi-layered encodings (e.g., Base64-wrapped URL encoding)
- Inline editing of any parsed value


### Message Editor

The universal viewer/editor used across all Burp tools:[^3_1]

- Raw, pretty-printed, hex, and rendered views
- Auto-beautification of JSON, XML, HTML, CSS, and JavaScript[^3_2]
- Supports highlighting and commenting on specific portions


### Organizer

A notebook for saving and annotating HTTP messages you want to revisit:[^3_1]

- Add notes and color-coded highlights
- Store requests from any tool for later investigation


### Search

Full-text search across all captured HTTP traffic in the project.[^3_1]

### Command Palette

Keyboard-driven command launcher to quickly find and execute any Burp action.[^3_1]

### Context Menu

Right-click menu available throughout Burp providing quick access to:[^3_1]

- Send to Repeater, Intruder, Sequencer, Comparer, Decoder, Organizer
- Scan selected item
- Access Engagement tools
- Copy URL, request, response
- Add to scope / remove from scope


### Filter Settings

Configurable filters across all tools to show/hide messages based on status code, MIME type, file extension, search terms, annotations, and more.[^3_1]

***

## 8. Extensibility \& Customization

### Bambdas

Small snippets of **Java code** that run directly inside Burp's UI:[^3_5]

- Customize match-and-replace rules
- Add custom table columns to Proxy history and Logger
- Create advanced filter logic for HTTP history, WebSocket history, and Logger[^3_6]
- Add custom actions in Repeater for extracting, transforming, or analyzing data[^3_5]
- No external project setup needed — runs embedded in Burp


### Extensions (via Montoya API)

Full-featured plugins for complex functionality:[^3_5]

- Written in **Java**, **Python** (Jython), or **Ruby** (JRuby)
- Can modify traffic handling, integrate external tools, interact with internal tools, and extend the UI[^3_5]
- **BApp Store** — over 300 community extensions installable with one click[^3_2]


### Popular extensions include: Turbo Intruder, Autorize, Hackvertor, Param Miner, HTTP Request Smuggler, Logger++, Active Scan++, and many more.[^3_2]


***

## 9. Project \& Configuration Management

### Project Files (Professional only)

- **Disk-based projects** — save all data (traffic, scan results, notes) to a project file for persistence across sessions[^3_10]
- **Temporary projects** — in-memory only, data discarded on close (the only option in Community Edition)


### Settings

Two levels of configuration:[^3_11]

- **User settings** — apply globally across all projects (e.g., upstream proxy, hotkeys, display preferences)
- **Project settings** — apply only to the current project (e.g., scope, Collaborator config, task scheduling, logging)[^3_12]
- **Override toggle** — project settings can override user settings on a per-project basis[^3_11]
- **Configuration files** — export/import settings as JSON files for reuse or team sharing[^3_10]
- **Automatic backup** — configurable periodic saves of project data[^3_12]


### Configurable Areas

- **Connections** — upstream proxies, SOCKS proxy, hostname resolution overrides, out-of-scope request handling
- **TLS** — client certificates, server certificate validation, TLS negotiation settings
- **Sessions** — session handling rules, cookie jar, macros for multi-step authentication
- **Macros** — recorded sequences of requests that Burp replays to maintain valid sessions during scanning
- **Hotkeys** — customizable keyboard shortcuts for all major actions
<span style="display:none">[^3_13][^3_14][^3_15][^3_16][^3_17][^3_18]</span>

<div align="center">⁂</div>

[^3_1]: https://portswigger.net/burp/documentation/desktop/tools

[^3_2]: https://portswigger.net/burp/pro/features

[^3_3]: https://www.evolvesecurity.com/blog-posts/tools-of-the-trade-taming-burp-suite

[^3_4]: https://www.vaadata.com/blog/introduction-to-burp-suite-the-tool-dedicated-to-web-application-security/

[^3_5]: https://portswigger.net/burp/documentation/desktop/extend-burp

[^3_6]: https://www.scip.ch/en/?labs.20240111

[^3_7]: https://portswigger.net/burp/documentation/desktop/tools/repeater

[^3_8]: https://portswigger.net/burp/documentation/desktop/tools/engagement-tools

[^3_9]: https://www.hackingarticles.in/engagement-tools-tutorial-burp-suite/

[^3_10]: https://www.youtube.com/watch?v=CdcJcdp-ObQ

[^3_11]: https://portswigger.net/burp/documentation/desktop/settings

[^3_12]: https://portswigger.net/burp/documentation/desktop/settings/project

[^3_13]: https://dataspaceacademy.com/blog/burp-suite-overview-features-tools-and-benefits

[^3_14]: https://www.coursesidekick.com/computer-science/30026457

[^3_15]: https://www.scip.ch/en/?labs.20250911

[^3_16]: https://www.scribd.com/document/794187167/Burp-Suite-for-Pentester-Engagement-Tools

[^3_17]: https://www.hackingarticles.in/burp-suite-for-pentester-burps-project-management/

[^3_18]: https://www.bugcrowd.com/blog/the-ultimate-beginners-guide-to-burp-suite/


---

# is there anything which remains?

Good catch — there are indeed a few additional features and recent additions that were not covered in the previous list. Here is everything that was missing:

***

## AI-Powered Features (Burp AI)

This is a significant recent addition to Burp Suite. PortSwigger has integrated AI natively into the tool:[^4_1]

- **AI-powered recorded logins** — Burp can use AI to **automatically generate recorded login sequences** for authenticated scanning, saving time and reducing manual configuration errors.[^4_2]
- **AI-assisted scan triage** — Burp Scanner uses AI to **intelligently filter out irrelevant or false-positive findings**, improving accuracy so testers can focus on real threats.[^4_1]
- **AI in Repeater** — AI-powered prompts let you ask questions about a request/response pair, investigate behavior, or search for security issues directly within the Repeater tab.[^4_3]
- **AI in the Montoya API** — Extensions can now tap directly into Burp AI with no need to manage external API keys or AI accounts; all AI interactions are routed through Burp's secure AI infrastructure.[^4_2][^4_1]

***

## Live Tasks

These are ongoing, background scanning operations that work **while you browse**:[^4_4]

- **Live Audit** — automatically scans every request passing through the proxy for vulnerabilities in real time. You can configure which tools feed into it (Proxy, Repeater, etc.) and which audit checks to run.[^4_5]
- **Live Passive Crawl** — automatically populates the Target site map with URLs and resources discovered from observed proxy traffic, even those only inferred from links in responses but not yet visited.[^4_6][^4_5]
- **Default live tasks** — Burp starts with a set of default live tasks (live passive crawl and live audit for passive issues) that run automatically in the background.[^4_5]

***

## Navigation Recorder (Chrome Extension)

A separate **Chrome browser extension** provided by PortSwigger to complement Burp Suite:[^4_7]

- Records complex navigation sequences (e.g., SSO logins, multi-step workflows) performed in your real Chrome browser
- Exports the recording as **JSON** that can be imported into Burp Suite Professional or Enterprise
- Burp replays these recorded actions during scans to reach authenticated or deep areas of the application, improving scan coverage[^4_7]

***

## Bambda Library

A recent addition that was only briefly mentioned before:[^4_8]

- A **centralized library** for storing and reusing Bambdas across different parts of Burp (Proxy, Logger, Repeater, etc.)
- Allows you to manage, edit, and share your custom Java snippets in one place rather than recreating them in each tool

***

## Extension Starter Project

PortSwigger now provides a **ready-to-use extension starter project** to streamline the development of new extensions using the Montoya API. This lowers the barrier to entry for developers by giving them a template with the correct project structure, dependencies, and build configuration out of the box.[^4_8]

***

## Collaborator Everywhere (Built-in Extension)

While Collaborator itself was covered, **Collaborator Everywhere** is a notable bundled extension:[^4_9]

- Automatically **inserts Burp Collaborator payloads into all HTTP headers and URL parameters** of in-scope traffic
- Passively detects out-of-band vulnerabilities like SSRF, blind XSS, and header injection without you having to manually place payloads

***

## Minor Utilities Not Previously Listed

- **Response rendering** — the built-in browser can render responses visually so you can see what the page actually looks like[^4_10]
- **WebSocket support** — full interception, history logging, editing, and replaying of WebSocket messages across Proxy, Repeater, and the Montoya API[^4_11]
- **HTTP/2 support** — native support for HTTP/2 in all tools (Proxy, Repeater, Intruder, Scanner), with the ability to toggle between HTTP/1 and HTTP/2 per request
- **Bulk column copy** — copy data from table columns in bulk across various Burp tools (e.g., copying all URLs from Proxy history)[^4_12]
- **Smarter HTTP history filtering** — enhanced filtering capabilities in the HTTP history with support for complex filter expressions[^4_12]

***

That should now cover the complete feature set of Burp Suite as of early 2026. The previous two responses combined with this one account for every documented tool, sub-feature, engagement utility, AI capability, extension mechanism, and configuration option available in the product.
<span style="display:none">[^4_13][^4_14][^4_15][^4_16]</span>

<div align="center">⁂</div>

[^4_1]: https://portswigger.net/blog/welcome-to-the-next-generation-of-burp-suite-elevate-your-testing-with-burp-ai

[^4_2]: https://portswigger.net/burp/releases/professional-community-2025-2-3

[^4_3]: https://portswigger.net/burp/documentation/desktop/tools/repeater

[^4_4]: https://portswigger.net/burp/documentation/desktop/running-scans/live-tasks/creating-live-tasks

[^4_5]: https://www.youtube.com/watch?v=Y6p5AhZjmFc

[^4_6]: https://portswigger.net/blog/live-scanning

[^4_7]: https://chromewebstore.google.com/detail/burp-suite-navigation-rec/anpapjclbjicacakeoggghfldppbkepg

[^4_8]: https://portswigger.net/burp/releases/professional-community-2025-2

[^4_9]: https://portswigger.net/bappstore/2495f6fb364d48c3b6c984e226c02968

[^4_10]: https://portswigger.net/blog/burp-suite-professional-feature-roundup

[^4_11]: https://bishopfox.com/blog/power-pen-tests-with-montoya-api

[^4_12]: https://portswigger.net/burp/releases/professional-community-2025-10

[^4_13]: https://portswigger.net/burp/pro/features

[^4_14]: https://www.blackhillsinfosec.com/creating-burp-extensions-wrapup/

[^4_15]: https://www.yeswehack.com/learn-bug-bounty/smart-automation-with-burp-suite

[^4_16]: https://github.com/PortSwigger/burp-extensions-montoya-api


---

# I want to use as many as relevant open source repositories, and stitch together these multiple open source projects into a 100% parity burp suite tool which would be python based library, criticize my idea and find solution to each of them

This is an ambitious and intellectually interesting idea, but it comes with **serious architectural, technical, legal, and practical challenges**. Below is a brutally honest critique of every major problem you will face, paired with the most realistic solution for each.

***

## Criticism 1: No Single "Glue" Exists

The hardest part is not finding open-source replacements for individual tools — it is making them **work together seamlessly**. Burp Suite's power comes from its unified data model: every tool shares the same HTTP request/response objects, the same session state, the same scope definitions, and the same project storage. When you right-click a request in the Proxy and "Send to Intruder," the entire context transfers instantly.[^5_1]

Stitching together separate projects (mitmproxy + wfuzz + wapiti + sqlmap + custom code) means each has its **own data format, its own request model, and its own state management**. You would spend 70% of your engineering effort writing adapters and serialization layers.

**Solution:** Build a **central message bus and unified HTTP object model** from day one. Define a single `HttpRequest` / `HttpResponse` class that every module consumes and produces. Use an in-memory store (like SQLite or an event-driven queue) as the shared backbone. Every module reads from and writes to this store. This is effectively building your own mini-framework before you even start adding features.

***

## Criticism 2: The Proxy Layer Is Solvable, but With Caveats

**mitmproxy** is the obvious candidate — it is Python-based, mature, supports HTTP/1, HTTP/2, WebSockets, and has a rich addon/scripting API. It can intercept, modify, and replay traffic.[^5_2][^5_3]

However, mitmproxy is designed as a **standalone tool**, not as an embeddable library. Running it programmatically inside your own Python application requires careful handling of its async event loop.[^5_4][^5_5]

**Solution:** Use mitmproxy's **`mitmproxy.master`** and **`mitmproxy.options`** APIs to embed it programmatically. Write custom addons that funnel all captured traffic into your unified data store. This is well-documented and achievable, but expect to fight with asyncio integration.

***

## Criticism 3: No Open-Source Equivalent to Burp Scanner Exists in Python

This is the **single biggest gap**. Burp Scanner is PortSwigger's crown jewel — a decade+ of vulnerability detection logic, hundreds of detection checks, intelligent crawling with a real browser, and out-of-band detection via Collaborator. No open-source Python project comes close to matching its detection accuracy.[^5_6]

The closest candidates are:


| Project | Language | Strengths | Gaps vs. Burp Scanner |
| :-- | :-- | :-- | :-- |
| **Wapiti** | Python | SQLi, XSS, XXE, SSRF, file inclusion, command injection [^5_7] | No browser-based crawling, no OAST, fewer detection checks |
| **w3af** | Python | Large plugin ecosystem, web application attack framework [^5_8] | Aging codebase, limited maintenance |
| **Nuclei** | Go | Thousands of community templates, very fast | Not Python, template-based (not smart fuzzing) |
| **sqlmap** | Python | Best-in-class SQL injection detection | Only covers SQLi, nothing else |
| **OWASP ZAP** | Java | Closest overall feature parity to Burp | Not Python, Java-based |

**Solution:** Layer multiple tools. Use **Wapiti** as the primary active scanner, **sqlmap** for deep SQL injection testing, and write custom detection modules for gaps. For browser-based crawling, integrate **Playwright** (Python) or **Selenium** to navigate JavaScript-heavy SPAs and feed discovered URLs back into your scanner. Accept that reaching Burp Scanner's detection quality will take **years of iterative refinement**.

***

## Criticism 4: Burp Collaborator Cannot Be Replicated Trivially

Collaborator requires a **server you control** that listens for DNS, HTTP, and SMTP interactions from target systems that process your injected payloads. This is not just code — it is **infrastructure**. Without it, you cannot detect blind SSRF, blind XSS, blind XXE, out-of-band SQL injection, or email header injection.[^5_1]

**Solution:** Use **Interactsh** by ProjectDiscovery (the same team behind Nuclei). It is an open-source out-of-band interaction server with a Python client library (`pyinteractsh`). You can either use their hosted server or self-host your own. Integrate the client into your scanner so that payloads containing Interactsh URLs are injected, and then poll for interactions — mirroring exactly how Collaborator works.

***

## Criticism 5: The Intruder Is Deceptively Complex

At first glance, a fuzzer seems simple — take a request, substitute payloads, send them. But Burp Intruder supports **four attack types** (Sniper, Battering Ram, Pitchfork, Cluster Bomb), dozens of **payload generators** (recursive grep, character frobber, dates, brute forcer, etc.), **payload processing rules** (encoding chains, match/replace), and **result extraction** (grep match, grep extract, custom columns).[^5_1]

**wfuzz** (Python) covers basic fuzzing but lacks the rich payload processing pipeline and the GUI-driven result analysis.[^5_9]

**Solution:** Use **wfuzz** as a starting foundation for the core request-sending engine. Build your own payload generator classes and payload processing pipeline on top. For the four attack types, implement them as iteration strategies over your payload sets — this is algorithmic and straightforward (Sniper = iterate one position at a time; Cluster Bomb = `itertools.product`; Pitchfork = `zip`; Battering Ram = same payload everywhere).

***

## Criticism 6: DOM Invader Cannot Be Done in Pure Python

DOM Invader runs **inside the browser's JavaScript engine**, inspecting DOM sinks, tracing source-to-sink data flows, and detecting prototype pollution. Python has no access to a live browser DOM.[^5_1]

**Solution:** Use **Playwright for Python** with its CDP (Chrome DevTools Protocol) integration. Inject JavaScript snippets into the page that hook dangerous sinks (`innerHTML`, `eval`, `document.write`, `location`, etc.) and report back when user-controlled input reaches them. This is the approach taken by tools like **DOM Purify** testers. You will not get Burp-level polish, but you can achieve functional equivalence.

***

## Criticism 7: Python Is Slower Than Java for High-Throughput Tasks

Burp Intruder Professional can send **thousands of requests per second**. Python's GIL (Global Interpreter Lock) limits true parallelism for CPU-bound work. Network I/O is less affected, but you will hit bottlenecks in payload generation, response parsing, and pattern matching at scale.

**Solution:** Use **`asyncio` + `httpx`** (or `aiohttp`) for all HTTP operations — this gives you excellent concurrency for I/O-bound tasks. For CPU-heavy work (regex matching across thousands of responses, token entropy analysis), offload to **multiprocessing** or use **C extensions** (e.g., `regex` instead of `re`). For extreme throughput, consider calling Go-based tools like **ffuf** or **Nuclei** as subprocesses.

***

## Criticism 8: The GUI Is a Massive Undertaking

Burp Suite's Java Swing GUI is deeply integrated — tabbed interfaces, context menus, table views with sortable/filterable columns, syntax-highlighted editors, hex views, a site map tree, and real-time dashboard updates. Replicating this in Python is a **project in itself** that could easily consume more effort than the entire backend.

**Solution:** Two realistic paths:

1. **CLI-first approach** — build everything as a Python library with a CLI interface first (like mitmproxy's console mode). This lets you validate functionality before investing in a GUI. Many security professionals prefer CLI tools anyway.
2. **Web-based UI** — use **FastAPI** as a backend API server and **React/Vue** as the frontend. This is how modern tools like Caido (a Burp alternative) are built. You get cross-platform support for free and avoid the pain of Python desktop GUI frameworks (Tkinter is ugly, PyQt has licensing issues, PySide6 is usable but heavyweight).

***

## Criticism 9: Session Handling and Macros Are Hard to Generalize

Burp's session handling rules and macros let you record multi-step sequences (login → get CSRF token → submit form) and automatically replay them to maintain valid sessions during scanning. This is critical for scanning authenticated areas.[^5_10]

**Solution:** Build a **macro recorder** using Playwright — record browser interactions as a sequence of requests, store them as replayable Python objects. Before each scan request, check if the session is still valid (e.g., look for a 302 redirect to login) and replay the macro if needed. This is complex but well-defined engineering.

***

## Criticism 10: Sequencer Has No Open-Source Equivalent

No existing open-source Python tool performs the statistical randomness analysis that Burp Sequencer does (FIPS tests, bit-level analysis, character-level entropy).[^5_1]

**Solution:** This is actually one of the **easiest features to build from scratch**. The math is well-documented (NIST SP 800-22 randomness tests). Use **scipy** and **numpy** to implement monobit tests, runs tests, poker tests, and Shannon entropy calculations. Collect tokens via your proxy, feed them into your analysis module. A competent developer can build this in a few days.

***

## Criticism 11: Legal and Ethical Risks

If you replicate Burp Suite's user interface, workflow, or terminology too closely, you risk **trade dress infringement** or violating PortSwigger's intellectual property. Additionally, some open-source tools have licenses (GPL, AGPL) that create obligations if you distribute your combined tool.

**Solution:**

- Design your own UI/UX — do not clone Burp's layout or naming conventions.
- Track the license of every dependency carefully. mitmproxy is MIT, wfuzz is GPL, sqlmap is GPL, wapiti is GPL. If you use GPL components, **your combined tool must also be GPL** if distributed.
- Consider using only permissively licensed components (MIT/Apache/BSD) if you want flexibility.

***

## Criticism 12: Maintenance Burden Is Enormous

Burp Suite has a full-time engineering team at PortSwigger continuously updating detection rules, adding new vulnerability checks, and keeping up with evolving web standards (HTTP/3, new JavaScript frameworks, new API formats). A stitched-together project will **rot quickly** unless actively maintained.

**Solution:** Design with **modularity** so that individual components can be swapped out. Use a plugin architecture from the start. Leverage community-maintained vulnerability databases (like Nuclei templates, which get daily updates from thousands of contributors). Build CI/CD pipelines that automatically test your scanner against known-vulnerable applications (like OWASP WebGoat, DVWA, and HackTheBox targets).

***

## Proposed Architecture

If you proceed despite these challenges, here is the realistic open-source stack mapped to Burp features:


| Burp Feature | Open-Source Replacement | Language |
| :-- | :-- | :-- |
| Proxy | **mitmproxy** [^5_2] | Python ✅ |
| Scanner (Active) | **Wapiti** + custom modules [^5_7] | Python ✅ |
| Scanner (SQLi deep) | **sqlmap** | Python ✅ |
| Scanner (Template-based) | **Nuclei** (subprocess) | Go ❌ |
| Intruder/Fuzzer | **wfuzz** + custom pipeline [^5_9] | Python ✅ |
| Collaborator (OAST) | **Interactsh** + `pyinteractsh` | Go server, Python client ✅ |
| Repeater | Custom (trivial with `httpx`) | Python ✅ |
| Decoder | Custom (`base64`, `urllib.parse`, `hashlib`) | Python ✅ |
| Comparer | Custom (`difflib`) | Python ✅ |
| Sequencer | Custom (`scipy`, `numpy`) | Python ✅ |
| DOM Invader | **Playwright** + JS injection | Python ✅ |
| Crawler | **Playwright** + **Scrapy** | Python ✅ |
| Clickbandit | Custom (HTML/JS template generation) | Python ✅ |
| Site Map | Custom (tree data structure + SQLite) | Python ✅ |
| Reporting | **Jinja2** templates (HTML/XML/JSON) | Python ✅ |
| GUI | **FastAPI** + **React** (web UI) | Python + JS |


***

## Honest Verdict

Achieving **100% parity** is unrealistic for a small team or individual. Burp Suite represents roughly **15+ years of focused engineering** by a dedicated company. However, you can realistically achieve **70–80% functional coverage** — enough to be a usable penetration testing toolkit — by combining the projects above with ~6–12 months of dedicated development. The remaining 20–30% (scanner accuracy, edge-case handling, polish, AI features) is where PortSwigger's commercial advantage truly lives, and closing that gap would require years and a community of contributors.
<span style="display:none">[^5_11][^5_12][^5_13][^5_14][^5_15][^5_16][^5_17][^5_18][^5_19][^5_20][^5_21][^5_22][^5_23][^5_24][^5_25][^5_26][^5_27][^5_28][^5_29][^5_30][^5_31][^5_32]</span>

<div align="center">⁂</div>

[^5_1]: https://portswigger.net/burp/documentation/desktop/tools

[^5_2]: https://www.mitmproxy.org

[^5_3]: https://docs.mitmproxy.org/stable/addons/examples/

[^5_4]: https://github.com/mitmproxy/mitmproxy/discussions/6039

[^5_5]: https://stackoverflow.com/questions/79385460/how-to-interact-with-mitmproxy-from-inside-python-program

[^5_6]: https://portswigger.net/burp/pro/features

[^5_7]: https://wapiti-scanner.github.io

[^5_8]: https://robotalp.com/blog/top-free-website-security-checkers-for-2026/

[^5_9]: https://www.infosecinstitute.com/resources/application-security/wfuzz-and-webslayer/

[^5_10]: https://portswigger.net/burp/documentation/desktop/settings/project

[^5_11]: https://github.com/cyberark/MITM_Intercept

[^5_12]: https://blog.ropnop.com/proxying-cli-tools/

[^5_13]: https://betterprogramming.pub/4-underrated-tools-every-web-developer-should-know-c4fa2a029ee7

[^5_14]: https://www.reddit.com/r/HowToHack/comments/vnbs7d/how_can_i_use_python_mitmproxy_to_intercept_the/

[^5_15]: https://owasp.org/www-community/Free_for_Open_Source_Application_Security_Tools

[^5_16]: https://devdojo.com/post/sarangtechie/python-frameworks-for-web-application-security-testing

[^5_17]: https://www.monolithforensics.com/post/5-free-tools-for-mobile-app-security-testing

[^5_18]: https://dev.to/chrdek/the-top-11-web-application-vulnerability-scanners-with-self-hosting-and-automation-24jm

[^5_19]: https://www.browserstack.com/guide/top-python-testing-frameworks

[^5_20]: https://www.stackhawk.com/blog/top-5-burp-suite-alternatives/

[^5_21]: https://beaglesecurity.com/blog/article/top-zap-alternatives.html

[^5_22]: https://www.geeksforgeeks.org/blogs/best-python-frameworks/

[^5_23]: https://plextrac.com/the-most-popular-penetration-testing-tools-this-year/

[^5_24]: https://www.esecurityplanet.com/networks/open-source-vulnerability-scanners/

[^5_25]: https://docs.mitmproxy.org/stable/overview/features/

[^5_26]: https://www.freecodecamp.org/news/web-security-fuzz-web-applications-using-ffuf/

[^5_27]: https://www.digitalocean.com/community/tutorials/traffic-analysis-with-mitmproxy

[^5_28]: https://github.com/wapiti-scanner/wapiti

[^5_29]: https://github.com/d0ef/fuzz-dict

[^5_30]: https://www.kali.org/tools/mitmproxy/

[^5_31]: https://www.mitmproxy.org/posts/releases/mitmproxy-7/

[^5_32]: https://www.hacking-notes.com/RedTeam/4.Exploitation/Scanner/General/Wapiti


---

# I want 100% coverage , no need for GUI, we can use cdp mcp, playwright etc, Use Interactsh by ProjectDiscovery for Collaborator replacement, use all the candidates mentioned to replace burp scanner, we would start building from scratch, create a prd, be Comprehensive and extremely detailed and as lengthy as possible. cover everything, be exhaustive

Below is the full **Product Requirements Document (PRD)** for an open-source, Python-based security testing framework that targets 100% feature parity with Burp Suite Professional.

***

# Product Requirements Document (PRD)

## Project Name: **Venom** — Open-Source Web Application Security Testing Framework

### Version: 1.0 Draft

### Date: February 18, 2026


***

## 1. Executive Summary

Venom is a modular, extensible, CLI-first Python library and toolkit that replicates every capability of PortSwigger's Burp Suite Professional. It achieves this by orchestrating best-in-class open-source projects (mitmproxy, Wapiti, sqlmap, Nuclei, Interactsh, Playwright, Scrapy) under a unified architecture, supplemented by custom-built modules where no adequate open-source replacement exists. The interface is entirely **terminal and protocol-based** — no traditional GUI. Interaction happens via a rich CLI (using `rich` + `prompt_toolkit`), a programmatic Python API, an MCP (Model Context Protocol) server for AI-agent integration, and CDP (Chrome DevTools Protocol) via Playwright for browser-level operations.[^6_1][^6_2][^6_3]

***

## 2. Goals and Non-Goals

### Goals

- 100% functional parity with every Burp Suite Professional tool documented by PortSwigger[^6_3]
- Pure Python library (`pip install venom-security`) with CLI entry points
- Modular architecture where every component is independently usable
- Unified data model shared across all modules
- Extensible plugin system comparable to Burp's BApp Store
- MCP server exposing all tools to LLM-based agents[^6_4]
- CDP/Playwright integration for all browser-level operations[^6_1]
- Self-hostable with zero external dependencies beyond Python and optional Go binaries (Nuclei, Interactsh server)


### Non-Goals

- No desktop GUI (Swing/Qt/Tkinter)
- No SaaS/cloud hosting platform (but the architecture should not preclude one)
- No mobile application testing (iOS/Android instrumentation)
- No reimplementation of Nuclei or Interactsh in Python — these are used as subprocess/client integrations

***

## 3. Architecture Overview

### 3.1 Core Layers

The system is organized into five layers:

**Layer 1 — Data Layer (Storage \& State)**

- SQLite-based project database storing all HTTP transactions, scan results, annotations, and configuration
- In-memory event bus (Python `asyncio.Queue`) for real-time inter-module communication
- Unified `HttpTransaction` object model that every module reads/writes

**Layer 2 — Transport Layer (Proxy \& HTTP Engine)**

- mitmproxy embedded as the core proxy engine[^6_5][^6_6]
- `httpx` (async) as the standalone HTTP client for Repeater, Intruder, Scanner modules[^6_7]
- `aiohttp` as the fallback high-concurrency engine for throughput-critical operations[^6_8]
- Playwright as the browser automation engine for crawling and DOM analysis[^6_1]

**Layer 3 — Tool Layer (Functional Modules)**

- Every Burp Suite tool is implemented as an independent Python module
- Each module registers itself with the core via a plugin interface
- Modules communicate exclusively through the Data Layer and Event Bus

**Layer 4 — Integration Layer (External Tools)**

- Subprocess wrappers for Nuclei, sqlmap, and Interactsh
- PyNuclei for Python-native Nuclei integration[^6_9]
- Wapiti imported as a Python library[^6_10]

**Layer 5 — Interface Layer (User Interaction)**

- Rich CLI using `prompt_toolkit` + `rich`
- Programmatic Python API for scripting
- MCP server for LLM agent access[^6_11]
- REST API (FastAPI) for external tool integration


### 3.2 Unified Data Model

Every module operates on the same core objects:

```
HttpRequest
├── method: str
├── url: URL
├── headers: Headers
├── body: bytes
├── http_version: str (1.1 / 2)
├── timestamp: datetime
├── source_tool: str
├── annotations: list[Annotation]
├── tags: list[str]
└── metadata: dict

HttpResponse
├── status_code: int
├── headers: Headers
├── body: bytes
├── timestamp: datetime
├── elapsed_ms: float
└── metadata: dict

HttpTransaction
├── id: uuid
├── request: HttpRequest
├── response: HttpResponse
├── source: str (proxy / repeater / intruder / scanner)
├── in_scope: bool
├── annotations: list[Annotation]
└── issues: list[Issue]

Issue
├── id: uuid
├── type: IssueType
├── severity: Severity (info / low / medium / high / critical)
├── confidence: Confidence (tentative / firm / certain)
├── title: str
├── description: str
├── remediation: str
├── evidence: list[HttpTransaction]
├── references: list[str]
└── cwe_id: int
```


### 3.3 Event Bus

All modules communicate through an asynchronous event bus:

```
Events:
├── transaction.created
├── transaction.updated
├── scope.changed
├── scan.started / scan.progress / scan.completed
├── issue.found
├── intruder.result
├── collaborator.interaction
├── session.invalid
└── plugin.loaded / plugin.unloaded
```

Any module can publish or subscribe to any event. This enables features like "live passive scanning" (the scanner module subscribes to `transaction.created` and passively analyzes every new transaction).[^6_12]

***

## 4. Module Specifications

### 4.1 MODULE: Proxy

**Purpose:** Intercept, inspect, and modify all HTTP/HTTPS/WebSocket traffic between a client (browser or CLI tool) and target applications.[^6_3]

**Implementation:** Embed mitmproxy programmatically using `mitmproxy.options.Options` and `mitmproxy.master.Master`.[^6_13][^6_5]

**Sub-features:**


| Feature | Implementation Detail |
| :-- | :-- |
| **Intercept tab** | mitmproxy addon with `request()` and `response()` hooks; queue intercepted flows for user review via CLI prompt [^6_14] |
| **HTTP history** | Every flow passing through mitmproxy is serialized to `HttpTransaction` and stored in SQLite |
| **WebSocket history** | mitmproxy's `websocket_message()` hook captures all WS frames; stored in a dedicated `ws_transactions` table |
| **Match \& replace rules** | Configurable regex/literal rules applied in the `request()` / `response()` hooks before forwarding [^6_14] |
| **Invisible proxying** | mitmproxy's `--mode transparent` or `--mode reverse` for non-proxy-aware clients |
| **TLS pass-through** | mitmproxy's `--ignore-hosts` or `tls_passthrough` addon for hosts that should not be MITM'd |
| **Response interception rules** | Filter functions on status code, MIME type, URL pattern, size — only matching responses are queued for review |
| **Client-side TLS certificates** | mitmproxy's `--client-certs` option for mutual TLS |
| **Upstream proxy** | mitmproxy's `--mode upstream:http://proxy:port` |
| **HTTP/2 support** | mitmproxy natively supports HTTP/2 [^6_15] |
| **SOCKS proxy support** | mitmproxy's SOCKS mode |

**CLI Interface:**

```
venom proxy start --port 8080 --intercept --scope "*.example.com"
venom proxy intercept forward|drop|edit
venom proxy history --filter "status:200 AND mime:html"
venom proxy rules add --match "Cookie:.*session" --replace "Cookie: session=attacker"
```


***

### 4.2 MODULE: Built-in Browser

**Purpose:** Provide a preconfigured browser that routes all traffic through the Venom proxy, supports CDP for deep browser control, and eliminates manual certificate/proxy setup.[^6_3]

**Implementation:** Playwright for Python launching a Chromium instance with proxy settings pointing to the embedded mitmproxy.[^6_1]

**Sub-features:**


| Feature | Implementation Detail |
| :-- | :-- |
| **Auto-proxy configuration** | Playwright's `proxy` launch option set to `127.0.0.1:<proxy_port>` |
| **Auto-certificate trust** | Playwright's `--ignore-certificate-errors` flag + install mitmproxy CA into browser profile |
| **CDP access** | Playwright's `browser.new_context()` exposes CDP sessions; custom JS can be injected into every page via `page.add_init_script()` [^6_1] |
| **Multiple browser contexts** | Separate authenticated sessions for different users/roles |
| **Request/response interception** | Playwright's `page.route()` as a secondary interception layer in addition to the proxy |
| **Screenshot \& recording** | Playwright's `page.screenshot()` and `browser.new_context(record_video_dir=...)` for evidence capture |
| **Headless/headed mode** | Configurable; headless by default, headed for debugging |

**CDP Operations Available:**

- `Network.enable` / `Network.getResponseBody` — capture network events
- `Runtime.evaluate` — execute arbitrary JS in page context
- `DOM.getDocument` / `DOM.querySelector` — inspect DOM
- `Debugger.enable` / `Debugger.setBreakpoint` — pause JS execution
- `Security.enable` — monitor certificate and security state
- `Performance.getMetrics` — collect performance data

**CLI Interface:**

```
venom browser launch --headed --proxy auto --context "admin-session"
venom browser navigate "https://target.com/login"
venom browser execute-js "document.cookie"
venom browser screenshot --output evidence.png
```


***

### 4.3 MODULE: Target

**Purpose:** Build and manage a hierarchical site map, define scope, and track the attack surface.[^6_3]

**Implementation:** Custom Python module with a tree data structure backed by SQLite.

**Sub-features:**


| Feature | Implementation Detail |
| :-- | :-- |
| **Site map tree** | Trie-based URL tree structure where each node represents a path segment; nodes store associated `HttpTransaction` IDs |
| **Automatic population** | Subscribes to `transaction.created` events; parses every response for links (`<a>`, `<form>`, `<script src>`, `<link>`, JS imports) and adds them to the tree |
| **Scope definition** | Include/exclude rules as URL regex patterns; stored in project config; all other modules query scope before operating [^6_16] |
| **Issue mapping** | Each site map node displays associated `Issue` objects found by the scanner |
| **Parameter tracking** | For each URL, track all observed parameters (query, body, cookie, header) with their observed values |
| **Technology fingerprinting** | Integrate `Wappalyzer` patterns (JSON rules) to identify technologies per host |
| **Issue definitions reference** | A built-in dictionary of all vulnerability types the system can detect, with descriptions and CWE mappings |

**Data Schema:**

```sql
CREATE TABLE site_map_nodes (
    id INTEGER PRIMARY KEY,
    parent_id INTEGER REFERENCES site_map_nodes(id),
    segment TEXT NOT NULL,
    full_url TEXT NOT NULL,
    method TEXT,
    status_code INTEGER,
    content_type TEXT,
    in_scope BOOLEAN DEFAULT TRUE,
    technologies JSON,
    first_seen DATETIME,
    last_seen DATETIME,
    transaction_count INTEGER DEFAULT 0
);

CREATE TABLE parameters (
    id INTEGER PRIMARY KEY,
    node_id INTEGER REFERENCES site_map_nodes(id),
    name TEXT NOT NULL,
    param_type TEXT NOT NULL,  -- query | body | cookie | header | url_path
    observed_values JSON,
    first_seen DATETIME
);
```

**CLI Interface:**

```
venom target sitemap --tree
venom target scope add "https://example.com/*"
venom target scope exclude "https://example.com/logout"
venom target params --url "https://example.com/api/users"
venom target technologies --host "example.com"
```


***

### 4.4 MODULE: Dashboard

**Purpose:** Central monitoring hub for all running tasks, discovered issues, and system events.[^6_3]

**Implementation:** Rich terminal UI using `rich.live` and `rich.table` for real-time updates.

**Sub-features:**


| Feature | Implementation Detail |
| :-- | :-- |
| **Issue activity feed** | Subscribes to `issue.found` events; displays severity, title, URL in a scrolling table |
| **Task manager** | Lists all running/paused/completed tasks (scans, crawls, intruder attacks); supports pause/resume/cancel |
| **Event log** | Subscribes to all events; displays system messages, errors, warnings with timestamps |
| **Statistics** | Request count, unique URLs, issues by severity, scan progress percentage |
| **Advisory panel** | When an issue is selected, display its full description, evidence, remediation, and CWE references |

**CLI Interface:**

```
venom dashboard            # launches full-screen rich TUI
venom dashboard issues     # list all found issues
venom dashboard tasks      # list all running tasks
venom dashboard events     # tail the event log
```


***

### 4.5 MODULE: Scanner

**Purpose:** Automatically crawl web applications and audit them for vulnerabilities using multiple scanning engines.[^6_17][^6_3]

This is the most complex module. It orchestrates **four sub-engines** to achieve comprehensive coverage.

#### 4.5.1 Sub-engine: Crawler

**Purpose:** Discover all reachable pages, forms, API endpoints, and JavaScript-loaded content.

**Implementation:** Scrapy + scrapy-playwright for browser-rendered crawling.[^6_18][^6_19]

**Capabilities:**

```
- Parse HTML for `<a>`, `<form>`, `<iframe>`, `<script>`, `<link>`, `meta refresh` links
```

- Execute JavaScript via Playwright to discover dynamically loaded routes[^6_19]
- Submit forms with default/intelligent values
- Follow redirect chains
- Parse `robots.txt`, `sitemap.xml`, and `.well-known` paths
- Extract URLs from JavaScript files using regex patterns for common SPA routers (React Router, Vue Router, Angular)
- Handle authentication: replay recorded login macros before crawling
- Respect scope boundaries
- Configurable crawl depth, max pages, max time
- Detect and handle infinite crawl traps (URL normalization, duplicate detection)
- Extract API endpoints from OpenAPI/Swagger JSON files, GraphQL introspection queries, and WSDL/SOAP definitions[^6_17]
- Parse `Link` headers and `Content-Security-Policy` directives for additional URLs

**Data Output:** All discovered URLs and their parameters are added to the Target site map and queued for auditing.

#### 4.5.2 Sub-engine: Passive Scanner

**Purpose:** Analyze observed traffic for issues without sending any additional requests.[^6_20]

**Implementation:** Custom Python module subscribing to `transaction.created`.

**Passive Checks (exhaustive list):**


| Check ID | Check Name | What It Detects |
| :-- | :-- | :-- |
| PS-001 | Missing `Content-Security-Policy` | Absence of CSP header |
| PS-002 | Missing `X-Frame-Options` | Clickjacking risk |
| PS-003 | Missing `X-Content-Type-Options` | MIME sniffing risk |
| PS-004 | Missing `Strict-Transport-Security` | HSTS absence |
| PS-005 | Missing `X-XSS-Protection` | Legacy XSS filter absence |
| PS-006 | Missing `Referrer-Policy` | Referrer leakage |
| PS-007 | Missing `Permissions-Policy` | Browser feature policy absence |
| PS-008 | Insecure cookie flags | Missing `Secure`, `HttpOnly`, `SameSite` attributes |
| PS-009 | Information disclosure in headers | Server version, X-Powered-By, X-AspNet-Version, etc. |
| PS-010 | Information disclosure in response body | Stack traces, SQL errors, debug messages, internal IPs, file paths |
| PS-011 | Mixed content | HTTPS pages loading HTTP resources |
| PS-012 | Cacheable sensitive response | Sensitive pages with permissive `Cache-Control` |
| PS-013 | Cross-domain script include | JavaScript loaded from third-party domains |
| PS-014 | Cross-domain referrer leakage | Sensitive URLs leaked via `Referer` to external domains |
| PS-015 | Email addresses disclosed | Regex match for emails in response bodies |
| PS-016 | Private IP addresses disclosed | Regex match for RFC 1918 addresses |
| PS-017 | HTML comments containing sensitive info | Pattern match for `TODO`, `FIXME`, passwords, credentials in comments |
| PS-018 | Frameable response | Response can be framed (no `X-Frame-Options` or CSP `frame-ancestors`) |
| PS-019 | Insecure CORS configuration | `Access-Control-Allow-Origin: *` or reflected origin |
| PS-020 | Open redirect (passive) | Location header reflecting user input |
| PS-021 | Session token in URL | Session-like tokens appearing in query strings |
| PS-022 | JWT issues | Weak algorithm (`none`, `HS256` with short key), missing expiry, sensitive claims |
| PS-023 | Sensitive data in response | Credit card patterns, SSN patterns, API keys |
| PS-024 | Directory listing | HTML patterns indicating auto-generated directory listings |
| PS-025 | `.git` / `.svn` / `.env` exposure | Common sensitive file patterns in responses |
| PS-026 | TRACE method enabled | Detected via `OPTIONS` response |
| PS-027 | Cookie without path restriction | Cookie set without `Path` attribute |
| PS-028 | Duplicate headers | Multiple instances of security headers (conflicting policies) |
| PS-029 | Subresource Integrity missing | `<script>` and `<link>` tags loading CDN resources without `integrity` attribute |
| PS-030 | Deprecated TLS version | TLS 1.0 or 1.1 detected (from mitmproxy's TLS info) |

#### 4.5.3 Sub-engine: Active Scanner

**Purpose:** Send crafted payloads to each discovered parameter to test for server-side and client-side vulnerabilities.[^6_20]

**Implementation:** Multi-engine approach combining custom Python checks, Wapiti modules, and sqlmap.

**Active Checks (exhaustive list):**


| Check ID | Category | Engine | Description |
| :-- | :-- | :-- | :-- |
| AS-001 | SQL Injection (Error-based) | sqlmap + custom | Inject SQL syntax and detect error messages [^6_10] |
| AS-002 | SQL Injection (Boolean-based blind) | sqlmap | Compare response differences for TRUE/FALSE conditions |
| AS-003 | SQL Injection (Time-based blind) | sqlmap | Inject `SLEEP()` / `WAITFOR DELAY` and measure response time |
| AS-004 | SQL Injection (Union-based) | sqlmap | Attempt `UNION SELECT` to extract data |
| AS-005 | SQL Injection (Stacked queries) | sqlmap | Attempt multiple statements via `;` |
| AS-006 | SQL Injection (Out-of-band) | sqlmap + Interactsh | SQL queries triggering DNS/HTTP to Interactsh |
| AS-007 | XSS (Reflected) | Wapiti `xss` module + custom | Inject scripts and check for reflection in response [^6_10] |
| AS-008 | XSS (Stored/Persistent) | Wapiti `permanentxss` module | Inject payload, then crawl entire site to find where it renders [^6_10] |
| AS-009 | XSS (DOM-based) | DOM Invader module (see 4.10) | Trace source-to-sink in browser JS |
| AS-010 | OS Command Injection | Wapiti `exec` module + custom | Inject `;id`, `|whoami`, backticks, `$()` [^6_10] |
| AS-011 | OS Command Injection (Blind/OOB) | Custom + Interactsh | Command injection triggering DNS lookup to Interactsh |
| AS-012 | Path Traversal | Wapiti `file` module | Inject `../` sequences to read sensitive files [^6_10] |
| AS-013 | Local File Inclusion | Wapiti `file` module | Include local files via `include()`-style functions [^6_10] |
| AS-014 | Remote File Inclusion | Wapiti `file` module | Include external URLs |
| AS-015 | XML External Entity (XXE) | Wapiti `xxe` module + Interactsh | Inject XXE payloads; detect via error messages or OOB [^6_21] |
| AS-016 | Server-Side Request Forgery (SSRF) | Wapiti `ssrf` module + Interactsh | Inject internal/Interactsh URLs and detect interactions [^6_10] |
| AS-017 | LDAP Injection | Wapiti `ldap` module | Error-based and boolean-based LDAP injection [^6_10] |
| AS-018 | XPath Injection | Wapiti module | Inject XPath syntax and detect errors |
| AS-019 | CRLF Injection | Wapiti `crlf` module | Inject `\r\n` in headers [^6_10] |
| AS-020 | Open Redirect | Wapiti `redirect` module | Inject external URLs in redirect parameters [^6_10] |
| AS-021 | CSRF | Wapiti `csrf` module | Detect forms without anti-CSRF tokens [^6_10] |
| AS-022 | Server-Side Template Injection (SSTI) | Custom | Inject `{{7*7}}`, `${7*7}`, `<%= 7*7 %>` and detect `49` in response |
| AS-023 | HTTP Request Smuggling | Custom | Send CL.TE and TE.CL smuggling payloads |
| AS-024 | Host Header Injection | Custom | Inject arbitrary `Host` header and check for reflection/behavior change |
| AS-025 | Web Cache Poisoning | Custom | Inject unkeyed headers and query parameters, check if cached |
| AS-026 | HTTP Parameter Pollution | Custom | Send duplicate parameters with conflicting values |
| AS-027 | Prototype Pollution (Server-side) | Custom | Inject `__proto__`, `constructor.prototype` in JSON bodies |
| AS-028 | Insecure Deserialization | Custom | Java/PHP/Python serialized payloads + Interactsh |
| AS-029 | Log4Shell (CVE-2021-44228) | Wapiti `log4shell` module + Interactsh | Inject `${jndi:ldap://interactsh}` in all parameters [^6_10] |
| AS-030 | Spring4Shell (CVE-2022-22965) | Wapiti `spring4shell` module [^6_10] | Known exploitation pattern |
| AS-031 | Shellshock | Wapiti `shellshock` module [^6_10] | Inject in `User-Agent` and other headers |
| AS-032 | GraphQL Injection | Custom | Introspection queries, batch query abuse, nested query DoS |
| AS-033 | NoSQL Injection | Custom | MongoDB/CouchDB operator injection (`$gt`, `$ne`, `$regex`) |
| AS-034 | CORS Misconfiguration (Active) | Custom | Send requests with varying `Origin` headers and check `ACAO` response |
| AS-035 | HTTP Method Override | Custom | Try `X-HTTP-Method-Override`, `X-Method-Override`, `_method` |
| AS-036 | JWT Attack | Custom | `alg:none`, key confusion (RS256→HS256), brute-force weak secrets |

**Template-Based Scanning (Nuclei Integration):**

In addition to the above custom/Wapiti checks, Nuclei runs its entire template library (9000+ templates) against discovered targets via PyNuclei:[^6_22][^6_9]

```python
from PyNuclei import Nuclei

scanner = Nuclei(nucleiPath="/usr/local/bin/nuclei")
results = scanner.scan(
    host="https://target.com",
    templates=["cves", "vulnerabilities", "misconfiguration", 
               "exposed-panels", "default-logins", "takeovers",
               "technologies", "token-spray", "network", "ssl"],
    rateLimit=150,
    verbose=False
)
```

This covers: known CVEs, exposed admin panels, default credentials, subdomain takeovers, technology-specific vulnerabilities, SSL/TLS issues, and network-level checks.[^6_23][^6_9]

#### 4.5.4 Sub-engine: OAST (Out-of-Band Application Security Testing)

**Purpose:** Detect blind vulnerabilities where the payload effect is not visible in the HTTP response.[^6_3]

**Implementation:** Interactsh by ProjectDiscovery.[^6_24]

**Architecture:**

1. At scan start, register with Interactsh server and obtain a unique subdomain (e.g., `abc123.oast.me`)[^6_25][^6_24]
2. Active scanner checks inject Interactsh URLs into payloads (e.g., `${jndi:ldap://abc123.oast.me}`, `<img src=//abc123.oast.me>`)
3. Background polling task checks Interactsh server every 5 seconds for new interactions
4. When an interaction is detected, correlate it back to the original payload using the correlation ID
5. Generate an `Issue` object with the original injection request and the out-of-band interaction as evidence

**Interaction Types Detected:**

- DNS lookups (any vulnerability that causes DNS resolution)
- HTTP/HTTPS requests (SSRF, blind XSS calling back)
- SMTP connections (email header injection)
- LDAP connections (JNDI injection)

**Self-Hosted Option:**

```bash
# Users can run their own Interactsh server
interactsh-server -domain oast.yourdomain.com -ip YOUR_IP
```

Then configure Venom:

```
venom config set collaborator.server "oast.yourdomain.com"
venom config set collaborator.token "YOUR_AUTH_TOKEN"
```


#### 4.5.5 Scan Configuration

Users can fine-tune scans with these options:

```yaml
scan_config:
  crawl:
    max_depth: 10
    max_pages: 5000
    max_time_minutes: 60
    follow_redirects: true
    submit_forms: true
    use_playwright: true
    login_sequence: "macros/login.json"
    excluded_paths: ["/logout", "/static/*"]
    
  audit:
    passive_checks: all
    active_checks: all
    excluded_checks: ["AS-001"]  # skip specific checks
    insertion_points:
      - url_params
      - body_params
      - cookie_values
      - header_values
      - url_path_segments
      - json_values
      - xml_values
      - multipart_values
    max_requests_per_param: 50
    follow_redirects_on_attack: true
    
  nuclei:
    enabled: true
    templates: ["cves", "vulnerabilities", "misconfiguration"]
    severity_filter: ["critical", "high", "medium"]
    rate_limit: 150
    
  oast:
    enabled: true
    server: "oast.pro"
    poll_interval_seconds: 5
    token: null  # optional for public servers
    
  performance:
    concurrent_requests: 20
    request_delay_ms: 0
    timeout_seconds: 30
    max_retries: 2
```

**CLI Interface:**

```
venom scan --url "https://target.com" --config scan_config.yaml
venom scan --url "https://target.com" --crawl-only
venom scan --url "https://target.com" --audit-only --active
venom scan --url "https://target.com" --nuclei-only --templates cves
venom scan pause|resume|cancel <task_id>
venom scan status <task_id>
venom scan results <task_id> --severity high,critical
```


***

### 4.6 MODULE: Repeater

**Purpose:** Manually craft, modify, and resend individual HTTP requests and inspect responses.[^6_3]

**Implementation:** Custom module using `httpx.AsyncClient`.[^6_7]

**Sub-features:**


| Feature | Implementation Detail |
| :-- | :-- |
| **Send request** | Parse raw HTTP text → `HttpRequest` object → send via `httpx` → display `HttpResponse` |
| **Edit any field** | Full editing of method, URL, headers, body, HTTP version via CLI editor (`$EDITOR`) or inline |
| **Pretty-print response** | Auto-detect content type; format JSON (`json.dumps`), XML (`lxml.etree`), HTML (`beautifulsoup4`) |
| **Raw / hex view** | Display raw bytes or hex dump of request/response |
| **Follow redirects** | Optionally follow redirect chains and display the full chain |
| **HTTP/2 support** | `httpx` with `http2=True` [^6_7] |
| **WebSocket support** | Use `websockets` library for WS message editing and replaying |
| **Send group (race condition testing)** | Send N requests simultaneously using `asyncio.gather()` with zero delay — for testing race conditions |
| **History** | Every sent request/response pair is stored and retrievable |
| **Auto-update content-length** | Recalculate `Content-Length` header after body modifications |
| **Encoding helpers** | Inline URL-encode, Base64-encode, or hex-encode selections |

**CLI Interface:**

```
venom repeater send --from-proxy <transaction_id>
venom repeater send --raw request.txt --target https://target.com
venom repeater edit <repeater_id>           # opens in $EDITOR
venom repeater history
venom repeater send-group --ids 1,2,3,4,5 --parallel   # race condition
```


***

### 4.7 MODULE: Intruder

**Purpose:** Automated, customizable attack engine for fuzzing, brute-forcing, and parameter enumeration.[^6_3]

**Implementation:** Custom module using `asyncio` + `httpx`/`aiohttp` for high-concurrency requests.[^6_8][^6_7]

#### 4.7.1 Attack Types

| Attack Type | Logic | Implementation |
| :-- | :-- | :-- |
| **Sniper** | One payload position at a time; iterate through payload list for each position sequentially | Single `for` loop over positions, inner loop over payloads |
| **Battering Ram** | Same payload inserted into all positions simultaneously | Single loop over payloads; each payload fills all positions |
| **Pitchfork** | Payload lists are iterated in parallel (position 1 gets list 1 item N, position 2 gets list 2 item N) | `zip(list1, list2, ...)` |
| **Cluster Bomb** | All permutations of all payload lists | `itertools.product(list1, list2, ...)` |

#### 4.7.2 Payload Types

| Payload Type | Description |
| :-- | :-- |
| **Simple list** | User-provided wordlist (file or inline) |
| **Numbers** | Range with configurable start, end, step, base (decimal/hex), min integer digits, min fraction digits |
| **Dates** | Date range with configurable format (`strftime`) |
| **Brute forcer** | Character set + min/max length → generates all combinations |
| **Runtime file** | Read payloads from a file at runtime (one per line) |
| **Character frobber** | Take a base string and modify one character at a time through a character set |
| **Username generator** | Take name/email patterns and generate variations (john.doe, j.doe, johnd, etc.) |
| **ECB block shuffler** | For testing ECB-mode encrypted tokens — shuffle 16-byte blocks |
| **Null payloads** | Generate N empty requests (for rate-limit testing, race conditions) |
| **Character substitution** | Replace characters in base strings (e.g., a→@, s→\$, e→3) |
| **Recursive grep** | Extract a value from the previous response and use it as the next payload (e.g., CSRF token chaining) |
| **Extension-generated** | Custom Python function returning an iterator |

#### 4.7.3 Payload Processing Pipeline

Each payload passes through an ordered pipeline of processors before insertion:

1. **Add prefix** — prepend a string
2. **Add suffix** — append a string
3. **Match/replace** — regex or literal substitution
4. **Substring** — extract characters at offset:length
5. **Reverse** — reverse the string
6. **Encode** — URL, HTML, Base64, hex, ASCII hex, Unicode
7. **Decode** — reverse of above
8. **Hash** — MD5, SHA-1, SHA-256, SHA-384, SHA-512
9. **Skip if matches** — drop payload if it matches a regex
10. **Invoke external** — pipe payload through an external command

#### 4.7.4 Result Analysis

| Feature | Implementation |
| :-- | :-- |
| **Grep match** | Flag responses containing specific strings/regex |
| **Grep extract** | Extract specific patterns from responses (e.g., extract CSRF token, username) |
| **Custom columns** | Response status, length, time, error count, word count, line count, regex match count |
| **Sort \& filter** | Sort by any column; filter by status code, length delta, time threshold |
| **Automatic interesting response detection** | Flag responses with unusual length or status code compared to baseline |

**CLI Interface:**

```
venom intruder --request request.txt \
    --positions "§username§:§password§" \
    --attack cluster-bomb \
    --payloads "1:wordlists/users.txt" "2:wordlists/passwords.txt" \
    --processors "1:url_encode" "2:base64_encode" \
    --grep-match "Welcome" \
    --grep-extract "csrf_token=([a-f0-9]+)" \
    --threads 50 \
    --output results.csv
```


***

### 4.8 MODULE: Sequencer

**Purpose:** Statistical analysis of the randomness quality of session tokens and other unpredictable values.[^6_3]

**Implementation:** Custom module using `numpy` and `scipy.stats`.[^6_26][^6_27]

**Sub-features:**

#### 4.8.1 Token Collection

- **Live capture:** Send a request N times (configurable, default 20,000) and extract the token from a specified location (cookie value, header value, response body regex)
- **Manual load:** Import tokens from a file (one per line)


#### 4.8.2 Statistical Tests

| Test | Description | Implementation |
| :-- | :-- | :-- |
| **Character-level frequency analysis** | For each character position, count the frequency of each possible character | `collections.Counter` per position |
| **Character-level transitions** | Analyze how the character at position N relates to position N+1 | Transition matrix calculation |
| **Bit-level monobit test** | Count 0s and 1s in the entire token set; should be approximately equal | NIST SP 800-22 monobit test |
| **Bit-level poker test** | Divide bit stream into m-bit blocks; count block frequencies | Chi-squared goodness-of-fit |
| **Bit-level runs test** | Count consecutive sequences of identical bits; compare to expected distribution | NIST runs test |
| **Bit-level long runs test** | Check for unusually long runs (>26 for 20,000 samples) | Max run length calculation |
| **Bit-level serial test** | Test frequencies of overlapping 2-bit patterns | NIST serial test |
| **Bit-level spectral test** | Discrete Fourier Transform to detect periodic patterns | `numpy.fft.fft` |
| **Shannon entropy** | Calculate bits of entropy per character position | `scipy.stats.entropy` [^6_26] |
| **Overall quality rating** | Aggregate all test results into: Excellent / Reasonable / Poor | Weighted scoring |

**Output:**

```
Token Analysis Report
=====================
Tokens analyzed: 20,000
Token length: 32 characters
Character set: hex (0-9, a-f)

Character-level analysis:
  Position 0: entropy=3.98/4.00 bits — PASS
  Position 1: entropy=3.97/4.00 bits — PASS
  ...

Bit-level analysis:
  Monobit test:       PASS (p=0.482)
  Poker test:         PASS (p=0.371)
  Runs test:          PASS (p=0.529)
  Long runs test:     PASS (max=19, threshold=26)
  Serial test:        PASS (p=0.614)
  Spectral test:      PASS (p=0.298)

Shannon entropy:      127.3 / 128.0 bits

Overall quality:      EXCELLENT
Recommendation:       Token randomness is sufficient for security purposes.
```

**CLI Interface:**

```
venom sequencer capture --request request.txt --extract "Set-Cookie: session=([^;]+)" --samples 20000
venom sequencer analyze --file tokens.txt
venom sequencer report --format html --output token_report.html
```


***

### 4.9 MODULE: Collaborator (OAST)

**Purpose:** Standalone module for generating out-of-band payloads and monitoring interactions, independent of the scanner.[^6_3]

**Implementation:** Interactsh Python client wrapping the ProjectDiscovery Interactsh server.[^6_24][^6_25]

**Sub-features:**


| Feature | Implementation |
| :-- | :-- |
| **Generate payloads** | Register with Interactsh server → receive unique subdomain → generate payload URLs |
| **Poll for interactions** | Background asyncio task polling every N seconds [^6_24] |
| **Interaction types** | DNS, HTTP, HTTPS, SMTP, LDAP — each with full request/response details |
| **Correlation** | Each payload has a unique correlation ID; interactions are mapped back to the specific payload that triggered them [^6_25] |
| **Manual mode** | Generate a payload, copy it, inject it manually, then poll — for testing outside automated scans |
| **Self-hosted server** | Support configuring a private Interactsh server [^6_28] |
| **Clipboard integration** | Auto-copy generated payloads to clipboard |

**CLI Interface:**

```
venom collaborator generate --count 5
venom collaborator poll --watch           # continuous polling
venom collaborator interactions           # list all received interactions
venom collaborator server set "oast.yourdomain.com"
```


***

### 4.10 MODULE: DOM Invader

**Purpose:** Detect DOM-based XSS, prototype pollution, and DOM clobbering vulnerabilities in client-side JavaScript.[^6_3]

**Implementation:** Playwright + CDP + custom JavaScript injection.[^6_1]

**Architecture:**

1. Launch Playwright browser routed through Venom proxy
2. Inject a monitoring script via `page.add_init_script()` before any page JS executes
3. The injected script hooks all dangerous DOM sinks and reports back via `window.__venom_sink_reports`
4. Playwright reads the reports via `page.evaluate()`

**Hooked DOM Sinks:**


| Sink Category | Specific Sinks |
| :-- | :-- |
| **HTML injection** | `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `document.writeln` |
| **JavaScript execution** | `eval`, `Function()`, `setTimeout(string)`, `setInterval(string)` |
| **URL-based** | `location`, `location.href`, `location.assign()`, `location.replace()`, `window.open()` |
| **Resource loading** | `script.src`, `iframe.src`, `img.src`, `link.href`, `object.data` |
| **jQuery-specific** | `$.html()`, `$.append()`, `$.prepend()`, `$.after()`, `$.before()`, `$.replaceWith()` |
| **Event handlers** | `onload`, `onerror`, `onclick`, etc. set via `setAttribute()` |

**Sources Tracked:**


| Source | Description |
| :-- | :-- |
| `location.search` | URL query string |
| `location.hash` | URL fragment |
| `location.pathname` | URL path |
| `document.cookie` | Cookies |
| `document.referrer` | Referrer |
| `window.name` | Window name |
| `postMessage` data | Cross-origin messages |
| `localStorage` / `sessionStorage` | Web storage |
| `URL` / `URLSearchParams` | Modern URL API |

**Prototype Pollution Detection:**

1. Inject a canary property on `Object.prototype` via URL parameters (`__proto__[canary]=polluted`)
2. Check if `({}).canary === "polluted"` evaluates to true
3. If yes, escalate — trace which code path triggers the pollution

**DOM Clobbering Detection:**

1. Inject HTML with `id` or `name` attributes matching DOM API names
2. Check if `document.getElementById` or named property access overrides expected values

**CLI Interface:**

```
venom dom-invader scan --url "https://target.com/page"
venom dom-invader scan --url "https://target.com/page" --check prototype-pollution
venom dom-invader sinks --url "https://target.com/page"     # list all sinks found
venom dom-invader trace --source "location.hash" --sink "innerHTML"
```


***

### 4.11 MODULE: Clickbandit

**Purpose:** Generate clickjacking proof-of-concept HTML pages.[^6_3]

**Implementation:** Playwright records user clicks → custom Python generates HTML with invisible iframe overlay.

**Workflow:**

1. Launch Playwright in headed mode pointing to target URL
2. User clicks on the target page; each click's coordinates and target element are recorded
3. On completion, generate an HTML file with:
    - An invisible `<iframe>` pointing to the target URL with `opacity: 0`
    - Visible decoy content positioned so the user's click hits the invisible iframe at the recorded coordinates
4. Export as `.html` file

**CLI Interface:**

```
venom clickbandit record --url "https://target.com/transfer"
venom clickbandit generate --recording clicks.json --output poc.html
```


***

### 4.12 MODULE: Engagement Tools

**Purpose:** Additional utilities accessible for deeper analysis during a penetration test.[^6_29]

#### 4.12.1 Content Discovery (Directory Brute-Forcer)

**Implementation:** Custom async module using `httpx` with wordlists.

**Features:**

- Default wordlists: `raft-large-directories.txt`, `raft-large-files.txt`, `common.txt`
- Custom wordlists support
- Extension bruteforcing (`.php`, `.asp`, `.jsp`, `.bak`, `.old`, `.swp`)
- Recursive discovery (when a new directory is found, brute-force inside it)
- Smart filtering: auto-calibrate by detecting the "not found" response pattern and filtering it out
- Configurable status code filters, response size filters
- Concurrent requests with configurable threads[^6_29]

```
venom discover --url "https://target.com" --wordlist common.txt --extensions php,html,js --threads 50
```


#### 4.12.2 Find References

Search all stored traffic for references to a given URL, parameter, or string.[^6_29]

```
venom find-references --url "https://target.com/api/secret"
venom find-references --string "api_key"
```


#### 4.12.3 Target Analyzer

Analyze the attack surface and estimate testing effort.[^6_29]

```
venom analyze-target --host "target.com"
# Output: N unique URLs, M parameters, K forms, estimated scan time, technology stack
```


#### 4.12.4 Generate CSRF PoC

Take an HTTP request and generate an auto-submitting HTML form.[^6_29]

```
venom csrf-poc --from-proxy <transaction_id> --output csrf_poc.html
```


#### 4.12.5 Schedule Task

Schedule any Venom command to run at a specific time or interval.[^6_29]

```
venom schedule --at "2026-02-19T02:00:00" -- venom scan --url "https://target.com"
venom schedule --every 24h -- venom scan --url "https://target.com" --config nightly.yaml
```


***

### 4.13 MODULE: Decoder

**Purpose:** Encode, decode, and hash data in various formats.[^6_3]

**Implementation:** Python standard library + `hashlib`.

**Supported Transformations:**


| Category | Formats |
| :-- | :-- |
| **Encoding** | URL encoding, HTML entities, Base64, ASCII hex, Hex, Octal, Binary, Gzip, Unicode escape, UTF-7 |
| **Decoding** | All of the above (reverse) |
| **Hashing** | MD5, SHA-1, SHA-224, SHA-256, SHA-384, SHA-512, SHA3-256, SHA3-512, NTLM, bcrypt |
| **Smart decode** | Auto-detect encoding layers and decode recursively (e.g., Base64 → URL decode → reveal payload) |
| **JWT decode** | Split header.payload.signature, Base64url-decode each part, pretty-print JSON |

**CLI Interface:**

```
venom decode base64 "SGVsbG8gV29ybGQ="
venom encode url "hello world&foo=bar"
venom hash sha256 "password123"
venom decode smart "JTNDc2NyaXB0JTNFYWxlcnQoMSklM0MlMkZzY3JpcHQlM0U="
venom decode jwt "eyJhbGciOiJIUzI1NiJ9.eyJ1c2VyIjoiYWRtaW4ifQ.signature"
```


***

### 4.14 MODULE: Comparer

**Purpose:** Visual diff between two HTTP messages or arbitrary data items.[^6_3]

**Implementation:** Python `difflib`.[^6_30]

**Sub-features:**


| Feature | Implementation |
| :-- | :-- |
| **Word-level diff** | `difflib.ndiff()` with word tokenization |
| **Line-level diff** | `difflib.unified_diff()` |
| **Byte-level diff** | Hex dump comparison with highlighted differences |
| **Side-by-side view** | Terminal-based two-column display using `rich.columns` |
| **Summary** | Count of additions, deletions, modifications |

**CLI Interface:**

```
venom compare --left <transaction_id_1> --right <transaction_id_2>
venom compare --left response1.txt --right response2.txt --mode bytes
```


***

### 4.15 MODULE: Logger

**Purpose:** Record all HTTP traffic generated by all Venom modules.[^6_3]

**Implementation:** Subscribes to `transaction.created` event; stores all traffic in SQLite with rich filtering.

**Filters:**

- By source tool (proxy, repeater, intruder, scanner)
- By HTTP method, status code, MIME type, URL pattern
- By response size, response time
- By annotation/tag
- Custom filter expressions (Python lambda)

**CLI Interface:**

```
venom logger tail                          # live stream
venom logger search "password" --tool proxy
venom logger filter "status:403 AND tool:intruder"
venom logger export --format har --output traffic.har
```


***

### 4.16 MODULE: Inspector

**Purpose:** Structured breakdown and inline editing of HTTP messages.[^6_3]

**Implementation:** Custom parser that decomposes HTTP messages into structured components.

**Parsed Components:**

- Request: method, URL (scheme, host, port, path, query params), headers, cookies, body (form params / JSON / XML / multipart)
- Response: status line, headers, cookies set, body
- Multi-layer decoding: automatically detects and decodes Base64, URL encoding, HTML entities within parameter values

**CLI Interface:**

```
venom inspect <transaction_id>
venom inspect <transaction_id> --params      # show all parameters
venom inspect <transaction_id> --cookies     # show all cookies with decoded values
```


***

### 4.17 MODULE: Organizer

**Purpose:** Save and annotate HTTP messages for later review.[^6_3]

**Implementation:** SQLite table with annotations, color tags, and notes linked to `HttpTransaction` IDs.

**CLI Interface:**

```
venom organizer add <transaction_id> --note "Possible IDOR - test with different user"
venom organizer add <transaction_id> --tag critical --color red
venom organizer list
venom organizer search --tag critical
```


***

### 4.18 MODULE: Search

**Purpose:** Full-text search across all captured traffic.[^6_3]

**Implementation:** SQLite FTS5 (Full-Text Search) on request and response bodies/headers.

**CLI Interface:**

```
venom search "password" --in request_body
venom search "Set-Cookie" --in response_headers --tool proxy
venom search "admin" --regex --scope-only
```


***

### 4.19 MODULE: Session Handling \& Macros

**Purpose:** Maintain valid authenticated sessions during scanning and automated testing.[^6_31]

**Implementation:** Custom module using Playwright for recording and `httpx` for replay.

**Sub-features:**


| Feature | Implementation |
| :-- | :-- |
| **Macro recording** | Use Playwright in headed mode to record a login sequence; export as JSON list of `HttpRequest` objects |
| **Macro replay** | Before each scanner/intruder request, replay the macro to obtain fresh session tokens |
| **Session validation** | Define a rule to detect invalid sessions (e.g., "if response contains 'Please login'" or "if status is 302 to /login") |
| **Cookie jar** | Central cookie store shared across all tools; automatically updated from `Set-Cookie` headers |
| **Session handling rules** | Ordered list of rules: "If URL matches X, use macro Y and extract cookie Z" |
| **Token extraction** | Extract CSRF tokens, session IDs, or other dynamic values from macro responses and inject into subsequent requests |

**CLI Interface:**

```
venom macro record --name "admin-login" --url "https://target.com/login"
venom macro list
venom macro replay --name "admin-login"
venom session rules add --match "*.target.com/*" --macro "admin-login" --validate "status!=302"
venom session cookie-jar show
```


***

### 4.20 MODULE: Reporting

**Purpose:** Generate professional vulnerability reports from scan results.

**Implementation:** Jinja2 templates rendering HTML, XML, JSON, CSV, and Markdown reports.

**Report Contents:**

- Executive summary (issue counts by severity)
- Detailed findings (each issue with title, description, severity, confidence, CWE, evidence, remediation)
- Request/response evidence for each finding
- Target information (scope, technologies, site map statistics)
- Scan configuration used
- Appendices (full list of URLs crawled, parameters tested)

**CLI Interface:**

```
venom report generate --scan <scan_id> --format html --output report.html
venom report generate --scan <scan_id> --format xml --output report.xml
venom report generate --scan <scan_id> --format json --output report.json
venom report generate --scan <scan_id> --format markdown --output report.md
```


***

## 5. Extensibility \& Plugin System

### 5.1 Plugin Architecture

Every Venom module is itself a plugin. Third-party plugins follow the same interface.[^6_32]

**Plugin Interface:**

```python
from venom.plugin import VenomPlugin, hookimpl

class MyPlugin(VenomPlugin):
    name = "my-plugin"
    version = "1.0.0"
    description = "A custom Venom plugin"
    
    @hookimpl
    def on_transaction_created(self, transaction: HttpTransaction):
        """Called for every new HTTP transaction."""
        pass
    
    @hookimpl
    def on_scan_started(self, scan_config: ScanConfig):
        """Called when a scan starts."""
        pass
    
    @hookimpl
    def register_active_checks(self) -> list[ActiveCheck]:
        """Register custom active scan checks."""
        return [MyCustomSQLiCheck()]
    
    @hookimpl
    def register_passive_checks(self) -> list[PassiveCheck]:
        """Register custom passive scan checks."""
        return [MyCustomHeaderCheck()]
    
    @hookimpl
    def register_payload_generators(self) -> list[PayloadGenerator]:
        """Register custom Intruder payload generators."""
        return [MyCustomPayloadGen()]
    
    @hookimpl
    def register_cli_commands(self) -> list[click.Command]:
        """Register custom CLI commands."""
        return [my_custom_command]
```

**Plugin Discovery:** Plugins are discovered via Python entry points (`pyproject.toml`):

```toml
[project.entry-points."venom.plugins"]
my-plugin = "my_package:MyPlugin"
```


### 5.2 BCheck Equivalent (VenomChecks)

A simple DSL for writing custom scan checks without full Python plugins:

```yaml
# checks/custom-api-key-leak.yaml
name: "API Key in Response"
type: passive
severity: high
confidence: firm
description: "Response contains an API key pattern"
match:
  response_body:
    regex: "(api[_-]?key|apikey|api[_-]?secret)[\"']?\\s*[:=]\\s*[\"']?[a-zA-Z0-9]{20,}"
cwe: 200
remediation: "Remove API keys from client-facing responses. Use server-side proxy for API calls."
```

Active check DSL:

```yaml
name: "Custom Header Injection"
type: active
severity: medium
insertion_points: [header_values]
payloads:
  - "injected\r\nX-Injected: true"
match:
  response_headers:
    contains: "X-Injected: true"
cwe: 113
```


***

## 6. MCP Server (AI Agent Interface)

**Purpose:** Expose all Venom tools to LLM-based AI agents via the Model Context Protocol.[^6_2][^6_11][^6_4]

**Implementation:** Python MCP server using the `mcp` SDK.

**Exposed Tools:**


| MCP Tool Name | Maps To | Description |
| :-- | :-- | :-- |
| `venom_proxy_history` | Logger/Proxy | Retrieve HTTP history with filters |
| `venom_send_request` | Repeater | Send an HTTP request and return the response |
| `venom_fuzz` | Intruder | Fuzz a parameter with a wordlist |
| `venom_scan_url` | Scanner | Launch a scan against a URL |
| `venom_get_issues` | Dashboard | Retrieve found vulnerabilities |
| `venom_decode` | Decoder | Decode/encode data |
| `venom_compare` | Comparer | Diff two responses |
| `venom_search_traffic` | Search | Full-text search across traffic |
| `venom_sitemap` | Target | Retrieve the site map tree |
| `venom_analyze_token` | Sequencer | Analyze token randomness |
| `venom_generate_oast_payload` | Collaborator | Generate an Interactsh payload |
| `venom_check_oast` | Collaborator | Poll for OAST interactions |
| `venom_dom_scan` | DOM Invader | Scan a page for DOM-based vulnerabilities |
| `venom_discover_content` | Engagement | Brute-force directories |
| `venom_generate_csrf_poc` | Engagement | Generate CSRF PoC |
| `venom_generate_report` | Reporting | Generate a vulnerability report |

**MCP Server Setup:**

```python
from venom.mcp import VenomMCPServer

server = VenomMCPServer(
    venom_project="./my_project.venom",
    transport="stdio"  # or "sse" for HTTP
)
server.run()
```

**Example AI Agent Interaction:**

```
Agent → venom_scan_url(url="https://target.com", config="quick")
Agent → venom_get_issues(severity="high,critical")
Agent → venom_send_request(method="GET", url="https://target.com/admin", headers={"Cookie": "session=abc"})
Agent → venom_decode(input="SGVsbG8=", encoding="base64")
```


***

## 7. Project \& Configuration Management

### 7.1 Project Files

All data is stored in a single SQLite database file (`.venom`):

```
my_project.venom (SQLite database)
├── transactions        (all HTTP request/response pairs)
├── ws_transactions     (WebSocket messages)
├── site_map_nodes      (target site map)
├── parameters          (discovered parameters)
├── issues              (found vulnerabilities)
├── scan_tasks          (scan history and configuration)
├── annotations         (user notes and tags)
├── macros              (recorded login sequences)
├── session_rules       (session handling configuration)
├── intruder_results    (attack results)
├── sequencer_results   (token analysis results)
├── collaborator_payloads (OAST payloads and interactions)
├── config              (project settings)
└── fts_index           (full-text search index)
```

**CLI Interface:**

```
venom project create my_project
venom project open my_project.venom
venom project export --format har --output all_traffic.har
venom project import --format har --input external_traffic.har
venom project stats
```


### 7.2 Configuration Hierarchy

```
Defaults (built-in)
  └── User config (~/.config/venom/config.yaml)
       └── Project config (./my_project.venom → config table)
            └── CLI flags (highest priority)
```


### 7.3 Settings Categories

```yaml
# ~/.config/venom/config.yaml

proxy:
  listen_host: "127.0.0.1"
  listen_port: 8080
  intercept: false
  upstream_proxy: null
  socks_proxy: null
  ssl_verify: false
  client_cert: null
  
connections:
  timeout: 30
  max_retries: 2
  follow_redirects: true
  max_redirects: 10
  dns_resolution: system  # or custom mapping
  hostname_overrides: {}
  
tls:
  min_version: "TLSv1.2"
  client_certificates: {}
  verify_server_certs: false
  
browser:
  headless: true
  executable_path: null  # auto-detect
  viewport: [1920, 1080]
  user_agent: null  # auto
  
scanner:
  max_concurrent_requests: 20
  request_delay_ms: 0
  nuclei_path: "/usr/local/bin/nuclei"
  sqlmap_path: "/usr/local/bin/sqlmap"
  interactsh_server: "oast.pro"
  
intruder:
  max_concurrent_requests: 100
  request_delay_ms: 0
  max_retries: 0
  
display:
  theme: "dark"
  timestamp_format: "ISO8601"
  truncate_body_at: 10000
  
hotkeys:
  send_to_repeater: "ctrl+r"
  send_to_intruder: "ctrl+i"
  toggle_intercept: "ctrl+t"
  
plugins:
  enabled: ["*"]
  disabled: []
  plugin_dir: "~/.config/venom/plugins/"
```


***

## 8. Technology Stack

| Component | Technology | License | Role |
| :-- | :-- | :-- | :-- |
| **Language** | Python 3.11+ | — | Core language |
| **Proxy engine** | mitmproxy 11.x | MIT | HTTP/HTTPS/WS interception [^6_6] |
| **HTTP client** | httpx 0.27+ | BSD | Repeater, Intruder, Scanner HTTP requests [^6_7] |
| **High-concurrency HTTP** | aiohttp 3.x | Apache 2.0 | Intruder bulk requests [^6_8] |
| **Browser automation** | Playwright 1.x | Apache 2.0 | Crawling, DOM Invader, Clickbandit [^6_1] |
| **Web crawler** | Scrapy 2.x + scrapy-playwright | BSD | Content discovery, link extraction [^6_18] |
| **Active scanner** | Wapiti 3.x | GPL-2.0 | SQLi, XSS, RCE, LFI, RFI, XXE, SSRF, CRLF [^6_10] |
| **SQL injection** | sqlmap 1.x | GPL-2.0 | Deep SQL injection testing |
| **Template scanner** | Nuclei 3.x (binary) + PyNuclei | MIT | CVE scanning, misconfig, exposed panels [^6_9] |
| **OAST server** | Interactsh (binary) + Python client | MIT | Out-of-band vulnerability detection [^6_24] |
| **Database** | SQLite 3 (via `aiosqlite`) | Public Domain | Project data storage |
| **Full-text search** | SQLite FTS5 | Public Domain | Traffic search |
| **CLI framework** | Click + rich + prompt_toolkit | BSD | Terminal interface |
| **MCP server** | mcp Python SDK | MIT | AI agent interface [^6_4] |
| **REST API** | FastAPI + uvicorn | MIT | External tool integration |
| **Reporting** | Jinja2 | BSD | Report generation |
| **Statistics** | numpy + scipy | BSD | Sequencer analysis [^6_26] |
| **Diff engine** | difflib (stdlib) | PSF | Comparer [^6_30] |
| **HTML parsing** | BeautifulSoup4 + lxml | MIT / BSD | Response parsing, link extraction |
| **Encoding/hashing** | hashlib, base64, urllib.parse (stdlib) | PSF | Decoder |


***

## 9. Development Phases

### Phase 1: Foundation (Weeks 1–6)

- Unified data model (`HttpRequest`, `HttpResponse`, `HttpTransaction`, `Issue`)
- SQLite project database with schema migrations
- Async event bus
- Plugin system with hook-based registration
- CLI skeleton with `click` + `rich`
- Configuration management (user + project settings)


### Phase 2: Core Proxy \& Browser (Weeks 7–12)

- mitmproxy embedding with custom addons
- Intercept, forward, drop, edit workflow
- HTTP/WebSocket history storage
- Match \& replace rules engine
- Playwright browser launch with auto-proxy configuration
- CDP integration for JS execution and DOM access
- Scope management


### Phase 3: Manual Testing Tools (Weeks 13–18)

- Repeater (send, edit, pretty-print, HTTP/2, WebSocket)
- Intruder (all 4 attack types, all payload generators, processing pipeline, result analysis)
- Decoder (all encodings, hashing, smart decode, JWT)
- Comparer (word, line, byte diffs)
- Inspector (structured message parsing)


### Phase 4: Automated Scanning (Weeks 19–30)

- Crawler (Scrapy + Playwright, form submission, JS execution, SPA support)
- Passive scanner (all 30 checks)
- Active scanner (all 36 checks, custom engine)
- Wapiti integration (import as library, feed results into Issue objects)
- sqlmap integration (subprocess with JSON output parsing)
- Nuclei integration via PyNuclei (template scanning)
- Interactsh integration (payload generation, polling, correlation)
- Scan configuration and task management


### Phase 5: Advanced Tools (Weeks 31–38)

- DOM Invader (Playwright + CDP + JS injection, sink hooking, source tracing, prototype pollution)
- Clickbandit (Playwright recording + HTML generation)
- Sequencer (token collection, all statistical tests)
- Session handling (macro recording, replay, cookie jar, session rules)
- Engagement tools (content discovery, find references, target analyzer, CSRF PoC, scheduler)


### Phase 6: Integration \& Polish (Weeks 39–44)

- MCP server (all tools exposed as MCP tools)
- REST API (FastAPI endpoints mirroring CLI)
- Reporting engine (HTML, XML, JSON, Markdown templates)
- Logger with FTS5 search
- Organizer (annotations, tags, notes)
- Project import/export (HAR, Burp XML)
- Full-text search across all traffic


### Phase 7: Testing \& Hardening (Weeks 45–52)

- Test against OWASP WebGoat, DVWA, Juice Shop, HackTheBox targets
- Compare detection rates against Burp Suite Professional
- Performance benchmarking (requests/second, memory usage, scan time)
- Plugin API documentation
- User documentation and tutorials
- CI/CD pipeline with automated regression tests

***

## 10. Testing Strategy

### 10.1 Unit Tests

- Every module has isolated unit tests using `pytest`
- Mock external services (mitmproxy, Playwright, Interactsh) for deterministic tests
- Target: 90%+ code coverage


### 10.2 Integration Tests

- Run full proxy → scanner → reporting pipeline against a local DVWA instance
- Verify that known vulnerabilities in DVWA/WebGoat are detected
- Test plugin loading, event bus propagation, and cross-module communication


### 10.3 Detection Accuracy Tests

- Maintain a benchmark suite of known-vulnerable applications
- For each active check, verify detection against at least 3 different vulnerability implementations
- Track false positive rate and false negative rate per check
- Compare results against Burp Suite Professional output (if available for benchmarking)


### 10.4 Performance Tests

- Intruder: benchmark requests/second at 10, 50, 100, 500 concurrent connections
- Scanner: measure time to complete a full scan of DVWA
- Proxy: measure latency overhead per request
- Memory: ensure project files of 100,000+ transactions don't cause OOM

***

## 11. Licensing Considerations

| Dependency | License | Implication |
| :-- | :-- | :-- |
| mitmproxy | MIT | No restrictions |
| Wapiti | GPL-2.0 | If imported as library, Venom must be GPL-2.0 |
| sqlmap | GPL-2.0 | If called as subprocess, no copyleft obligation — |

<span style="display:none">[^6_33][^6_34][^6_35][^6_36][^6_37][^6_38][^6_39][^6_40][^6_41][^6_42][^6_43][^6_44][^6_45][^6_46][^6_47][^6_48][^6_49][^6_50][^6_51][^6_52][^6_53][^6_54]</span>

<div align="center">⁂</div>

[^6_1]: https://www.thegreenreport.blog/articles/supercharging-playwright-tests-with-chrome-devtools-protocol/supercharging-playwright-tests-with-chrome-devtools-protocol.html

[^6_2]: https://www.iamdave.ai/blog/top-10-model-context-protocol-use-cases-complete-guide-for-2025/

[^6_3]: https://portswigger.net/burp/documentation/desktop/tools

[^6_4]: https://modelcontextprotocol.io/specification/2025-06-18/server/tools

[^6_5]: https://docs.mitmproxy.org/stable/addons/overview/

[^6_6]: https://www.mitmproxy.org

[^6_7]: https://oneuptime.com/blog/post/2026-02-03-python-httpx-async-requests/view

[^6_8]: https://miguel-mendez-ai.com/2024/10/20/aiohttp-vs-httpx

[^6_9]: https://pypi.org/project/PyNuclei/

[^6_10]: https://github.com/wapiti-scanner/wapiti

[^6_11]: https://us.pycon.org/2025/schedule/presentation/3/

[^6_12]: https://www.youtube.com/watch?v=Y6p5AhZjmFc

[^6_13]: https://stackoverflow.com/questions/79385460/how-to-interact-with-mitmproxy-from-inside-python-program

[^6_14]: https://docs.mitmproxy.org/stable/addons/examples/

[^6_15]: https://github.com/mitmproxy/mitmproxy/blob/main/CHANGELOG.md

[^6_16]: https://www.evolvesecurity.com/blog-posts/tools-of-the-trade-taming-burp-suite

[^6_17]: https://portswigger.net/burp/pro/features

[^6_18]: https://www.trickster.dev/post/using-scrapy-playwright-for-integrating-browser-automation-with-scrapy/

[^6_19]: https://www.browserstack.com/guide/scrapy-playwright

[^6_20]: https://www.vaadata.com/blog/introduction-to-burp-suite-the-tool-dedicated-to-web-application-security/

[^6_21]: https://www.kali.org/tools/wapiti/

[^6_22]: https://projectdiscovery.io/blog/ultimate-nuclei-guide

[^6_23]: https://orca.security/resources/blog/using-nuclei-templates-for-vulnerability-scanning/

[^6_24]: https://github.com/projectdiscovery/interactsh

[^6_25]: https://blacklanternsecurity.github.io/bbot/Stable/dev/helpers/interactsh/

[^6_26]: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.entropy.html

[^6_27]: https://www.geeksforgeeks.org/machine-learning/how-to-compute-entropy-using-scipy/

[^6_28]: https://docs.projectdiscovery.io/opensource/interactsh/server

[^6_29]: https://portswigger.net/burp/documentation/desktop/tools/engagement-tools

[^6_30]: https://docs.python.org/3/library/difflib.html

[^6_31]: https://portswigger.net/burp/documentation/desktop/settings/project

[^6_32]: https://portswigger.net/burp/documentation/desktop/extend-burp

[^6_33]: https://docs.mitmproxy.org/stable/addons-api/

[^6_34]: https://docs.mitmproxy.org/stable/addons/api-changelog/

[^6_35]: https://stackoverflow.com/questions/79582148/how-to-avoid-detection-when-using-cdp-chrome-devtools-protocol-with-playwright

[^6_36]: https://raw.githubusercontent.com/mitmproxy/mitmproxy/master/CHANGELOG.md

[^6_37]: https://dzone.com/articles/getting-started-with-playwright-for-testing

[^6_38]: https://dzlab.github.io/genai/2025/06/07/mitmproxy-zed/

[^6_39]: https://app.interactsh.com

[^6_40]: https://wapiti.sourceforge.io/wapiti.1.html

[^6_41]: https://wapiti-scanner.github.io

[^6_42]: https://latesthackingnews.com/2018/10/18/wapiti-the-black-box-vulnerability-scanner-for-web-applications/

[^6_43]: https://manpages.ubuntu.com/manpages/jammy/man1/wapiti.1.html

[^6_44]: https://www.bugcrowd.com/blog/the-ultimate-beginners-guide-to-nuclei/

[^6_45]: https://www.twilio.com/en-us/blog/asynchronous-http-requests-in-python-with-httpx-and-asyncio

[^6_46]: https://www.hackercoolmagazine.com/complete-guide-to-wapiti/

[^6_47]: https://github.com/wapiti-scanner/wapiti/wiki/Basic-usage

[^6_48]: https://stackoverflow.com/questions/79646075/difflib-sequencematcher-suddenly-returns-different-similarity-ratio-without-code

[^6_49]: https://www.youtube.com/watch?v=S2-GXFcSV2A

[^6_50]: https://docs.scipy.org/doc/scipy-1.15.3/release/1.11.0-notes.html

[^6_51]: https://www.geeksforgeeks.org/python/compare-sequences-in-python-using-dfflib-module/

[^6_52]: https://github.com/scrapy-plugins/scrapy-playwright

[^6_53]: https://www.youtube.com/watch?v=4CiK82DWaRg

[^6_54]: https://docs.scrapy.org/en/latest/topics/dynamic-content.html


---

# continue

Continuing the PRD from Section 11 where it was cut off.

***

## 11. Licensing Considerations (continued)

| Dependency | License | Implication |
| :-- | :-- | :-- |
| mitmproxy | MIT | No restrictions — can be used freely in any project [^7_1] |
| Wapiti | GPL-2.0 | **If imported as a Python library, your entire project must be GPL-2.0** when distributed [^7_2][^7_3] |
| sqlmap | GPL-2.0 | Same copyleft concern if imported directly [^7_2] |
| Nuclei | MIT | No restrictions — called as subprocess anyway |
| Interactsh | MIT | No restrictions [^7_4] |
| Playwright | Apache 2.0 | No restrictions |
| Scrapy | BSD | No restrictions |
| scrapy-playwright | BSD | No restrictions |
| httpx | BSD | No restrictions |
| aiohttp | Apache 2.0 | No restrictions |
| numpy / scipy | BSD | No restrictions |
| FastAPI | MIT | No restrictions |
| Jinja2 | BSD | No restrictions |
| Click | BSD | No restrictions |
| Rich | MIT | No restrictions |
| prompt_toolkit | BSD | No restrictions |
| BeautifulSoup4 | MIT | No restrictions |
| lxml | BSD | No restrictions |
| PyNuclei | MIT | No restrictions [^7_5] |

### 11.1 GPL Strategy

The two GPL-2.0 dependencies (Wapiti and sqlmap) create a critical licensing decision. In Python, importing a GPL-licensed module is generally considered equivalent to "linking" and triggers the copyleft obligation — meaning your entire project must also be distributed under GPL-2.0.[^7_2][^7_6]

**Option A: Accept GPL-2.0 for the entire project**

This is the simplest approach. Distribute Venom under GPL-2.0. Since the project is open source anyway, this is consistent with the philosophy. The downside is that anyone who forks the project for commercial purposes must also distribute their source code under GPL-2.0.[^7_3]

**Option B: Isolate GPL components behind subprocess boundaries**

If you call Wapiti and sqlmap as **separate processes** (via `subprocess.Popen()` or similar) rather than importing their Python modules directly, the copyleft obligation is substantially weaker. The FSF's position is that separate programs communicating through pipes, sockets, or command-line arguments do not constitute a "derivative work". This lets the core Venom framework remain under a permissive license (MIT or Apache 2.0).[^7_7][^7_8]

**Implementation for Option B:**

```python
# Instead of: from wapiti import WapitiScanner  (triggers GPL)
# Do this:

import subprocess, json

def run_wapiti_scan(target_url: str, scope: str) -> list[dict]:
    """Call wapiti as a separate process, parse JSON output."""
    result = subprocess.run(
        ["wapiti", "-u", target_url, "-s", scope, 
         "-f", "json", "-o", "/tmp/wapiti_output.json"],
        capture_output=True, text=True, timeout=3600
    )
    with open("/tmp/wapiti_output.json") as f:
        return json.load(f)

def run_sqlmap_scan(target_url: str, params: dict) -> list[dict]:
    """Call sqlmap as a separate process, parse JSON output."""
    result = subprocess.run(
        ["sqlmap", "-u", target_url, "--batch", 
         "--output-dir=/tmp/sqlmap_output", "--forms",
         "--level=5", "--risk=3", "--json"],
        capture_output=True, text=True, timeout=3600
    )
    # Parse sqlmap's output directory structure
    return parse_sqlmap_output("/tmp/sqlmap_output")
```

**Recommendation:** Use **Option B** (subprocess isolation). This gives you maximum licensing flexibility. The core Venom library is MIT-licensed, and GPL tools are treated as optional, externally-installed dependencies that users bring themselves. This is the same model used by many security distributions (Kali Linux ships GPL tools alongside permissive-license tools without the OS itself becoming GPL).

### 11.2 Redistribution Policy

- Venom's core code: **MIT License**
- Wapiti/sqlmap: **not bundled** — documented as optional external dependencies that users install separately
- Nuclei/Interactsh binaries: **not bundled** — users download from ProjectDiscovery
- All other dependencies: MIT/BSD/Apache — bundled safely via `pip install`


### 11.3 Attribution Requirements

Even MIT and BSD licenses require attribution. Maintain a `THIRD_PARTY_LICENSES` file listing every dependency, its license text, and copyright holder. Auto-generate this file using a tool like `pip-licenses`.

***

## 12. Security Considerations for the Tool Itself

A security testing tool that is itself insecure would be catastrophic. This section defines the threat model for Venom itself.

### 12.1 Threat Model

| Threat | Description | Mitigation |
| :-- | :-- | :-- |
| **Malicious target response exploiting Venom** | A target sends a crafted response (e.g., a billion-byte body, recursive XML, zip bombs) designed to crash or exploit Venom | Enforce response size limits (default 10MB). Use `defusedxml` instead of `lxml` for XML parsing. Set decompression limits. |
| **Proxy credential theft** | If Venom's proxy is exposed on 0.0.0.0, attackers on the same network could route traffic through it | Default listen address is `127.0.0.1`. Display a warning if user binds to `0.0.0.0`. Optionally require proxy authentication. |
| **Project file theft** | The `.venom` SQLite file contains all captured traffic including credentials | Support optional encryption of the project file using `sqlcipher`. Warn users about sensitive data at project creation. |
| **Interactsh data leakage** | Payloads sent to a public Interactsh server could be logged | Recommend self-hosted Interactsh for sensitive assessments. Document the data exposure risk of public servers [^7_9]. |
| **Plugin supply chain attack** | A malicious third-party plugin could exfiltrate data or execute arbitrary code | Plugins run in the same process (necessary for performance). Implement a plugin signing mechanism. Maintain a curated "verified plugins" registry. Display a warning when loading unsigned plugins. |
| **Command injection via user input** | If user-supplied values (URLs, headers) are passed unsafely to subprocess calls (sqlmap, wapiti, nuclei) | Use list-based `subprocess.run()` (never `shell=True`). Validate and sanitize all user inputs before passing to external commands. |
| **TLS downgrade** | Venom's MITM proxy terminates TLS; if misconfigured, it could silently downgrade security | Default `min_version` to TLS 1.2. Log warnings when TLS 1.0/1.1 is encountered. Never offer SSLv3. |
| **Sensitive data in logs** | Debug logs may contain passwords, tokens, or session IDs | Implement a redaction filter that masks common sensitive patterns (Authorization headers, passwords, tokens) in log output. Allow user-configurable redaction rules. |
| **Denial-of-service against Venom** | Running Intruder at max concurrency against a slow target could exhaust local memory/file descriptors | Implement connection pooling with configurable limits. Monitor memory usage and auto-throttle when approaching limits. Set `ulimit`-aware defaults. |

### 12.2 Secure Defaults

- Proxy listens on `127.0.0.1:8080` only
- TLS verification is disabled (necessary for MITM) but a clear banner is shown at startup
- Maximum response body size: 10 MB
- Maximum crawl depth: 10
- Maximum concurrent connections: 20 (scanner), 100 (intruder)
- Subprocess timeout: 3600 seconds (1 hour)
- Project files are not encrypted by default (for performance) but encryption is a one-flag option
- All external tool paths are validated at startup (no arbitrary binary execution)


### 12.3 Dependency Security

- Run `pip-audit` in CI/CD to detect known vulnerabilities in Python dependencies
- Pin all dependency versions in `pyproject.toml` with exact hashes
- Use `dependabot` or `renovate` for automated dependency updates
- Maintain a Software Bill of Materials (SBOM) in CycloneDX format

***

## 13. Error Handling \& Graceful Degradation

A stitched-together system of external tools has many potential failure modes. Venom must degrade gracefully rather than crash.[^7_10]

### 13.1 External Tool Availability

| Situation | Behavior |
| :-- | :-- |
| Nuclei binary not found | Log warning: "Nuclei not installed — template scanning disabled." All other scan engines continue. Scanner reports partial coverage. [^7_10] |
| sqlmap binary not found | Log warning: "sqlmap not installed — deep SQL injection testing disabled." Wapiti's SQL injection module and custom checks still run. |
| Wapiti binary not found | Log warning: "Wapiti not installed — vulnerability coverage reduced." Custom active checks and Nuclei still run. |
| Interactsh server unreachable | Log warning: "OAST server unreachable — blind vulnerability detection disabled." All in-band checks still run. Retry connection every 60 seconds. |
| Playwright/Chromium not installed | Log warning: "Browser not available — JavaScript crawling and DOM Invader disabled." Fall back to Scrapy HTTP-only crawling. |

### 13.2 Runtime Errors

| Situation | Behavior |
| :-- | :-- |
| Target returns malformed HTTP | Log the error with the raw bytes. Skip the transaction. Continue scanning. |
| Connection timeout | Retry up to `max_retries` times with exponential backoff. If all retries fail, mark the URL as unreachable and skip. |
| Out-of-memory warning | Monitor RSS via `resource.getrusage()`. If memory exceeds 80% of available RAM, pause scanning, flush in-memory caches to SQLite, log a warning, and resume. |
| SQLite database locked | Use WAL (Write-Ahead Logging) mode for concurrent reads/writes. Retry writes with backoff. |
| Plugin crash | Catch all exceptions from plugin hooks. Log the traceback. Disable the offending plugin. Continue with remaining plugins. |
| Subprocess crash (Nuclei/sqlmap/Wapiti) | Catch the non-zero exit code. Parse any partial output. Log the error. Continue scanning with other engines. |
| Invalid user configuration | Validate all config at startup using Pydantic models. Display clear error messages with the specific invalid field and expected format. |

### 13.3 Scan Continuity

- Every scan task has a **checkpoint** mechanism. Progress (URLs crawled, parameters tested, payloads sent) is persisted to SQLite every 30 seconds.
- If Venom is killed or crashes, the scan can be **resumed** from the last checkpoint: `venom scan resume <task_id>`
- Each `HttpTransaction` is written to the database immediately upon receipt, ensuring no data loss.

***

## 14. Data Import \& Export

### 14.1 Import Formats

| Format | Source | Implementation |
| :-- | :-- | :-- |
| **HAR (HTTP Archive) 1.2** | Browser DevTools, Fiddler, Charles Proxy | Use `hario-core` or custom parser to load HAR JSON and convert entries to `HttpTransaction` objects [^7_11][^7_12] |
| **Burp Suite XML** | Burp Suite export | Custom XML parser (Burp's XML schema is well-documented) — parse `<item>` elements containing Base64-encoded requests/responses |
| **Burp Suite State File** | Burp Suite `.burp` project files | Not directly supported (proprietary format). Document as a known limitation. |
| **cURL commands** | Copy-paste from browser DevTools | Parse `curl` command syntax into `HttpRequest` objects using `uncurl` or custom parser |
| **Raw HTTP** | Text files containing raw HTTP requests | Custom parser splitting on `\r\n\r\n` boundary |
| **OpenAPI / Swagger** | API documentation files | Parse YAML/JSON spec → extract endpoints, methods, parameters → populate site map and scanner queue [^7_13] |
| **GraphQL Introspection** | GraphQL APIs | Send introspection query → parse schema → generate requests for all queries/mutations |
| **WSDL / SOAP** | SOAP web services | Parse WSDL XML → extract operations and bindings → generate SOAP request templates |
| **Postman Collection** | Postman export | Parse JSON collection v2.1 → convert each request to `HttpRequest` |
| **Nuclei results JSON** | Previous Nuclei scans | Import as `Issue` objects |

### 14.2 Export Formats

| Format | Use Case | Implementation |
| :-- | :-- | :-- |
| **HAR 1.2** | Share traffic with other tools | Serialize `HttpTransaction` → HAR JSON [^7_12] |
| **HTML Report** | Client-facing vulnerability report | Jinja2 template with executive summary, detailed findings, evidence |
| **XML Report** | Integration with vulnerability management platforms | Custom XML schema matching industry standards |
| **JSON Report** | Programmatic consumption, CI/CD pipelines | Structured JSON with all issues, evidence, metadata |
| **Markdown Report** | GitHub/GitLab documentation | Jinja2 template with proper Markdown formatting |
| **CSV** | Spreadsheet analysis | Flat export of issues table: title, severity, URL, CWE, status |
| **SARIF** | GitHub Code Scanning, Azure DevOps | Static Analysis Results Interchange Format for CI/CD integration |
| **JUnit XML** | CI/CD test result integration | Map issues to test failures for Jenkins/GitHub Actions reporting |
| **PDF Report** | Formal deliverables | Generate HTML → convert to PDF using `weasyprint` |
| **cURL commands** | Reproducibility | Export any `HttpRequest` as a `curl` one-liner |
| **Python requests code** | Scripting | Export any `HttpRequest` as Python `requests` library code [^7_14] |

**CLI Interface:**

```
venom import har traffic.har
venom import burp-xml burp_export.xml
venom import openapi swagger.yaml --scan
venom import curl "curl -X POST https://target.com/api -H 'Authorization: Bearer xyz'"
venom import postman collection.json

venom export har --output all_traffic.har
venom export report --format html --scan <scan_id> --output report.html
venom export report --format sarif --scan <scan_id> --output results.sarif
venom export request <transaction_id> --format curl
venom export request <transaction_id> --format python
```


***

## 15. CLI Design Specification

### 15.1 Command Hierarchy

The CLI follows a `venom <module> <action> [options]` pattern using Click:

```
venom
├── proxy
│   ├── start [--port] [--intercept] [--scope] [--upstream] [--socks]
│   ├── stop
│   ├── intercept forward|drop|edit
│   ├── history [--filter] [--limit] [--format]
│   ├── ws-history [--filter]
│   ├── rules add|remove|list|clear
│   └── status
│
├── browser
│   ├── launch [--headed] [--proxy] [--context]
│   ├── navigate <url>
│   ├── execute-js <script>
│   ├── screenshot [--output]
│   ├── record-macro [--name]
│   └── close
│
├── target
│   ├── sitemap [--tree] [--flat] [--filter]
│   ├── scope add|remove|list|clear
│   ├── params [--url] [--host]
│   ├── technologies [--host]
│   └── analyze
│
├── scan
│   ├── start [--url] [--config] [--crawl-only] [--audit-only]
│   ├── pause|resume|cancel <task_id>
│   ├── status <task_id>
│   ├── results <task_id> [--severity] [--confidence]
│   └── list
│
├── repeater
│   ├── send [--from-proxy <id>] [--raw <file>] [--target <url>]
│   ├── edit <repeater_id>
│   ├── history
│   └── send-group [--ids] [--parallel]
│
├── intruder
│   ├── attack [--request] [--positions] [--attack-type]
│   │          [--payloads] [--processors] [--grep-match]
│   │          [--grep-extract] [--threads] [--output]
│   ├── status <attack_id>
│   ├── results <attack_id> [--sort] [--filter]
│   └── payloads list-types
│
├── sequencer
│   ├── capture [--request] [--extract] [--samples]
│   ├── analyze [--file]
│   └── report [--format] [--output]
│
├── collaborator
│   ├── generate [--count]
│   ├── poll [--watch]
│   ├── interactions
│   └── server set|get
│
├── dom-invader
│   ├── scan [--url] [--check]
│   ├── sinks [--url]
│   └── trace [--source] [--sink]
│
├── clickbandit
│   ├── record [--url]
│   └── generate [--recording] [--output]
│
├── discover [--url] [--wordlist] [--extensions] [--threads]
│
├── decoder
│   ├── encode <format> <input>
│   ├── decode <format> <input>
│   ├── hash <algorithm> <input>
│   └── smart <input>
│
├── compare [--left] [--right] [--mode]
│
├── search <query> [--in] [--tool] [--regex] [--scope-only]
│
├── logger
│   ├── tail
│   ├── search <query>
│   ├── filter <expression>
│   └── export [--format] [--output]
│
├── organizer
│   ├── add <transaction_id> [--note] [--tag] [--color]
│   ├── list [--tag] [--color]
│   └── search [--query]
│
├── inspector <transaction_id> [--params] [--cookies] [--headers]
│
├── macro
│   ├── record [--name] [--url]
│   ├── replay [--name]
│   ├── list
│   └── delete [--name]
│
├── session
│   ├── rules add|remove|list
│   ├── cookie-jar show|clear
│   └── validate [--url]
│
├── report
│   └── generate [--scan] [--format] [--output]
│
├── import <format> <source> [--scan]
├── export <format> [--output] [--scan]
│
├── project
│   ├── create <name>
│   ├── open <file>
│   ├── stats
│   └── export|import
│
├── config
│   ├── set <key> <value>
│   ├── get <key>
│   ├── list
│   ├── export [--output]
│   └── import [--file]
│
├── plugin
│   ├── list
│   ├── install <name_or_path>
│   ├── uninstall <name>
│   ├── enable|disable <name>
│   └── info <name>
│
├── mcp-server
│   ├── start [--transport stdio|sse] [--port]
│   └── stop
│
├── api-server
│   ├── start [--host] [--port]
│   └── stop
│
└── version|help
```


### 15.2 Interactive Mode

Running `venom` with no arguments launches an interactive REPL shell:

```
$ venom
  _    __
 | |  / /__  ____  ____  ____ ___
 | | / / _ \/ __ \/ __ \/ __ `__ \
 | |/ /  __/ / / / /_/ / / / / / /
 |___/\___/_/ /_/\____/_/ /_/ /_/
                                v1.0.0
 Open-Source Web Application Security Framework

 Project: my_project.venom (loaded)
 Proxy: running on 127.0.0.1:8080
 Scope: *.example.com

venom> proxy history --limit 5
venom> repeater send --from-proxy 42
venom> scan start --url "https://example.com" --config quick
venom> dashboard
```


### 15.3 Output Formatting

All CLI commands support multiple output formats:

```
--format table    # Default: rich terminal table
--format json     # Structured JSON for piping
--format csv      # CSV for spreadsheets
--format raw      # Raw HTTP / plain text
--format quiet    # Minimal output (IDs only, for scripting)
```


### 15.4 Piping \& Composition

Commands are designed for Unix-style piping:

```bash
# Find all URLs with "admin" in the path, send each to the scanner
venom target sitemap --flat --format quiet | grep admin | xargs -I{} venom scan start --url {}

# Export all high-severity issues as JSON
venom scan results <id> --severity high --format json | jq '.issues[]'

# Fuzz every parameter found on a specific page
venom target params --url "https://target.com/api" --format json | \
    jq -r '.[] | .name' | \
    xargs -I{} venom intruder attack --url "https://target.com/api?{}=FUZZ" --payloads wordlist.txt

# Decode a value, re-encode, use in repeater
echo "SGVsbG8=" | venom decode base64 | venom encode url
```


***

## 16. REST API Specification

A FastAPI server exposes all functionality over HTTP for integration with external tools, custom UIs, or automation scripts.

### 16.1 API Endpoints

```
# Proxy
GET    /api/v1/proxy/status
POST   /api/v1/proxy/start
POST   /api/v1/proxy/stop
GET    /api/v1/proxy/history?filter=...&limit=...&offset=...
GET    /api/v1/proxy/history/{id}
POST   /api/v1/proxy/intercept/{id}/forward
POST   /api/v1/proxy/intercept/{id}/drop
PUT    /api/v1/proxy/intercept/{id}/edit
GET    /api/v1/proxy/rules
POST   /api/v1/proxy/rules
DELETE /api/v1/proxy/rules/{id}

# Target
GET    /api/v1/target/sitemap?format=tree|flat
GET    /api/v1/target/scope
POST   /api/v1/target/scope
DELETE /api/v1/target/scope/{id}
GET    /api/v1/target/params?url=...
GET    /api/v1/target/technologies?host=...

# Scanner
POST   /api/v1/scan/start          (body: {url, config})
GET    /api/v1/scan/tasks
GET    /api/v1/scan/tasks/{id}
POST   /api/v1/scan/tasks/{id}/pause
POST   /api/v1/scan/tasks/{id}/resume
POST   /api/v1/scan/tasks/{id}/cancel
GET    /api/v1/scan/tasks/{id}/results?severity=...

# Repeater
POST   /api/v1/repeater/send       (body: {raw_request, target})
GET    /api/v1/repeater/history
GET    /api/v1/repeater/history/{id}

# Intruder
POST   /api/v1/intruder/attack     (body: {request, positions, attack_type, payloads, ...})
GET    /api/v1/intruder/attacks
GET    /api/v1/intruder/attacks/{id}
GET    /api/v1/intruder/attacks/{id}/results

# Sequencer
POST   /api/v1/sequencer/capture   (body: {request, extract_pattern, samples})
POST   /api/v1/sequencer/analyze   (body: {tokens: [...]})
GET    /api/v1/sequencer/results/{id}

# Collaborator
POST   /api/v1/collaborator/generate
GET    /api/v1/collaborator/interactions
GET    /api/v1/collaborator/poll

# DOM Invader
POST   /api/v1/dom-invader/scan    (body: {url, checks: [...]})
GET    /api/v1/dom-invader/results/{id}

# Decoder
POST   /api/v1/decoder/encode      (body: {input, format})
POST   /api/v1/decoder/decode      (body: {input, format})
POST   /api/v1/decoder/hash        (body: {input, algorithm})
POST   /api/v1/decoder/smart       (body: {input})

# Comparer
POST   /api/v1/comparer/diff       (body: {left, right, mode})

# Search
GET    /api/v1/search?query=...&in=...&tool=...

# Logger
GET    /api/v1/logger?filter=...&limit=...
GET    /api/v1/logger/stream       (SSE endpoint for real-time log tailing)

# Organizer
GET    /api/v1/organizer
POST   /api/v1/organizer
GET    /api/v1/organizer/{id}
PUT    /api/v1/organizer/{id}
DELETE /api/v1/organizer/{id}

# Import/Export
POST   /api/v1/import              (multipart form: file + format)
GET    /api/v1/export?format=...&scan_id=...

# Reports
POST   /api/v1/reports/generate    (body: {scan_id, format})
GET    /api/v1/reports/{id}
GET    /api/v1/reports/{id}/download

# Project
GET    /api/v1/project/stats
GET    /api/v1/project/config
PUT    /api/v1/project/config

# Plugins
GET    /api/v1/plugins
POST   /api/v1/plugins/install
DELETE /api/v1/plugins/{name}
POST   /api/v1/plugins/{name}/enable
POST   /api/v1/plugins/{name}/disable

# System
GET    /api/v1/system/status       (proxy state, scan tasks, memory, uptime)
GET    /api/v1/system/events       (SSE endpoint for real-time events)
```


### 16.2 Authentication

The REST API is intended for local use by default, but if exposed:

- **API key authentication** via `X-Venom-Api-Key` header
- Key generated at first launch and stored in `~/.config/venom/api_key`
- Rate limiting: 1000 requests/minute per key
- CORS disabled by default; configurable for web UI integrations

***

## 17. MCP Server Detailed Specification

The MCP (Model Context Protocol) server allows LLM-based AI agents to interact with Venom using structured tool calls.[^7_15][^7_16]

### 17.1 Transport Options

| Transport | Use Case | Implementation |
| :-- | :-- | :-- |
| **stdio** | Local AI agents (Claude Desktop, cursor) | Read JSON-RPC from stdin, write to stdout |
| **SSE (Server-Sent Events)** | Remote AI agents, web-based agents | HTTP endpoint at `/mcp` using FastAPI |

### 17.2 MCP Tools (Complete List)

```json
{
  "tools": [
    {
      "name": "venom_proxy_history",
      "description": "Retrieve HTTP proxy history with optional filters",
      "parameters": {
        "filter": "string (optional) - filter expression",
        "limit": "integer (optional, default 50)",
        "offset": "integer (optional, default 0)"
      }
    },
    {
      "name": "venom_send_request",
      "description": "Send an HTTP request and return the response",
      "parameters": {
        "method": "string - HTTP method",
        "url": "string - target URL",
        "headers": "object (optional) - request headers",
        "body": "string (optional) - request body",
        "follow_redirects": "boolean (optional, default true)"
      }
    },
    {
      "name": "venom_fuzz_parameter",
      "description": "Fuzz a parameter with payloads and return results",
      "parameters": {
        "url": "string - target URL with FUZZ marker",
        "payloads": "array of strings OR string (wordlist path)",
        "threads": "integer (optional, default 10)",
        "match_codes": "array of integers (optional)",
        "filter_size": "integer (optional) - filter responses of this size"
      }
    },
    {
      "name": "venom_scan_url",
      "description": "Launch a vulnerability scan against a URL",
      "parameters": {
        "url": "string - target URL",
        "scan_type": "string - full|quick|passive|active|nuclei",
        "config": "string (optional) - path to config file"
      }
    },
    {
      "name": "venom_get_issues",
      "description": "Retrieve discovered vulnerabilities",
      "parameters": {
        "scan_id": "string (optional)",
        "severity": "string (optional) - critical,high,medium,low,info",
        "confidence": "string (optional) - certain,firm,tentative",
        "limit": "integer (optional, default 50)"
      }
    },
    {
      "name": "venom_get_issue_detail",
      "description": "Get full details of a specific vulnerability",
      "parameters": {
        "issue_id": "string"
      }
    },
    {
      "name": "venom_decode",
      "description": "Decode or encode data",
      "parameters": {
        "input": "string",
        "operation": "string - encode|decode|hash|smart",
        "format": "string - base64|url|html|hex|md5|sha256|..."
      }
    },
    {
      "name": "venom_compare_responses",
      "description": "Diff two HTTP responses",
      "parameters": {
        "transaction_id_1": "string",
        "transaction_id_2": "string",
        "mode": "string - word|line|byte"
      }
    },
    {
      "name": "venom_search_traffic",
      "description": "Full-text search across all captured HTTP traffic",
      "parameters": {
        "query": "string",
        "scope": "string (optional) - request_body|response_body|headers|all",
        "regex": "boolean (optional, default false)"
      }
    },
    {
      "name": "venom_get_sitemap",
      "description": "Retrieve the target site map",
      "parameters": {
        "host": "string (optional)",
        "format": "string - tree|flat",
        "depth": "integer (optional)"
      }
    },
    {
      "name": "venom_get_parameters",
      "description": "Get all discovered parameters for a URL or host",
      "parameters": {
        "url": "string (optional)",
        "host": "string (optional)"
      }
    },
    {
      "name": "venom_analyze_token",
      "description": "Collect and analyze randomness of a token",
      "parameters": {
        "request": "string - raw HTTP request",
        "extract_pattern": "string - regex to extract token from response",
        "samples": "integer (optional, default 5000)"
      }
    },
    {
      "name": "venom_generate_oast_payload",
      "description": "Generate an out-of-band testing payload (Interactsh)",
      "parameters": {
        "count": "integer (optional, default 1)"
      }
    },
    {
      "name": "venom_check_oast_interactions",
      "description": "Check for out-of-band interactions from injected payloads",
      "parameters": {}
    },
    {
      "name": "venom_dom_scan",
      "description": "Scan a page for DOM-based vulnerabilities",
      "parameters": {
        "url": "string",
        "checks": "array (optional) - xss|prototype_pollution|dom_clobbering"
      }
    },
    {
      "name": "venom_discover_content",
      "description": "Brute-force directories and files on a target",
      "parameters": {
        "url": "string",
        "wordlist": "string (optional, default common.txt)",
        "extensions": "array of strings (optional)",
        "threads": "integer (optional, default 30)"
      }
    },
    {
      "name": "venom_generate_csrf_poc",
      "description": "Generate a CSRF proof-of-concept HTML file",
      "parameters": {
        "transaction_id": "string"
      }
    },
    {
      "name": "venom_generate_report",
      "description": "Generate a vulnerability report",
      "parameters": {
        "scan_id": "string",
        "format": "string - html|json|xml|markdown|sarif"
      }
    },
    {
      "name": "venom_get_technologies",
      "description": "Get detected technologies for a host",
      "parameters": {
        "host": "string"
      }
    },
    {
      "name": "venom_import_traffic",
      "description": "Import traffic from a file",
      "parameters": {
        "format": "string - har|burp_xml|curl|openapi|postman",
        "content": "string - file content or path"
      }
    },
    {
      "name": "venom_export_request",
      "description": "Export an HTTP request in a specific format",
      "parameters": {
        "transaction_id": "string",
        "format": "string - curl|python|raw"
      }
    }
  ]
}
```


### 17.3 MCP Resources

In addition to tools, the MCP server exposes **resources** (read-only data) that agents can reference:

```
venom://project/stats          — project statistics
venom://scope                  — current scope definition
venom://issues/summary         — issue count by severity
venom://config                 — current configuration
venom://issue-definitions      — all known vulnerability types
```


### 17.4 MCP Prompts

Pre-built prompt templates for common agent workflows:

```
venom://prompts/recon          — "Perform reconnaissance on {target}"
venom://prompts/full-scan      — "Run a comprehensive scan on {target}"
venom://prompts/api-test       — "Test the API defined in {openapi_file}"
venom://prompts/auth-test      — "Test authentication and authorization on {target}"
venom://prompts/report         — "Generate a penetration test report for scan {scan_id}"
```


***

## 18. Performance Requirements

| Metric | Target | Measurement Method |
| :-- | :-- | :-- |
| **Proxy latency overhead** | < 5ms per request (excluding network RTT) | Benchmark with `wrk` through proxy vs. direct |
| **Intruder throughput** | ≥ 1,000 requests/second at 100 concurrent connections | Benchmark against a local nginx returning 200 OK |
| **Scanner crawl speed** | ≥ 50 pages/second (HTTP only), ≥ 10 pages/second (Playwright) | Benchmark against DVWA |
| **Passive scan latency** | < 1ms per transaction (all 30 checks) | Profile with `cProfile` |
| **Active scan throughput** | ≥ 5 parameters/second (all active checks per parameter) | Benchmark against DVWA |
| **Sequencer analysis** | < 10 seconds for 20,000 tokens | Profile statistical computations |
| **Project database write** | < 1ms per transaction insert | SQLite WAL mode benchmark |
| **Project database query** | < 10ms for filtered queries on 100,000+ transactions | SQLite FTS5 + index benchmark |
| **Startup time** | < 3 seconds (without Playwright), < 8 seconds (with Playwright) | `time venom proxy start` |
| **Memory usage** | < 500MB RSS for a project with 50,000 transactions | `resource.getrusage()` monitoring |
| **CLI response time** | < 200ms for non-scan commands | Perceived responsiveness |


***

## 19. Testing Infrastructure

### 19.1 Vulnerable Target Applications

Maintain Docker Compose setups for automated testing against:


| Application | Purpose | Vulnerabilities Covered |
| :-- | :-- | :-- |
| **OWASP WebGoat** | Comprehensive learning platform | SQLi, XSS, XXE, IDOR, auth bypass, CSRF, SSRF |
| **DVWA** | Classic vulnerable web app | SQLi, XSS, CSRF, LFI, RFI, command injection |
| **OWASP Juice Shop** | Modern JavaScript SPA | DOM XSS, NoSQL injection, broken auth, SSRF |
| **HackTheBox / VulnHub VMs** | Realistic scenarios | Varies |
| **Custom test harness** | Purpose-built for each active check | One endpoint per vulnerability type with known-exploitable params |

### 19.2 CI/CD Pipeline

```yaml
# .github/workflows/ci.yml
stages:
  - lint (ruff, mypy)
  - unit-tests (pytest, 90%+ coverage)
  - integration-tests (docker-compose up vulnerable apps → run scans → assert findings)
  - detection-accuracy (compare found issues vs. known ground truth)
  - performance (benchmark proxy, intruder, scanner against targets)
  - security (pip-audit, bandit, semgrep)
  - license-check (pip-licenses → verify no unexpected copyleft)
  - build (pyproject.toml → wheel + sdist)
  - publish (PyPI on tag push)
```


### 19.3 Detection Accuracy Tracking

Maintain a `ground_truth.json` file for each vulnerable target application:

```json
{
  "dvwa": {
    "expected_issues": [
      {"url": "/vulnerabilities/sqli/", "type": "sql_injection", "param": "id"},
      {"url": "/vulnerabilities/xss_r/", "type": "reflected_xss", "param": "name"},
      {"url": "/vulnerabilities/exec/", "type": "command_injection", "param": "ip"}
    ]
  }
}
```

After each CI run, compute:

- **True Positive Rate (TPR):** issues correctly found / total known issues
- **False Positive Rate (FPR):** incorrect issues / total issues reported
- **Target:** TPR ≥ 90%, FPR ≤ 10%

***

## 20. Documentation Plan

| Document | Audience | Format | Location |
| :-- | :-- | :-- | :-- |
| **Getting Started Guide** | New users | Markdown | `docs/getting-started.md` |
| **CLI Reference** | All users | Auto-generated from Click help | `docs/cli-reference.md` |
| **API Reference** | Developers, integrators | Auto-generated from FastAPI OpenAPI | `docs/api-reference/` |
| **MCP Integration Guide** | AI agent developers | Markdown | `docs/mcp-guide.md` |
| **Plugin Development Guide** | Extension authors | Markdown + examples | `docs/plugins/` |
| **VenomCheck DSL Reference** | Custom check authors | Markdown + examples | `docs/venomchecks/` |
| **Architecture Guide** | Contributors | Markdown + diagrams (Mermaid) | `docs/architecture.md` |
| **Configuration Reference** | All users | YAML with comments | `docs/configuration.md` |
| **Vulnerability Checks Catalog** | Pentesters | Auto-generated from check metadata | `docs/checks-catalog.md` |
| **Comparison with Burp Suite** | Evaluators | Markdown table | `docs/burp-comparison.md` |
| **CHANGELOG** | All users | Keep-a-Changelog format | `CHANGELOG.md` |
| **THIRD_PARTY_LICENSES** | Legal/compliance | Auto-generated | `THIRD_PARTY_LICENSES` |


***

## 21. Risks \& Mitigations

| Risk | Likelihood | Impact | Mitigation |
| :-- | :-- | :-- | :-- |
| Wapiti development stalls or becomes incompatible | Medium | High | Maintain a fork; write custom checks to replace Wapiti modules incrementally |
| mitmproxy breaking API changes | Medium | Critical | Pin to specific version; maintain adapter layer that isolates mitmproxy internals |
| Nuclei template quality regression | Low | Medium | Pin template version; run accuracy tests before upgrading |
| Interactsh public server goes offline | Low | High | Document self-hosting. Build fallback to alternative OAST services (e.g., Burp Collaborator-compatible self-hosted server) |
| Python performance ceiling for Intruder | High | Medium | Offload to `aiohttp` for raw speed; consider optional Rust/Go microservice for extreme throughput |
| Scope creep beyond web applications | Medium | Medium | Maintain strict "web application only" scope in PRD. Reject features for network scanning, mobile testing, etc. |
| Single-developer burnout (if solo project) | High | Critical | Build community early. Accept PRs. Modular architecture means contributors can own individual modules. |
| Legal challenge from PortSwigger | Low | Critical | Never use "Burp" in marketing/naming. Design original UI/UX. Attribute no code from PortSwigger. |


***

## 22. Success Metrics

| Metric | Target (Year 1) | Measurement |
| :-- | :-- | :-- |
| **Feature parity** | ≥ 95% of Burp Suite tools implemented | Checklist comparison against PortSwigger docs |
| **Detection accuracy** | ≥ 85% TPR on DVWA/WebGoat/Juice Shop | Automated CI benchmark |
| **False positive rate** | ≤ 15% | Automated CI benchmark |
| **GitHub stars** | ≥ 1,000 | GitHub metrics |
| **Community plugins** | ≥ 10 third-party plugins | Plugin registry |
| **PyPI downloads** | ≥ 5,000/month | PyPI stats |
| **Active contributors** | ≥ 5 | GitHub contributor count |
| **Bug reports resolved** | ≥ 80% within 30 days | GitHub issues |
| **Documentation completeness** | 100% of CLI commands documented | Auto-generated coverage |


***

## 23. File \& Directory Structure

```
venom/
├── pyproject.toml                   # Project metadata, dependencies, entry points
├── LICENSE                          # MIT License
├── README.md
├── CHANGELOG.md
├── THIRD_PARTY_LICENSES
├── Makefile                         # Common commands (test, lint, build, docker)
├── Dockerfile                       # Container image with all optional deps
├── docker-compose.yml               # Venom + vulnerable test targets
│
├── src/
│   └── venom/
│       ├── __init__.py
│       ├── __main__.py              # CLI entry point
│       ├── cli/                     # Click CLI commands
│       │   ├── __init__.py
│       │   ├── proxy.py
│       │   ├── browser.py
│       │   ├── target.py
│       │   ├── scanner.py
│       │   ├── repeater.py
│       │   ├── intruder.py
│       │   ├── sequencer.py
│       │   ├── collaborator.py
│       │   ├── dom_invader.py
│       │   ├── clickbandit.py
│       │   ├── decoder.py
│       │   ├── comparer.py
│       │   ├── logger_.py
│       │   ├── inspector.py
│       │   ├── organizer.py
│       │   ├── search.py
│       │   ├── discover.py
│       │   ├── macro.py
│       │   ├── session.py
│       │   ├── report.py
│       │   ├── import_export.py
│       │   ├── project.py
│       │   ├── config.py
│       │   ├── plugin_cmd.py
│       │   ├── mcp_cmd.py
│       │   └── api_cmd.py
│       │
│       ├── core/                    # Core data model & infrastructure
│       │   ├── __init__.py
│       │   ├── models.py            # HttpRequest, HttpResponse, HttpTransaction, Issue
│       │   ├── database.py          # SQLite/aiosqlite project database
│       │   ├── schema.py            # Database schema & migrations
│       │   ├── event_bus.py         # Async event bus
│       │   ├── scope.py             # Scope management
│       │   ├── config.py            # Configuration management (Pydantic)
│       │   ├── project.py           # Project file management
│       │   └── utils.py             # Shared utilities
│       │
│       ├── proxy/                   # Proxy module (mitmproxy)
│       │   ├── __init__.py
│       │   ├── engine.py            # mitmproxy Master embedding
│       │   ├── addons.py            # Custom mitmproxy addons
│       │   ├── intercept.py         # Intercept logic
│       │   ├── match_replace.py     # Match & replace rules
│       │   └── ws_handler.py        # WebSocket handling
│       │
│       ├── browser/                 # Browser module (Playwright)
│       │   ├── __init__.py
│       │   ├── engine.py            # Playwright browser management
│       │   ├── cdp.py               # CDP integration utilities
│       │   └── recorder.py          # Macro/navigation recording
│       │
│       ├── target/                  # Target/site map module
│       │   ├── __init__.py
│       │   ├── sitemap.py           # Trie-based URL tree
│       │   ├── parameters.py        # Parameter tracking
│       │   └── fingerprint.py       # Technology fingerprinting
│       │
│       ├── scanner/                 # Scanner module
│       │   ├── __init__.py
│       │   ├── orchestrator.py      # Scan task orchestration
│       │   ├── crawler/
│       │   │   ├── __init__.py
│       │   │   ├── scrapy_crawler.py
│       │   │   ├── playwright_crawler.py
│       │   │   ├── api_parser.py    # OpenAPI/GraphQL/WSDL
│       │   │   └── link_extractor.py
│       │   ├── passive/
│       │   │   ├── __init__.py
│       │   │   ├── base.py          # PassiveCheck base class
│       │   │   ├── headers.py       # PS-001 through PS-010
│       │   │   ├── content.py       # PS-011 through PS-020
│       │   │   ├── tokens.py        # PS-021 through PS-025
│       │   │   └── misc.py          # PS-026 through PS-030
│       │   ├── active/
│       │   │   ├── __init__.py
│       │   │   ├── base.py          # ActiveCheck base class
│       │   │   ├── sqli.py          # AS-001 through AS-006
│       │   │   ├── xss.py           # AS-007 through AS-009
│       │   │   ├── injection.py     # AS-010 through AS-018
│       │   │   ├── web.py           # AS-019 through AS-028
│       │   │   ├── known_cves.py    # AS-029 through AS-031
│       │   │   ├── api.py           # AS-032 through AS-033
│       │   │   ├── misc.py          # AS-034 through AS-036
│       │   │   └── venomcheck_loader.py  # Load YAML-based checks
│       │   ├── engines/
│       │   │   ├── __init__.py
│       │   │   ├── wapiti_engine.py # Subprocess wrapper for Wapiti
│       │   │   ├── sqlmap_engine.py # Subprocess wrapper for sqlmap
│       │   │   └── nuclei_engine.py # PyNuclei wrapper
│       │   ├── oast/
│       │   │   ├── __init__.py
│       │   │   ├── interactsh_client.py
│       │   │   └── correlator.py    # Payload-to-interaction correlation
│       │   └── reporter.py          # Scan result aggregation
│       │
│       ├── repeater/
│       │   ├── __init__.py
│       │   └── engine.py
│       │
│       ├── intruder/
│       │   ├── __init__.py
│       │   ├── engine.py            # Attack orchestration
│       │   ├── attack_types.py      # Sniper, Battering Ram, Pitchfork, Cluster Bomb
│       │   ├── payloads/
│       │   │   ├── __init__.py
│       │   │   ├── simple_list.py
│       │   │   ├── numbers.py
│       │   │   ├── dates.py
│       │   │   ├── brute_forcer.py
│       │   │   ├── character_frobber.py
│       │   │   ├── username_gen.py
│       │   │   ├── recursive_grep.py
│       │   │   ├── null_payloads.py
│       │   │   └── ecb_shuffler.py
│       │   ├── processors.py        # Payload processing pipeline
│       │   └── analyzers.py         # Grep match/extract, result analysis
│       │
│       ├── sequencer/
│       │   ├── __init__.py
│       │   ├── collector.py         # Token collection
│       │   ├── analysis.py          # Statistical tests
│       │   └── report.py            # Analysis report generation
│       │
│       ├── collaborator/
│       │   ├── __init__.py
│       │   └── engine.py            # Interactsh client wrapper
│       │
│       ├── dom_invader/
│       │   ├── __init__.py
│       │   ├── engine.py            # Playwright-based DOM scanning
│       │   ├── sink_hooks.js        # Injected JavaScript for sink monitoring
│       │   ├── proto_pollution.js   # Prototype pollution detection script
│       │   └── dom_clobbering.js    # DOM clobbering detection script
│       │
│       ├── clickbandit/
│       │   ├── __init__.py
│       │   ├── recorder.py          # Click recording via Playwright
│       │   └── generator.py         # HTML PoC generation
│       │
│       ├── tools/                   # Utility tools
│       │   ├── __init__.py
│       │   ├── decoder.py
│       │   ├── comparer.py
│       │   ├── logger.py
│       │   ├── inspector.py
│       │   ├── organizer.py
│       │   ├── search.py
│       │   └── engagement.py        # Content discovery, find references, etc.
│       │
│       ├── session/
│       │   ├── __init__.py
│       │   ├── macro.py             # Macro recording & replay
│       │   ├── cookie_jar.py        # Central cookie store
│       │   └── rules.py             # Session handling rules engine
│       │
│       ├── reporting/
│       │   ├── __init__.py
│       │   ├── generator.py         # Report generation orchestration
│       │   └── templates/
│       │       ├── report.html.j2
│       │       ├── report.xml.j2
│       │       ├── report.md.j2
│       │       └── report.sarif.j2
│       │
│       ├── import_export/
│       │   ├── __init__.py
│       │   ├── har.py
│       │   ├── burp_xml.py
│       │   ├── curl.py
│       │   ├── openapi.py
│       │   ├── graphql.py
│       │   ├── postman.py
│       │   └── sarif.py
│       │
│       ├── plugin/
│       │   ├── __init__.py
│       │   ├── base.py              # VenomPlugin base class & hooks
│       │   ├── loader.py            # Plugin discovery & loading
│       │   └── registry.py          # Plugin registry
│       │
│       ├── mcp_server/
│       │   ├── __init__.py
│       │   ├── server.py            # MCP server implementation
│       │   ├── tools.py             # MCP tool definitions
│       │   ├── resources.py         # MCP resource definitions
│       │   └── prompts.py           # MCP prompt templates
│       │
│       └── api_server/
│           ├── __init__.py
│           ├── app.py               # FastAPI application
│           ├── routes/              # API route modules (one per tool)
│           └── auth.py              # API key authentication
│
├── checks/                          # VenomCheck YAML files (custom scan checks)
│   ├── custom-api-key-leak.yaml
│   └── ...
│
├── wordlists/                       # Bundled wordlists
│   ├── common.txt
│   ├── directories-large.txt
│   ├── passwords-top1000.txt
│   └── ...
│
├── tests/
│   ├── unit/
│   │   ├── test_models.py
│   │   ├── test_event_bus.py
│   │   ├── test_proxy.py
│   │   ├── test_intruder.py
│   │   ├── test_decoder.py
│   │   ├── test_sequencer.py
│   │   ├── test_passive_checks.py
│   │   ├── test_active_checks.py
│   │   └── ...
│   ├── integration/
│   │   ├── test_scan_dvwa.py
│   │   ├── test_scan_juiceshop.py
│   │   ├── test_proxy_intercept.py
│   │   ├── test_mcp_server.py
│   │   └── ...
│   ├── accuracy/
│   │   ├── ground_truth.json
│   │   └── test_detection_accuracy.py
│   ├── performance/
│   │   ├── bench_proxy.py
│   │   ├── bench_intruder.py
│   │   └── bench_scanner.py
│   └── conftest.py
│
└── docs/
    ├── getting-started.md
    ├── cli-reference.md
    ├── api-reference/
    ├── mcp-guide.md
    ├── plugins/
    ├── venomchecks/
    ├── architecture.md
    ├── configuration.md
    ├── checks-catalog.md
    └── burp-comparison.md
```


***

## 24. Dependency Installation

```toml
# pyproject.toml

[project]
name = "venom-security"
version = "1.0.0"
requires-python = ">=3.11"
license = {text = "MIT"}

dependencies = [
    # Core
    "httpx[http2]>=0.27",
    "aiohttp>=3.9",
    "aiosqlite>=0.20",
    "pydantic>=2.5",
    
    # Proxy
    "mitmproxy>=11.0",
    
    # Browser
    "playwright>=1.40",
    
    # Crawler
    "scrapy>=2.11",
    "scrapy-playwright>=0.0.40",
    "beautifulsoup4>=4.12",
    "lxml>=5.0",
    
    # CLI
    "click>=8.1",
    "rich>=13.0",
    "prompt-toolkit>=3.0",
    
    # Statistics (Sequencer)
    "numpy>=1.26",
    "scipy>=1.12",
    
    # Reporting
    "jinja2>=3.1",
    
    # API Server
    "fastapi>=0.110",
    "uvicorn>=0.27",
    
    # MCP
    "mcp>=1.0",
    
    # Utilities
    "pyyaml>=6.0",
    "defusedxml>=0.7",
]

[project.optional-dependencies]
nuclei = ["pynuclei>=1.0"]
pdf = ["weasyprint>=60.0"]
all = ["venom-security[nuclei,pdf]"]

[project.scripts]
venom = "venom.__main__:main"

[project.entry-points."venom.plugins"]
# Built-in plugins registered here
```

**External tools (not pip-installable, user installs separately):**

```bash
# Wapiti
pip install wapiti3  # or: apt install wapiti

# sqlmap
pip install sqlmap   # or: apt install sqlmap

# Nuclei
go install -v github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest
# or: brew install nuclei

# Interactsh
go install -v github.com/projectdiscovery/interactsh/cmd/interactsh-server@latest
# or use the hosted public server (no install needed)

# Playwright browsers
playwright install chromium
```


***

## 25. Docker Deployment

```dockerfile
# Dockerfile
FROM python:3.12-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git curl wget unzip chromium \
    && rm -rf /var/lib/apt/lists/*

# Install Go tools
RUN curl -fsSL https://go.dev/dl/go1.22.linux-amd64.tar.gz | tar -C /usr/local -xzf -
ENV PATH="/usr/local/go/bin:/root/go/bin:${PATH}"

# Install external tools
RUN pip install wapiti3 sqlmap
RUN go install github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest
RUN go install github.com/projectdiscovery/interactsh/cmd/interactsh-client@latest

# Install Venom
COPY . /app
WORKDIR /app
RUN pip install ".[all]"

# Install Playwright browsers
RUN playwright install chromium --with-deps

# Default: start proxy + API server
EXPOSE 8080 9090
CMD ["venom", "proxy", "start", "--port", "8080"]
```

```yaml
# docker-compose.yml (development with vulnerable targets)
version: "3.9"
services:
  venom:
    build: .
    ports:
      - "8080:8080"   # Proxy
      - "9090:9090"   # API server
    volumes:
      - ./projects:/projects

  dvwa:
    image: vulnerables/web-dvwa
    ports:
      - "8081:80"

  juiceshop:
    image: bkimminich/juice-shop
    ports:
      - "8082:3000"

  webgoat:
    image: webgoat/webgoat
    ports:
      - "8083:8080"
```


***

This completes the full Product Requirements Document. Every Burp Suite Professional feature documented by PortSwigger  is mapped to a concrete implementation plan using open-source components, custom Python modules, subprocess integrations, and protocol-level interfaces (CLI, REST API, MCP). The architecture is designed so that GPL-encumbered tools remain isolated behind subprocess boundaries, the plugin system mirrors Burp's extensibility model, and the MCP server enables AI-agent-driven security testing as a first-class capability.[^7_8][^7_13][^7_17][^7_18][^7_2][^7_15]
<span style="display:none">[^7_19][^7_20][^7_21][^7_22][^7_23][^7_24][^7_25][^7_26][^7_27][^7_28][^7_29][^7_30][^7_31][^7_32][^7_33][^7_34][^7_35][^7_36]</span>

<div align="center">⁂</div>

[^7_1]: https://www.mitmproxy.org

[^7_2]: https://www.nijho.lt/post/gpl/

[^7_3]: https://fossa.com/blog/open-source-software-licenses-101-gpl-v2/

[^7_4]: https://github.com/projectdiscovery/interactsh

[^7_5]: https://pypi.org/project/PyNuclei/

[^7_6]: https://stackoverflow.com/questions/999468/question-on-importing-a-gpled-python-library-in-commercial-code

[^7_7]: https://www.gnu.org/licenses/gpl-faq.en.html

[^7_8]: https://stackoverflow.com/questions/1394623/can-i-dynamically-call-a-lgpl-gpl-software-in-my-closed-source-application

[^7_9]: https://docs.projectdiscovery.io/opensource/interactsh/server

[^7_10]: https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_mitigate_interaction_failure_graceful_degradation.html

[^7_11]: https://www.reddit.com/r/PythonProjects2/comments/1lbk9q6/python_library_for_working_with_har_http_archive/

[^7_12]: https://docs.gitlab.com/user/application_security/api_fuzzing/create_har_files/

[^7_13]: https://portswigger.net/burp/pro/features

[^7_14]: https://github.com/S1M0N38/har2py

[^7_15]: https://modelcontextprotocol.io/specification/2025-06-18/server/tools

[^7_16]: https://us.pycon.org/2025/schedule/presentation/3/

[^7_17]: https://portswigger.net/burp/documentation/desktop/tools

[^7_18]: https://portswigger.net/burp/documentation/desktop/extend-burp

[^7_19]: https://copyleft.org/guide/

[^7_20]: https://forum.djangoproject.com/t/mysqlclient-and-its-gpl-license/17018

[^7_21]: https://github.com/awslabs/threat-composer

[^7_22]: https://dirkriehle.com/open-source/software/free-and-open/the-copyleft-obligation/

[^7_23]: http://webmanual.hyundai.com/STD_GEN5_WIDE/AVNT/EU/Dutch/opensourcesoftwarenotice.html

[^7_24]: https://www.iriusrisk.com/resources-blog/recommended-threat-modeling-tools

[^7_25]: https://vaultinum.com/blog/the-gpl-and-its-unique-gpl-classpath-exception-what-does-it-mean

[^7_26]: https://www.denso.com/global/en/-/media/global/opensource/ivi/honda/files/license_fcb_thp_01.txt

[^7_27]: https://daily.dev/blog/top-10-threat-modeling-tools-compared-2024

[^7_28]: https://licensecheck.io/guides/copyleft-licenses

[^7_29]: https://oss.bosch-cm.com/download_files/nissan_aivi_5422_220113_oss_disclosure_document_5422_220113.pdf

[^7_30]: https://github.com/facebookresearch/nougat/issues/255

[^7_31]: https://uio-in3110.github.io/lectures/python/packages_and_testing.html

[^7_32]: https://www.pythonguis.com/faq/gpl-and-copyleft-pyqt-pyside/

[^7_33]: https://docs.praison.ai/docs/best-practices/graceful-degradation

[^7_34]: https://www.oligo.security/academy/secure-coding-top-7-best-practices-risks-and-future-trends

[^7_35]: https://discourse.osgeo.org/t/grass-dev-compatibility-of-gpl-v-2-3-and-eupl-v1-2-licenses/83985

[^7_36]: https://www.getunleash.io/blog/graceful-degradation-featureops-resilience

