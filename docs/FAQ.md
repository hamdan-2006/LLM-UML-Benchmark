# Frequently Asked Questions

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


## Why are there three schemas?
Because Use Case, Class, and Sequence diagrams encode different constructs. Diagram-specific schemas avoid forcing unlike semantics into one generic structure.

## Why does the evaluator normalize names?
To avoid penalizing superficial variation such as case and whitespace. Normalization does not correct semantic mistakes.

## Why keep raw responses?
They are necessary to audit parsing, formatting failures, refusals, truncation, and evaluator behavior.

## Is Version 1.0 only Task 1?
Task 1 is the implemented release-grade task. Tasks 2–6 define the planned architecture and require later versioned protocols/evaluators.

## Can I use another model?
Yes. Use the same images, canonical prompts, schemas, and evaluator, and report the exact model and deviations.

## Can I retry invalid JSON?
Not in the primary one-run condition. A schema-repair condition is a separate experiment.

## Are related UC/CL/SQ cases scored together?
Not in Task 1. Each diagram is scored independently. Cross-diagram scoring belongs to Task 6.

## What does a high Representation Quality score mean?
The output is machine-usable and complete in form. It may still be semantically wrong, so RQ must be read with SU/RU/BU/FU.

## Can I change a gold answer?
Only through documented review and a versioned correction; never silently.
