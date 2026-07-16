# Evaluation Protocol

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


## 1. Preconditions

Evaluation requires a frozen benchmark version, canonical schemas/prompts, gold-standard package, prediction archive, normalizer version, evaluator configuration, and run manifest.

## 2. Evaluation pipeline

1. discover attempted case records;
2. verify diagram IDs and scope;
3. load raw response and prediction;
4. parse/recover according to policy;
5. validate JSON and schema;
6. normalize gold/prediction by type;
7. compute atomic and category comparisons;
8. compute requirements metrics;
9. compute UUAF dimensions and overall score;
10. generate summaries, statistics, and error reports.

## 3. Referential validation

Before semantic scoring, the evaluator checks that relationship endpoints reference declared entities, message orders are valid, and type-specific fields appear only where permitted. Violations remain schema/semantic errors; they are not silently repaired.

## 4. Matching policy

Exact normalized matching is preferred for named UML elements and relationship tuples. Controlled alias tables MAY resolve documented equivalents (for example, visibility symbols and words). Requirement matching may use a frozen semantic method with one-to-one assignment. Matcher model/version and threshold MUST be reported.

## 5. Case inclusion

All cases in the declared scope are included in validity and success accounting. A semantically scoreable but schema-invalid case may receive diagnostic semantic metrics; this exception must be consistent. API failures should be reported separately and should not disappear from denominators.

## 6. Aggregation and comparison

Report means by model, diagram type, complexity, and optionally domain. Preserve case-level paired observations for model comparisons. Never average provider summaries with unequal case coverage without weighting and disclosure.

## 7. Statistical analysis

For three or more models evaluated on the same cases, a Friedman test is an appropriate omnibus nonparametric comparison when assumptions and study design support it. Significant results may be followed by paired post-hoc tests with a stated multiplicity correction. Report exact sample size and avoid treating repeated rubric components from one case as independent cases.

## 8. Re-evaluation

Predictions should be reusable under a later evaluator only if the report labels both original and new evaluator versions. A metric change must not overwrite historical results.

## 9. Minimum report tables

- run completion and validity;
- overall and dimension means;
- means by diagram type;
- means by complexity;
- case-level audit table;
- significant pairwise comparisons, if tested;
- error-frequency summary.

## 10. Verification tests

The evaluator test suite SHOULD cover empty-set conventions, duplicate handling, directionality, multiplicity endpoint preservation, message order, schema failures, JSON recovery, aliases, requirement assignment, missing dimensions, and aggregation.
