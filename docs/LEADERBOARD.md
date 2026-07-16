# Leaderboard Policy

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


Version 1.0 leaderboard entries must identify model/provider, exact execution date, full or pilot scope, run count, prompt/schema/evaluator versions, overall score, UUAF dimensions, validity rates, and an accessible prediction archive.

## Required columns

| Model | Date | Scope | Cases | SU | RU | BU | FU | RQ | Overall | Schema valid |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|

BU is shown as N/A for aggregate views that exclude Sequence behavior or reported separately for Sequence cases.

## Submission checks

Entries are rejected or labeled noncomparable when they use modified prompts, extra repair turns, different gold standards, undisclosed case exclusions, nonreleased schemas, or inaccessible case-level predictions.

No official scores are inserted in this documentation package because leaderboard values must be generated from validated archived runs.
