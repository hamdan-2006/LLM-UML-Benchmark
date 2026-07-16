# Versioning Policy

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


The benchmark uses semantic-style versioning for research artifacts.

- **Major:** incompatible task, schema, directionality, core metric, or benchmark-definition change.
- **Minor:** compatible new cases, implemented tasks, diagram types, optional fields, or substantial new metrics.
- **Patch:** corrected case/gold/documentation/implementation defect that preserves intended contract.

Every result must name the benchmark version and evaluator version. Released tags are immutable. A patch correction must list affected cases and expected scoring impact. Model aliases and rerun dates do not change the benchmark version but do create distinct run records.
