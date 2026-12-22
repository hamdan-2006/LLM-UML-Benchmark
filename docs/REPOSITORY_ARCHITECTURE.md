# Repository Architecture

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


```text
LLM-UML-Benchmark/
├── benchmark/              # released cases and index
├── prompts/task1/          # canonical type-specific prompts
├── schemas/task1/          # canonical JSON Schemas
├── providers/              # thin provider adapters
├── evaluation/             # parsing, normalization, scoring, reporting
├── scripts/                # validated command-line entry points
├── config/                 # scopes and experiment settings
├── experiments/            # generated run evidence (not benchmark data)
├── outputs/                # optional derived reports
├── tests/                  # deterministic offline tests
├── docs/                   # authoritative documentation
├── requirements.txt
├── requirements-dev.txt
└── pyproject.toml
```

## Dependency direction

The benchmark specification defines the data and scoring contract. Prompts and schemas implement it. Provider adapters submit inputs but do not define semantics. The evaluation package consumes predictions and gold data but must not modify either.

## Core modules

- **Parsing:** conservative JSON extraction and recovery logging.
- **Validation:** JSON Schema and referential checks.
- **Normalization:** diagram-specific deterministic canonicalization.
- **Comparison:** TP/FP/FN construction for atomic units.
- **Requirements:** normalized character similarity and supported precision for Task 1 UUAF.
- **Aggregation:** category, UUAF dimension, case, and model summaries.
- **Reporting:** CSV/JSON tables and error exports.

## Separation of immutable and generated content

`benchmark/`, released prompts, and released schemas are immutable within a tag. `experiments/` and `outputs/` are generated and should not be packaged as benchmark data unless intentionally archived as baselines.

## Extension points

New providers implement the common adapter interface. New tasks receive separate prompt/schema/evaluator namespaces. New diagram types require a specification, case package, prompt, schema, gold rules, normalization, metrics, and tests before inclusion.
