# UML Understanding Assessment Framework (UUAF)

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


> The filename retains `V2` because it identifies the revised evaluation implementation. It does **not** change the benchmark release name, which remains Version 1.0.

## 1. Purpose

UUAF organizes Task 1 performance into five interpretable dimensions rather than collapsing all behavior into one opaque score.

## 2. Structural Understanding (SU)

SU measures identification of diagram elements and defining properties.

- Use Case: actors and use cases.
- Class: classes/interfaces, attributes, and operations.
- Sequence: participants/lifelines.

The dimension is the macro mean of applicable category F1 values. Empty-category handling follows `METRICS.md`.

## 3. Relationship Understanding (RU)

RU measures whether links are correctly detected, typed, directed, and qualified.

- Use Case: associations, include, extend, and generalization.
- Class: association, aggregation, composition, generalization, realization, dependency, multiplicities/roles.
- Sequence: sender–receiver/message relations may contribute to behavioral rather than RU according to the released evaluator manifest.

The implementation MUST publish category composition so the same evidence is not double-counted silently.

## 4. Behavioral Understanding (BU)

BU applies to Sequence diagrams and measures ordered interaction semantics, including message sequence, direction, labels/types, guards, and fragments. Recommended composition:

`BU = mean(Message F1, Order Accuracy, Fragment/Guard F1)`

Only components represented in the applicable schema are included. For Use Case and Class diagrams, BU is `N/A`.

## 5. Functional Understanding (FU)

FU evaluates grounded functional requirements. Recommended components are requirement F1 and support precision (`1 − unsupported requirement rate`):

`FU = mean(Requirement F1, 1 − Unsupported Rate)`.

This rewards coverage while penalizing plausible but ungrounded additions.

## 6. Representation Quality (RQ)

`RQ = (J + S + C) / 3`, where J is JSON validity, S is schema validity, and C is required-field completeness.

RQ measures output usability, not UML correctness.

## 7. Overall score

The Version 1.0 reference overall score is the arithmetic mean of applicable dimensions:

- Use Case/Class: `Overall = mean(SU, RU, FU, RQ)`.
- Sequence: `Overall = mean(SU, RU, BU, FU, RQ)` when RU is separately defined; if message relationships are wholly assigned to BU, the evaluator manifest must specify the applicable set.

A released evaluator configuration is authoritative. Researchers MUST not compare overall scores computed under different dimension mappings without relabeling them.

## 8. Outputs

The evaluator SHOULD generate:

```text
results/
├── overall_results.csv
├── usecase_results.csv
├── class_results.csv
├── sequence_results.csv
├── task1_case_results.csv
├── task1_summary_v2.json
├── statistics/
└── errors/
```

Every case-level row should include ID, type, domain, complexity, status, validity flags, UUAF dimensions, overall score, and diagnostic TP/FP/FN metrics.

## 9. Aggregation hierarchy

1. normalized atomic comparison;
2. category metrics;
3. dimension score per case;
4. overall score per case;
5. model summaries by type, complexity, domain, and full benchmark.

Aggregation must proceed from stored case evidence, not rounded table values.

## 10. Error taxonomy

Recommended error classes:

- omission;
- unsupported addition;
- wrong entity type;
- wrong relationship type;
- reversed direction;
- wrong multiplicity;
- wrong message order;
- fragment/guard error;
- requirement overreach;
- invalid representation.

Error files SHOULD include case ID, predicted item, expected item where applicable, and category.

## 11. Interpretation cautions

High RQ with low semantic scores indicates well-formed but incorrect output. High recall with low precision indicates over-generation. High SU with low RU indicates element detection without relational understanding. A single overall score should always be accompanied by dimensions.
