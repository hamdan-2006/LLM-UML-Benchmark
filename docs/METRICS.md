# Metric Definitions

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


## 1. Set-comparison counts

For a normalized predicted set `P` and gold set `G`:

- `TP = |P ∩ G|`
- `FP = |P − G|`
- `FN = |G − P|`

Precision, recall, and F1 are:

- `Precision = TP / (TP + FP)`
- `Recall = TP / (TP + FN)`
- `F1 = 2 × Precision × Recall / (Precision + Recall)`

When both predicted and gold sets are empty, the released evaluator SHOULD assign 1.0 because the model correctly predicted absence. When only one is empty, F1 is 0. The implementation must state and test this policy.

## 2. Element metrics

Element sets are evaluated by category: actors, use cases, classes, attributes, operations, participants, and other schema-defined units. Composite members use parent-qualified keys (for example, `Book::isbn:String`) to prevent accidental matches across classes.

## 3. Relationship metrics

For Class scoring the reference implementation keeps endpoint order, including plain associations. In the undirected sensitivity check we also allow a reversal for a plain association, moving each multiplicity with its endpoint. We keep direction for all other links. The main analysis keeps leading visibility markers and enclosing square brackets on guards. Each formatting diagnostic varies a single rule.

A relationship key includes type, normalized endpoints, and applicable qualifiers such as multiplicity, label, role, or direction. Directed relationships are order-sensitive. Undirected associations may use canonical endpoint ordering while preserving endpoint-specific multiplicities.

## 4. Message metrics

The base message key contains sender, receiver and normalized label. The type and order terms each add one field to the base key. A sender or receiver discrepancy can affect all three terms.

## 5. Functional-requirement metrics

For Task 1 UUAF we deduplicate normalized requirements and use Python difflib.SequenceMatcher(None, prediction, reference).ratio() with the prediction first. A prediction counts as supported if any ratio reaches 0.70. A reference counts as covered if any prediction reaches 0.70. We combine these two proportions with their harmonic mean. This allows many-to-many matches. The ratio measures character similarity. The config file describes the default coded in evaluation/task1/metrics.py.

The Task 1 composite averages four applicable UUAF dimensions for class and use case diagrams and five for sequence diagrams. The legacy 85/15 overall_score in the metric helper is a separate quantity.

`Unsupported Rate = unmatched predicted requirements / predicted requirements`.

When no requirements are predicted, unsupported rate is 0 by convention, while recall reflects omissions.

## 6. Representation Quality components

- `J = 1` if the raw/recovered output is valid JSON; else `0`.
- `S = 1` if it conforms to the canonical diagram-specific schema; else `0`.
- `C = number of required top-level keys present / number of required top-level keys`.

`RQ = (J + S + C) / 3`.

Presence does not imply semantic correctness. Representation Quality is therefore reported separately from understanding dimensions.

## 7. Macro and micro aggregation

- **Case macro:** arithmetic mean of case-level scores, giving each diagram equal weight.
- **Category macro:** mean across element/relationship categories, giving each applicable category equal weight.
- **Micro:** sum TP/FP/FN across cases before computing metrics.

Version 1.0 primary comparisons SHOULD use case-macro dimension scores, with micro results provided diagnostically.

## 8. Validity rates

JSON validity rate and schema validity rate equal valid cases divided by attempted cases. Failed/empty cases count as invalid unless the report explicitly distinguishes service failures from model-format failures.

## 9. Missing/applicable dimensions

Behavioral Understanding is not applicable to Use Case and Class diagrams. It MUST be excluded from their overall denominator rather than scored as zero.

## 10. Confidence and statistical testing

For one response per diagram, paired model comparisons may use nonparametric repeated-measures methods because each model is evaluated on the same cases. Reports should identify the unit, correction for multiple comparisons, effect sizes where possible, and limitations of one-run sampling.

## Checks on overlapping measures

The Sequence scorer compares sender, receiver and label for message identity. The typed and ordered terms add type and position respectively. Two dimensions directly include message F1. In the archived outputs ordered-message F1 equals message F1 on all 90 Sequence responses. These three slots carry 30% together. The alternative weights and the separate check omitting requirement F1 appear in the [replication guide](../replication/README.md). The main scores retain the original weights. The Use Case schema validates field types. A separate link audit compares each endpoint with the actor and use case lists in the same response.

## Matching empty lists and distinguishing message types

Two empty lists earn F1 = 1. Each low Use Case has three matching empty relationship categories and exact associations for every model. These scores alone provide no evidence that the model could detect a relationship of each absent kind. A Sequence message can have the right label, order and endpoints but the wrong type. We score type in relationships. We score format after recovery and use a separate strict_format sensitivity check for direct parsing. See the [replay guide](../replication/README.md).
