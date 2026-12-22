# LLM-UML Benchmark v1.0 Specification

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


## 1. Purpose

LLM-UML Benchmark v1.0 evaluates whether a multimodal large language model can interpret a UML diagram and return a machine-evaluable, diagram-specific representation without relying on provider-specific output conventions. The benchmark separates **model capability** from **formatting variability** by imposing canonical prompts, canonical JSON Schemas, common experimental controls, and one evaluation pipeline across providers.

The benchmark is designed for controlled comparison, reproducible research, error analysis, and future extension. It is not a claim that diagram interpretation alone demonstrates complete systems-analysis competence.

## 2. Research objectives

The benchmark supports six analytical objectives:

1. measure correct identification of UML elements;
2. measure correct interpretation of relationships;
3. measure behavioral understanding for interaction diagrams;
4. measure grounded functional understanding through diagram-supported requirements;
5. measure representation quality and machine usability; and
6. compare performance by model, diagram type, complexity, and domain.

These objectives are operationalized through the UML Understanding Assessment Framework (UUAF), defined in `EVALUATION_FRAMEWORK_V2.md`.

## 3. Design principles

### 3.1 Specification-centered architecture

The specification is the benchmark's primary artifact. Dataset builders, prompts, schemas, provider adapters, normalizers, evaluators, and reports MUST implement the specification rather than redefine it.

### 3.2 Provider independence

A provider receives the same diagram image and the same diagram-type prompt as every other provider. Provider adapters MAY translate transport-level parameters into SDK syntax, but MUST NOT alter task content, schema meaning, scoring, or gold standards.

### 3.3 Diagram-specific contracts

Use Case, Class, and Sequence diagrams contain different semantic constructs. Version 1.0 therefore uses a separate canonical schema and prompt for each diagram type. A single generic schema is nonconforming.

### 3.4 Gold-standard grounding

Predictions are compared with curated `gold.json` files. The evaluator MUST not infer a new answer key from model output. Corrections to released gold standards require documented review and a version increment.

### 3.5 Transparent aggregation

Every aggregate score MUST be traceable to case-level counts and dimension scores. Reports MUST retain TP, FP, FN, precision, recall, and F1 wherever set comparison is used.

### 3.6 Immutable released data

A tagged release is immutable. Corrected cases are published in a later patch/minor release with a changelog entry and affected-case list.

## 4. Version 1.0 benchmark composition

| Diagram type | Low | Medium | High | Total |
|---|---:|---:|---:|---:|
| Use Case | 10 | 10 | 10 | 30 |
| Class | 10 | 10 | 10 | 30 |
| Sequence | 10 | 10 | 10 | 30 |
| **Total** | **30** | **30** | **30** | **90** |

Case identifiers use `UC###`, `CL###`, and `SQ###`. The numeric portion MAY link conceptually related diagrams across types (for example, `UC001`, `CL001`, and `SQ001`), but each diagram remains independently scored unless a cross-diagram task explicitly declares otherwise.

## 5. Supported tasks

Version 1.0 defines a six-task benchmark architecture:

| ID | Task | Version 1.0 status |
|---|---|---|
| Task 1 | Diagram → Structured UML JSON | **Implemented and normative** |
| Task 2 | Diagram → Functional Requirements | Planned extension |
| Task 3 | Diagram → PlantUML | Planned extension |
| Task 4 | Diagram → Natural-Language Explanation | Planned extension |
| Task 5 | Diagram → Question Answering | Planned extension |
| Task 6 | Cross-Diagram Reasoning | Planned extension |

Only Task 1 results may be labeled “LLM-UML Benchmark v1.0 results” without an additional experimental qualifier.

## 6. Task 1 input and output

### 6.1 Input

Each model receives:

- one rendered PNG diagram;
- the canonical prompt for that diagram type;
- the corresponding canonical output contract embedded in or referenced by the prompt; and
- no gold-standard content, PlantUML source, filename-derived semantic hints, or answers from related cases.

**Historical input exception.** All 90 archived PNGs contain compressed PlantUML source in image metadata. The runner supplied the PNG and the prompt. It did not separately send the source, schema or reference answer. We cannot determine whether provider preprocessing exposed the metadata to the models. A pixel-only comparison would require new trials using images stripped of source metadata.

### 6.2 Output

The model MUST return one JSON object conforming to the diagram-specific schema. Markdown fences, commentary, and explanations outside the JSON object are prohibited by the prompt. The parser MAY recover a single unambiguous JSON object from benign wrappers, but recovery is recorded and does not erase raw-output evidence.

