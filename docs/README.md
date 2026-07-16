# LLM-UML Benchmark v1.0 — Documentation

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


This directory is the authoritative documentation set for **LLM-UML Benchmark v1.0**, a controlled benchmark for evaluating multimodal large language models on UML-diagram understanding. The benchmark specification defines the research object; the reference implementation, prompts, schemas, dataset packages, and evaluators implement that specification.

## Reading order

1. [BENCHMARK_SPEC.md](BENCHMARK_SPEC.md) — authoritative benchmark definition.
2. [DATASET_SPEC.md](DATASET_SPEC.md) — dataset composition, case packaging, and quality controls.
3. [TASKS.md](TASKS.md) — task catalog and implementation status.
4. [TASK1_PROTOCOL.md](TASK1_PROTOCOL.md) — operational protocol for the implemented task.
5. [JSON_SCHEMA.md](JSON_SCHEMA.md) — canonical diagram-specific output contracts.
6. [PROMPTS.md](PROMPTS.md) — provider-independent prompt protocol.
7. [GOLD_STANDARD.md](GOLD_STANDARD.md) — annotation and answer-key rules.
8. [EVALUATION_FRAMEWORK_V2.md](EVALUATION_FRAMEWORK_V2.md) and [METRICS.md](METRICS.md) — UUAF dimensions and metric definitions.
9. [EXPERIMENT_CONTROLS.md](EXPERIMENT_CONTROLS.md) and [REPRODUCIBILITY.md](REPRODUCIBILITY.md) — controlled execution and replication.
10. [QUICK_START.md](QUICK_START.md) — practical repository use.

## Normative language

The terms **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** indicate requirement strength. A benchmark run is conforming only when it satisfies all MUST/MUST NOT statements applicable to its declared scope.

## Version 1.0 scope boundary

Version 1.0 contains 90 diagram cases: 30 Use Case, 30 Class, and 30 Sequence diagrams, balanced across Low, Medium, and High complexity. Task 1 is the release-grade implemented task. Tasks 2–6 are part of the benchmark roadmap and may be prototyped, but they must not be reported as Version 1.0 leaderboard results until their protocols, gold standards, and evaluators are released and versioned.
