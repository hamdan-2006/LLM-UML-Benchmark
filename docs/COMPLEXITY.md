# Complexity Taxonomy

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


## 1. Purpose

Complexity labels stratify performance by interpretation demand. They are assigned within each diagram type, not from a single universal element-count threshold.

## 2. Shared dimensions

Reviewers consider element count, relationship count and diversity, nesting/branching, semantic density, label complexity, and visual crossing or layout burden. Domain familiarity alone must not determine complexity.

## 3. Use Case criteria

- **Low:** few actors/use cases, mostly direct associations, little or no include/extend/generalization.
- **Medium:** moderate element count, multiple actors, and at least one non-association relationship or shared use-case structure.
- **High:** dense actor/use-case network, several relationship types, generalized actors/use cases, or multiple chained/nested dependencies.

## 4. Class criteria

- **Low:** few classes, simple attributes/operations, and basic associations.
- **Medium:** moderate classes and members, multiplicities, and more than one relationship type.
- **High:** dense model with inheritance/interface structures, aggregation/composition, multiple multiplicities/roles, and substantial member detail.

## 5. Sequence criteria

- **Low:** few participants and a short linear message flow.
- **Medium:** more participants/messages, returns, guards, or one combined fragment.
- **High:** long or branching interaction with multiple fragments, loops/alternatives, nested conditions, asynchronous/creation/destruction semantics, or repeated cross-lifeline coordination.
