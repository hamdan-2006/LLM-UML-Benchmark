# Gold-Standard Specification

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


## 1. Purpose

`gold.json` is the canonical answer key for one diagram. It represents intended visible UML semantics under the Version 1.0 annotation rules.

## 2. Annotation sources

Annotators use the PlantUML source and rendered image together for quality assurance. The scored gold standard must reflect what is visible in the released image. Source content that is not rendered or readable must not become hidden gold evidence.

## 3. General rules

- Preserve visible labels and UML meaning.
- Record each unique element once.
- Use canonical relationship direction.
- Record only visible attributes, operations, multiplicities, messages, guards, and fragments.
- Separate structural facts from derived requirements.
- Avoid domain assumptions not represented in the diagram.
- Use empty arrays rather than omitting applicable fields.

## 4. Use Case annotation

Annotate actors, use cases, participation associations, includes, extends, and generalizations. System boundary/title is recorded when visible. Do not infer an actor’s goals beyond linked use cases. Include and extend directions follow the canonical schema, not arrow-text intuition.

## 5. Class annotation

Annotate class/interface names, stereotypes, attributes, operations, parameters, return types, visibility, relationship type, endpoints, labels, roles, and multiplicities where visible. Aggregation and composition are distinct. Generalization, realization, association, and dependency are not interchangeable.

## 6. Sequence annotation

Annotate participants/lifelines, messages in top-to-bottom order, direction, visible labels, message type, guards, activations only if included in the schema, and combined fragments. Return messages are separate when explicitly drawn. Do not infer unshown internal calls.

## 7. Functional requirements

A requirement should:

1. express one primary behavior;
2. identify the system responsibility;
3. be traceable to visible diagram evidence;
4. avoid design assumptions beyond the diagram; and
5. state the intended behavior precisely enough to evaluate a prediction.

Gold requirements may paraphrase diagram labels into grammatical “shall” statements. They should not introduce security, performance, data retention, validation, or exception behavior unless visible.

## 8. Review and adjudication

Recommended process:

- annotator A drafts the gold file;
- reviewer B independently checks image/source alignment;
- disagreements are listed by field;
- adjudicator resolves using documented schema rules;
- final status and reviewer initials/IDs are recorded outside scored content.

## 9. Validation

Gold files MUST pass JSON Schema validation and referential checks. Relationship endpoints must exist. Message orders must be unique/valid. Requirement IDs must be unique. Duplicate normalized elements are errors.

## 10. Ambiguity policy

When a diagram is genuinely ambiguous, the preferred action is to revise the diagram before release. If ambiguity remains, the gold standard MAY encode accepted aliases or alternatives only through a documented evaluator rule applied equally to all predictions.

## 11. Corrections

A gold correction must identify the case, field, rationale, reviewer decision, and expected effect on past results. Historical results should be labeled with the gold version used.
