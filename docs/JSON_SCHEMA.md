# Canonical JSON Schema Guide

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


## 1. Purpose

The canonical schemas impose a common output contract across providers while preserving diagram-specific semantics. The machine-readable JSON Schema files in `schemas/task1/` are authoritative; this guide explains their intended meaning.

## 2. Common conventions

- Output is one JSON object.
- Unknown or absent collections are represented as empty arrays, not prose.
- Names preserve visible diagram wording where possible.
- Every entity is listed once after normalization.
- Relationship endpoints refer to named entities in the same object.
- Derived requirements must be grounded in diagram content.
- Additional undeclared properties SHOULD be rejected to prevent provider-specific extras.

## 3. Common fields

| Field | Type | Meaning |
|---|---|---|
| `diagram_id` | string | Case ID supplied by the harness or expected by protocol; must not be guessed from image semantics |
| `diagram_type` | enum | `UseCase`, `Class`, or `Sequence` |
| `system_name` | string | Visible system/boundary/title name, or empty string when absent |
| `system_description` | string | Concise grounded summary of the modeled system |
| `functional_requirements` | array | Atomic requirements supported by visible elements/relationships |

If diagram ID is not given to the model, the harness MAY insert it outside the scored semantic payload. The selected implementation must be consistent across providers.

## 4. Use Case output contract

Recommended canonical shape:

```json
{
  "diagram_type": "UseCase",
  "system_name": "Appointment System",
  "actors": [{"name": "Patient", "kind": "primary"}],
  "use_cases": [{"name": "Book Appointment"}],
  "associations": [{"actor": "Patient", "use_case": "Book Appointment"}],
  "include_relationships": [],
  "extend_relationships": [],
  "generalizations": [],
  "system_description": "A system that allows patients to manage appointments.",
  "functional_requirements": [
    {"id": "FR1", "text": "The system shall allow a patient to book an appointment."}
  ]
}
```

### Use Case fields

- `actors`: visible external roles; `kind` is optional unless encoded in the machine schema.
- `use_cases`: visible system functions represented by use-case ovals.
- `associations`: actor-to-use-case participation links.
- `include_relationships`: directed base-to-included use-case relations.
- `extend_relationships`: directed extension-to-base relations, following the released endpoint convention.
- `generalizations`: specialized-to-general actor or use-case relations, with an explicit entity category where needed.

The prompt and evaluator MUST use the same directional convention for `include`, `extend`, and generalization.

## 5. Class output contract

```json
{
  "diagram_type": "Class",
  "system_name": "Library Domain Model",
  "classes": [
    {
      "name": "Book",
      "stereotype": "",
      "attributes": [{"name": "isbn", "type": "String", "visibility": "private"}],
      "operations": [{"name": "isAvailable", "parameters": [], "return_type": "Boolean", "visibility": "public"}]
    }
  ],
  "relationships": [
    {
      "type": "association",
      "source": "Member",
      "target": "Book",
      "source_multiplicity": "0..*",
      "target_multiplicity": "0..*",
      "label": "borrows"
    }
  ],
  "system_description": "A domain model for library borrowing.",
  "functional_requirements": []
}
```

### Class fields

- `classes`: class/interface names and visible compartments.
- `attributes`: name, optional type, visibility, static/derived indicators when represented.
- `operations`: name, parameters, return type, and visibility when visible.
- `relationships`: association, aggregation, composition, generalization, realization, and dependency.
- multiplicity values preserve canonical notation such as `1`, `0..1`, `*`, and `1..*`.

Operations must not be inferred merely from narrative expectations. Only visible members are structural gold elements.

## 6. Sequence output contract

```json
{
  "diagram_type": "Sequence",
  "system_name": "Login Interaction",
  "participants": [
    {"name": "User", "kind": "actor"},
    {"name": "AuthService", "kind": "participant"}
  ],
  "messages": [
    {
      "order": 1,
      "sender": "User",
      "receiver": "AuthService",
      "label": "submitCredentials()",
      "message_type": "synchronous",
      "guard": ""
    }
  ],
  "fragments": [],
  "system_description": "An interaction for user authentication.",
  "functional_requirements": []
}
```

### Sequence fields

- `participants`: actors, objects, services, databases, or other lifelines visible in the diagram.
- `messages`: ordered interactions with sender, receiver, label, and type.
- `order`: total order assigned from top to bottom under the released convention.
- `message_type`: synchronous, asynchronous, return, create, destroy, or other allowed enum.
- `guard`: visible condition attached to a message or fragment.
- `fragments`: combined fragments such as `alt`, `opt`, `loop`, `par`, `break`, and `critical`, including operands/guards when represented.

Message ordering is semantic and MUST not be normalized away.

## 7. Functional requirements

Each requirement object SHOULD contain a stable ID and one atomic statement. Requirements should use system-focused language, remain testable where possible, and be directly supported by one or more diagram elements. Unsupported domain assumptions are false positives.

## 8. Required-field completeness

Completeness is the number of required schema fields present divided by the number required for the applicable diagram type. A present but wrong value counts as present for completeness but may fail schema or semantic scoring.

## 9. Schema evolution

Adding optional compatible fields may justify a minor release. Renaming/removing fields, changing relationship direction, changing enums, or altering required status is incompatible and requires a major version unless the field was demonstrably erroneous and corrected under the documented policy.
