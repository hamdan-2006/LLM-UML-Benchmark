# Canonical Prompt Protocol

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


## 1. Principle

Prompts are controlled benchmark instruments. The same diagram-type prompt MUST be used across OpenAI, Claude, and Gemini. Provider-specific prompt optimization is outside the controlled comparison and must be reported as a separate experimental condition.

## 2. Prompt requirements

Each Task 1 prompt MUST:

- identify the UML diagram type;
- instruct the model to use only visible evidence;
- define every required output field;
- define relationship direction and enums;
- prohibit Markdown, commentary, and unsupported assumptions;
- require empty arrays for absent elements;
- require exactly one JSON object;
- include or bind to the canonical schema; and
- state that names should preserve visible labels.

## 3. Shared instruction core

```text
Analyze the supplied UML diagram image. Use only information visible in the diagram. Return exactly one valid JSON object that conforms to the specified schema. Do not include Markdown fences, explanations, notes, or text outside the JSON object. Do not invent elements, relationships, multiplicities, messages, guards, or requirements. Use empty arrays when an allowed element type is not present.
```

## 4. Diagram-specific sections

### Use Case

The prompt defines actors, use cases, actor–use-case associations, `include`, `extend`, and generalization. It explicitly fixes endpoint direction.

### Class

The prompt defines classes/interfaces, attributes, operations, visibility, types, parameters, multiplicities, and relationship kinds. It warns against inferring hidden members.

### Sequence

The prompt defines participants, top-to-bottom message order, sender/receiver direction, message type, guards, and combined fragments. It warns against reordering interactions.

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
