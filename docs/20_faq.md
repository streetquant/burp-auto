# Frequently Asked Questions (FAQ)

**Q: Is ABBH a replacement for manual penetration testing?**

**A:** No. ABBH is a powerful tool designed to automate many of the repetitive and time-consuming tasks involved in security testing. It acts as a force multiplier for security professionals, allowing them to focus their expertise on more complex vulnerabilities that require human creativity, such as business logic flaws. It should be used to complement, not replace, manual testing.

---

**Q: Is it safe to run ABBH against my production website?**

**A:** **It is strongly recommended that you do not run ABBH against a production environment** without explicit, written permission and careful consideration. While the tool has safety heuristics, automated security scanning can sometimes cause unintended side effects, such as submitting a large number of forms or, in aggressive modes, potentially modifying or deleting data. Always test against a dedicated staging or testing environment that is a close mirror of production.

---

**Q: How is ABBH different from other open-source scanners like ZAP or Burp Suite Community?**

**A:** ABBH's key differentiator is its deep integration of Artificial Intelligence and Machine Learning.
-   **Strategic Reasoning**: While traditional scanners follow a more rigid, pre-defined set of rules, ABBH uses an LLM to form and test hypotheses, mimicking the workflow of a human researcher.
-   **Intelligent Fuzzing**: Its Neural Fuzzing capabilities allow it to generate novel, intelligent payloads, rather than relying on static payload lists.
-   **Autonomous Operation**: The goal of ABBH is to be a fully autonomous "hunter," capable of managing the entire testing process with minimal human intervention.

---

**Q: Do I need a powerful computer to run ABBH?**

**A:** For basic scans, a standard laptop is sufficient. However, the AI and ML features, particularly the Neural Fuzzing and the LLM interactions, can be resource-intensive. For best performance, especially when scanning large applications or using many parallel agents, a machine with a modern multi-core CPU and at least 16GB of RAM is recommended.

---

**Q: Does ABBH support GPU acceleration?**

**A:** Yes, the machine learning components (specifically the training of fuzzing models) can be configured to leverage NVIDIA GPUs for significant performance improvements. However, running a standard scan does not require a GPU.

---

**Q: How does the tool handle authentication?**

**A:** ABBH can perform authenticated scans. You can provide authentication credentials (such as session cookies, bearer tokens, or API keys) in a custom configuration file. The crawler and all testing agents will then use these credentials for their requests, allowing them to test protected areas of the application.

---

**Q: Can I create my own testing agents?**

**A:** Yes. The framework is designed to be extensible. You can create your own custom agents in Python to test for specific vulnerabilities or to implement unique testing logic. See the [Extensibility and Integration](12_extensibility_and_integration.md) guide for more details.

---

**Q: What is the "Unified Hunter" philosophy?**

**A:** The "Unified Hunter" is the core design philosophy of ABBH. It refers to a single, cohesive workflow that intelligently orchestrates all phases of bug hunting, from reconnaissance to reporting. This contrasts with older models where different testing phases were run as separate, disjointed tasks. In the Unified Hunter model, insights from one phase (like reconnaissance) are seamlessly used to inform the next phase (like testing), creating a powerful feedback loop.