## 7. Canonical case package

Each released diagram case SHOULD contain:

```text
<DIAGRAM_ID>/
├── diagram.puml
├── diagram.png
├── metadata.json
└── gold.json
```

`diagram.puml` is the controlled source; `diagram.png` is the model input; `metadata.json` stores indexing and provenance fields; `gold.json` stores the complete answer key. File responsibilities are defined in `DATASET_SPEC.md` and `GOLD_STANDARD.md`.

## 8. Complexity levels

Complexity is classified as Low, Medium, or High using diagram-type-specific structural criteria. Complexity is not determined solely by image size or line count. It reflects the number of semantic elements, relationship diversity, interaction depth, and interpretation burden. Full rules appear in `COMPLEXITY.md`.

## 9. Experimental conformance

A conforming controlled comparison MUST:

- use the released diagram image without modification;
- use the released diagram-type prompt without provider-specific semantic edits;
- use one declared run count consistently;
- record exact provider/model identifiers and execution date;
- record temperature, top-p, token limit, and other available decoding settings;
- preserve raw responses and parsed predictions;
- use the released parser, normalizer, schema, and evaluator versions; and
- report exclusions, failures, retries, and recovery actions.

## 10. Evaluation architecture

Evaluation has five stages:

1. **Capture:** preserve raw provider response and run metadata.
2. **Parse:** extract the intended JSON object without silently rewriting semantics.
3. **Validate:** test JSON validity, schema validity, and required-field completeness.
4. **Normalize:** apply deterministic, diagram-specific comparison normalization.
5. **Score:** compare prediction with the gold standard and aggregate UUAF dimensions.

Normalization may standardize superficial variation such as whitespace, case, punctuation, ordering, and documented aliases. It MUST NOT invent omitted elements, merge distinct semantic entities without an explicit rule, or repair incorrect UML meaning.

## 11. UUAF dimensions

- **Structural Understanding (SU):** identification of diagram elements and their defining attributes.
- **Relationship Understanding (RU):** identification and typing of UML relationships.
- **Behavioral Understanding (BU):** interpretation of ordered interactions, messages, guards, and behavioral flow; applicable primarily to Sequence diagrams.
- **Functional Understanding (FU):** extraction of requirements grounded in visible diagram semantics.
- **Representation Quality (RQ):** validity, schema compliance, and completeness of the machine-readable response.

Dimension definitions, applicability, and aggregation rules are normative in `EVALUATION_FRAMEWORK_V2.md`.

## 12. Reporting requirements

A benchmark report MUST include:

- benchmark release/version;
- task and scope;
- exact model IDs;
- date(s) of execution;
- number of attempted, successful, failed, and evaluated cases;
- overall and diagram-type scores;
- complexity-stratified results;
- dimension-level results;
- schema/JSON validity rates;
- case-level outputs or a stable archive reference;
- run controls and evaluator version; and
- limitations, retries, exclusions, and deviations.

Mean scores alone are insufficient. Set-based dimensions MUST retain count-level audit data.

## 13. Baselines and leaderboard

A baseline is a fully specified run using a released benchmark version and conforming protocol. Leaderboard entries MUST be reproducible from archived predictions and metadata. A leaderboard MUST not compare runs that silently use different prompts, schemas, case subsets, gold revisions, or run aggregation policies.

## 14. Data leakage and contamination

Researchers MUST disclose known overlap between benchmark cases and model training, fine-tuning, prompt development, or public examples. Prompt tuning on test cases is prohibited for a blind evaluation. Development cases, if supplied, MUST be distinct and labeled.

## 15. Limitations

Version 1.0 uses controlled, synthetically authored UML diagrams and a finite set of domains. It does not directly measure performance on hand-drawn diagrams, industrial repositories, incomplete models, collaborative elicitation, downstream implementation quality, or deployment outcomes. One run per case estimates controlled point performance rather than sampling variability.

## 16. Governance and change control

Changes are governed by `VERSIONING.md`. Schema changes, metric changes, corrected gold standards, added cases, and task releases MUST be documented in `CHANGELOG.md`. Release validation follows `RELEASE_VALIDATION.md`.

## 17. Citation

Use the citation instructions in `CITATION.md`. Until the archival paper record is finalized, repository users SHOULD cite the benchmark version, release tag, authors, year, and stable repository or DOI.
