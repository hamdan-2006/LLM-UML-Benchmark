# Contributing

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


## Contributions welcomed

Issue reports, documentation corrections, tests, provider adapters, evaluator improvements, development cases, and proposals for new tasks/diagram types are welcome.

## Requirements

A contribution affecting benchmark semantics must include rationale, affected specification sections, tests, migration/compatibility impact, and proposed version change. Dataset cases require source, image, metadata, gold, validation success, and independent review evidence.

## Pull-request checklist

- no secrets or generated caches;
- formatting/lint/tests pass;
- documentation and changelog updated;
- new metrics include equations and edge-case tests;
- schema/prompt changes include new hashes/versions;
- released artifacts are not silently rewritten.

## Research integrity

Do not tune benchmark instruments against hidden/test answers and then present results as blind. Disclose conflicts, prior access, and deviations.
