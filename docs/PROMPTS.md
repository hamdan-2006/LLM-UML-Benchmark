# Canonical Prompt Protocol

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


## 1. Principle

Prompts are controlled benchmark instruments. The same diagram-type prompt MUST be used across OpenAI, Claude, and Gemini. Provider-specific prompt optimization is outside the controlled comparison and must be reported as a separate experimental condition.

## 2. Historical trial prompts

The files [usecase.md](../prompts/task1/usecase.md), [class.md](../prompts/task1/class.md) and [sequence.md](../prompts/task1/sequence.md) contain the actual instructions and JSON examples. Each prompt requests visible information, identifies required fields and asks for JSON without commentary or Markdown fences. The schema files are for validation after parsing. Each prompt lists functional_requirements without explicitly requesting inference. The schemas allow empty lists.

## 3. Shared instructions

All providers receive the same prompt for a given diagram type. For historical replays use the saved prompt snapshots. Changing the wording defines a new trial.

## 4. Diagram-specific instructions

- Use Case requests visible labels and lists the fields for associations, inclusion, extension and generalization.
- Class requests visible declarations and multiplicities. It does not explicitly list visibility symbols, although the primary scorer retains them.
- Sequence requests participant and message order and gives a fragment example. It does not prescribe bracket handling for guard labels.

## 5. Provider adapters

Adapters MAY:

- encode the image according to the provider SDK;
- place the canonical text in a provider-supported message role;
- request JSON mode when it does not semantically change the contract; and
- map common settings to provider parameter names.

Adapters MUST NOT add provider-specific examples, reasoning instructions, schema simplifications, retry corrections, or semantic hints.

## 6. Prompt versioning

Every prompt file SHOULD begin with metadata or have a manifest containing task, diagram type, benchmark version, prompt version, and checksum. Every run records the checksum. Any semantic prompt change requires a benchmark/prompt version update and cannot be mixed silently with earlier runs.

## 7. Prompt-development firewall

Test-set outputs SHOULD not be used repeatedly to tune prompts. Prompt development should use synthetic development diagrams or a declared development split. After freezing, prompt files and hashes are fixed before the comparative run.

## 8. Output examples

Examples can improve format compliance but can also leak conventions and bias content. If examples are used, they MUST be generic, identical across providers, unrelated to released test cases, and included in the prompt version/hash. Version 1.0 should prefer schema-defined formatting over case-like demonstrations.

## 9. Nonconforming prompt conditions

Results are not directly comparable when one provider receives chain-of-thought instructions, extra retries, different field definitions, a different schema, diagram-specific hints, or different examples.
