# Grammar-Based Fuzzing with FANDANGO

ABBH integrates **FANDANGO**, a highly sophisticated, grammar-based fuzzing engine. This moves beyond traditional fuzzing by understanding the underlying language or protocol of the target, allowing it to generate inputs that are both syntactically correct and semantically plausible.

## What is Grammar-Based Fuzzing?

Traditional fuzzers often generate random or malformed inputs. While this can find simple bugs, it is often ineffective against complex targets that expect highly structured data (e.g., APIs, complex file formats, network protocols).

Grammar-based fuzzing starts with a formal **grammar** that defines the rules of the target language. The fuzzer then uses this grammar to generate inputs that conform to these rules. This allows it to:
-   Penetrate deeper into the application's logic.
-   Satisfy initial parsing and validation checks.
-   Discover more complex and subtle vulnerabilities.

## The FANDANGO Engine

FANDANGO is a state-of-the-art fuzzer that forms a key part of ABBH's testing capabilities.

### Key Features:

1.  **Grammar-Driven Generation**:
    -   FANDANGO uses grammars (defined in a custom `.fan` format or converted from standard formats like ANTLR) to produce valid inputs. For example, when fuzzing a SQL parser, it will generate syntactically correct SQL queries, not just random strings.

2.  **Constraint Solving**:
    -   This is one of FANDANGO's most powerful features. It can solve complex constraints to generate inputs that satisfy specific semantic conditions.
    -   **Example**: Imagine a protocol where a `length` field must match the actual length of a `payload` field. A traditional fuzzer would almost never get this right. FANDANGO can be told about this constraint and will automatically generate inputs where the `length` field is always correct, allowing it to test the deeper logic that processes the `payload`.

3. **Evolutionary Algorithms**:
    -   FANDANGO uses evolutionary algorithms to "evolve" its inputs over time. It starts with a population of valid inputs and then applies mutation and crossover operations to create new inputs.
    -   Inputs that trigger interesting behavior (e.g., new code coverage, slower response times) are considered "fitter" and are more likely to be used to generate the next generation of inputs. This process, guided by advanced fitness functions, allows the fuzzer to automatically home in on buggy parts of the code.

4.  **Grammar-Based Mutation**:
    -   When FANDANGO mutates an input, it does so in a way that respects the grammar. Instead of flipping random bits, it might replace a valid keyword with another valid keyword, or a number with another number. This "smart" mutation is far more efficient at finding logic bugs than simple, random mutation.

## How ABBH Uses FANDANGO

FANDANGO is not just a standalone tool; it is deeply integrated into the ABBH workflow.

1.  **Automatic Grammar Inference**:
    -   For common protocols and data formats (e.g., HTTP, JSON, SQL), ABBH can automatically select a pre-defined grammar. For more complex or proprietary targets, it can attempt to infer a basic grammar by observing valid application traffic.

2.  **LLM-Assisted Constraint Generation**:
    -   The Central Reasoning Engine (LLM) can analyze application logic to suggest constraints for FANDANGO. For example, if it sees JavaScript code like `if (user_role === 'admin')`, it can instruct FANDANGO to generate inputs where the `user_role` field is specifically set to "admin" to test privileged functionality.

3.  **Targeted Fuzzing**:
    -   Instead of fuzzing the entire application, the Pipeline Orchestrator directs the `NeuralFuzzerAgent` (which uses FANDANGO) to fuzz specific, high-value targets identified during the reconnaissance and hypothesis generation phases. This focuses the power of the fuzzer where it is most likely to yield results.

## FANDANGO CLI Interface and Usage

FANDANGO provides a command-line interface for direct interaction and advanced usage. The CLI allows users to:

- Generate fuzzing inputs from grammar files
- Parse and validate inputs against grammars
- Execute evolutionary algorithms with custom parameters
- Convert between different grammar formats (ANTLR, DTD, etc.)

### Example CLI Commands:

```bash
# Generate inputs using a grammar file
python -m abbh.fuzzing.fandango -g my_grammar.fan --population-size 50 --generations 10

# Parse an input against a grammar
python -m abbh.fuzzing.fandango -g my_grammar.fan --parse "valid_input_string"

# Convert ANTLR grammar to FANDANGO format
python -m abbh.fuzzing.fandango --convert-grammar input.g4 output.fan
```

## Integration with Neural Fuzzing Components

FANDANGO integrates with several neural network-based fuzzing components:

- **CharRNNFuzzer**: Uses character-level RNN for grammar-aware fuzzing
- **Seq2SeqProtocolFuzzer**: Applies sequence-to-sequence models for protocol-specific fuzzing
- **ParallelFuzzingExecutor**: Executes multiple FANDANGO instances in parallel
- **PCSGFuzzer**: Implements Probabilistic Context-Sensitive Grammar fuzzing
- **SeedScheduler**: Uses Thompson sampling for intelligent seed scheduling

## Example: Fuzzing a Custom Image Parser

Imagine an application that accepts a custom image format with a header containing a `magic_number`, `width`, `height`, and `data_length`.

-   A **traditional fuzzer** would send random bytes, and it would be extremely unlikely to ever generate a valid header that gets past the initial parsing stage.
-   **FANDANGO**, given a grammar for the image format, would:
    1.  Always generate the correct `magic_number`.
    2. Generate various valid values for `width` and `height`.
    3.  Crucially, it would use its constraint solver to ensure that the `data_length` field always matches the actual length of the image data it generates.
    4. It would then apply grammar-based mutations to the image data itself, which is far more likely to trigger a bug in the complex image rendering logic than simply corrupting the header.