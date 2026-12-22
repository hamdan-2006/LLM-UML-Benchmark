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

The historical UUAF replay checks the schema after parsing and compares normalized tuples with the reference. The full replay then checks Use Case endpoints against the declarations in each response. This separate diagnostic found eight incorrect fields in four schema-valid responses. It changes no score. Future trials can require referential integrity as a separate condition.

## 4. Matching policy

Task 1 UUAF compares normalized UML elements and relationship tuples exactly. For requirements it uses Python difflib.SequenceMatcher with the normalized prediction first and the normalized reference second. A character similarity ratio of 0.70 or greater qualifies. Multiple items may share a match. The one-to-one sensitivity check maximizes the number of matches, then total similarity. The historical prompts ask for visible information and list a functional_requirements field. The schemas allow an empty list and the instructions do not explicitly ask for inference. Interpret this outcome as lexical agreement with the given key. Repeated Class templates and assumptions beyond the image limit its interpretation. Report the matcher and threshold.

## 5. Case inclusion

All cases in the declared scope are included in validity and success accounting. A semantically scoreable but schema-invalid case may receive diagnostic semantic metrics; this exception must be consistent. API failures should be reported separately and should not disappear from denominators.

## 6. Aggregation and comparison

Report means by model, diagram type, complexity, and optionally domain. Preserve case-level paired observations for model comparisons. Never average provider summaries with unequal case coverage without weighting and disclosure.

## 7. Statistical analysis

For three or more models evaluated on the same cases, a Friedman test is an appropriate omnibus nonparametric comparison when assumptions and study design support it. Report all three paired contrasts per outcome with Holm adjustment. Treat contrasts from a nonsignificant omnibus family as exploratory. Report exact sample size and avoid treating repeated rubric components from one case as independent cases.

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

## Post hoc checks

Use the [full replay](../replication/README.md) for clustered pooled tests, the guard punctuation check, reviewer comparisons by complexity and link checks within Use Case responses. The historical labels and responses remain fixed. The two proposed Class multiplicities allow shared catalog access in CL001 and optional scheduling in CL030. Acceptance still requires an explicit constraint. Revised diagrams and prompts require separate trials.

The 1.4.0 replay retains direct parse outcomes separately from schema validation. It tests withholding only the format dimension for repaired objects, preserving recovered content. These post hoc checks include scenario and domain sign assignments for the 12 paired rating criteria. No archived response or baseline score changes.
