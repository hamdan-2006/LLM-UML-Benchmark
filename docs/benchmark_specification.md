# LLM-UML Benchmark Specification v1.0

**Version:** 1.0.0

**Status:** Stable Release

**Benchmark Name:** LLM-UML Benchmark

---

# 1. Purpose

The LLM-UML Benchmark is a standardized benchmark for evaluating multimodal
large language models (LLMs) on UML diagram understanding tasks.

The benchmark provides a reproducible framework for measuring how accurately
LLMs interpret UML diagrams and transform them into structured,
machine-processable representations.

The benchmark standardizes

- benchmark tasks,
- benchmark datasets,
- gold standards,
- evaluation metrics,
- statistical analyses,
- leaderboard generation,
- reproducibility requirements.

Version 1.0 defines the benchmark for **Task 1: Diagram-to-Structured UML**.

Future benchmark releases will extend the specification to additional UML
understanding tasks while maintaining backward compatibility whenever
possible.

---

# 2. Design Principles

The benchmark is designed according to the following principles.

## Standardization

All evaluated models receive identical benchmark inputs, prompts, output
schemas, and evaluation procedures.

## Fairness

The benchmark minimizes provider-specific optimizations by enforcing
canonical prompts and canonical output schemas.

## Reproducibility

All benchmark scores are generated automatically from deterministic
evaluation procedures.

## Transparency

The benchmark provides complete evaluation protocols, scoring procedures,
statistical analyses, and benchmark metadata.

## Extensibility

New benchmark tasks, UML diagram types, and evaluation metrics can be added
without modifying previous benchmark versions.

---

# 3. Benchmark Architecture

The benchmark consists of six major components.

```text
Benchmark Specification
        │
        ▼
Benchmark Tasks
        │
        ▼
Benchmark Dataset
        │
        ▼
Gold Standards
        │
        ▼
Evaluation Framework
        │
        ▼
Statistical Analysis
        │
        ▼
Leaderboard
```

The specification defines the benchmark.

The implementation executes the benchmark.

---

# 4. Benchmark Tasks

Version 1.0 officially supports the following benchmark task.

## Task 1

Diagram → Structured UML

Input

- UML diagram image

Output

- canonical JSON representation

Evaluation

- UML Understanding Assessment Framework (UUAF)

Status

Implemented

---

Future benchmark versions will support

## Task 2

Diagram → Functional Requirements

Status

Planned

---

## Task 3

Diagram → PlantUML

Status

Planned

---

## Task 4

Diagram → Natural Language Explanation

Status

Planned

---

## Task 5

Diagram Question Answering

Status

Planned

---

## Task 6

Cross-Diagram Reasoning

Status

Planned

---

# 5. Benchmark Dataset

Version 1.0 contains

- 90 benchmark cases

distributed as

- 30 Use Case diagrams
- 30 Class diagrams
- 30 Sequence diagrams

Each diagram belongs to one of three benchmark complexity levels

- Low
- Medium
- High

Each complexity level contains ten benchmark cases for every UML diagram
type.

The benchmark uses balanced benchmark construction across

- diagram type,
- complexity,
- application domain.

---

# 6. Benchmark Case Structure

Each benchmark case contains

```text
Case ID

Diagram Type

Complexity

Application Domain

Diagram Image

Canonical Schema

Gold Standard

Metadata
```

Each benchmark case is uniquely identified by its benchmark identifier.

Example

```text
UC001

CL014

SQ027
```

---

# 7. Canonical Output Contract

Task 1 requires every evaluated model to produce a canonical JSON document.

The benchmark provides

- diagram-specific output prompts,
- diagram-specific JSON schemas,
- deterministic schema validation.

Provider-specific output formats are not permitted.

The canonical output contract ensures that all models are evaluated using
identical machine-processable representations.

---

# 8. Gold Standards

Every benchmark case includes an expert-developed gold standard.

Gold standards define

- structural elements,
- UML relationships,
- behavioral semantics,
- functional requirements.

Gold standards are version controlled and benchmark-specific.

---

# 9. Evaluation Framework

Version 1.0 uses the UML Understanding Assessment Framework (UUAF).

UUAF evaluates five dimensions.

## Structural Understanding

Measures recognition of UML entities.

---

## Relationship Understanding

Measures correctness of UML relationships.

---

## Behavioral Understanding

Measures behavioral semantics for UML Sequence diagrams.

---

## Functional Understanding

Measures agreement with expert-developed functional requirements.

---

## Representation Quality

Measures production of machine-processable outputs.

---

## Overall Composite UUAF Score

The benchmark computes an overall score from the five UUAF dimensions.

---

# 10. Statistical Evaluation

The benchmark automatically computes

- descriptive statistics,
- Friedman omnibus tests,
- Holm-adjusted Wilcoxon comparisons,
- Kendall's W effect sizes,
- benchmark leaderboards.

Diagram-type analyses are performed separately for

- Use Case diagrams,
- Class diagrams,
- Sequence diagrams.

Behavioral Understanding is evaluated using only Sequence diagrams because
behavioral semantics are defined exclusively for UML Sequence diagrams.

---

# 11. Benchmark Leaderboard

Models are ranked according to the Overall Composite UUAF Score.

The leaderboard is automatically generated by the benchmark analysis
pipeline.

Published leaderboard entries should include

- model name,
- provider,
- benchmark version,
- benchmark task,
- evaluation date,
- overall score,
- UUAF dimension scores.

---

# 12. Repository Structure

```text
benchmark/
evaluation/
providers/
prompts/
schemas/
scripts/
experiments/
outputs/
docs/
```

The benchmark specification is implementation-independent.

The repository provides one reference implementation.

Alternative implementations must conform to this specification.

---

# 13. Reproducibility

Benchmark execution requires

- benchmark dataset,
- canonical prompts,
- canonical schemas,
- gold standards,
- evaluation framework.

Given identical benchmark inputs and model outputs, compliant benchmark
implementations shall produce identical evaluation results.

---

# 14. Versioning

The benchmark follows Semantic Versioning.

Major versions

Introduce benchmark-breaking changes.

Minor versions

Add benchmark functionality while maintaining compatibility.

Patch versions

Correct implementation issues without modifying benchmark semantics.

Example

```text
v1.0.0
```

---

# 15. Scope of Version 1.0

Version 1.0 officially standardizes

- Task 1
- Use Case diagrams
- Class diagrams
- Sequence diagrams
- UUAF evaluation
- statistical analysis
- benchmark leaderboard

Future benchmark releases will extend the benchmark to additional UML
diagram types, benchmark tasks, evaluation procedures, and leaderboards
while preserving the benchmark philosophy defined in this specification.

---

# 16. Citation

If you use the LLM-UML Benchmark in academic research, please cite the
benchmark paper and reference the benchmark version used in the evaluation.

Always report

- benchmark version,
- benchmark task,
- evaluated models,
- evaluation date,
- repository release,
- any benchmark modifications.

This information is necessary to ensure reproducibility and meaningful
comparison across benchmark studies.go 