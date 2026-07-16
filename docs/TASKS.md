# Task Catalog

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


## Status notation

- **Implemented:** protocol, prompt, schema/gold format, evaluator, and release artifacts are available.
- **Planned:** benchmark architecture reserves the task, but Version 1.0 does not claim release-grade results.

## Task 1 — Diagram → Structured UML JSON (**Implemented**)

Given one UML diagram image, return a diagram-specific JSON object containing visible elements, typed relationships, a concise grounded system description, and diagram-supported functional requirements. Evaluation uses schema validation, deterministic normalization, set comparison, requirement matching, and UUAF aggregation.

## Task 2 — Diagram → Functional Requirements (**Planned**)

Generate a numbered set of atomic, testable functional requirements grounded only in the diagram. A future release must define requirement units, semantic matching, unsupported-claim handling, and acceptable paraphrase policy independently of Task 1.

## Task 3 — Diagram → PlantUML (**Planned**)

Reconstruct executable PlantUML that captures the source diagram's semantics. Future evaluation should separate syntax validity, render success, structural equivalence, relationship equivalence, and visual similarity.

## Task 4 — Diagram → Natural-Language Explanation (**Planned**)

Explain the diagram for a systems-analysis audience. A future protocol must distinguish factual coverage, coherence, unsupported claims, and pedagogical usefulness.

## Task 5 — Diagram → Question Answering (**Planned**)

Answer diagram-grounded questions covering elements, relationships, behavior, constraints, and implications. Future releases must publish question sets, answer keys, and scoring rules.

## Task 6 — Cross-Diagram Reasoning (**Planned**)

Reason across related Use Case, Class, and Sequence diagrams to identify traceability, consistency, omissions, and contradictions. This task requires linked case packages and cross-diagram gold standards.

## Release rule

A planned task becomes implemented only through a versioned release containing its normative protocol, canonical prompts, answer-key specification, evaluator, tests, example outputs, and reporting template.
