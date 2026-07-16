# Dataset Specification

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


## 1. Dataset purpose

The Version 1.0 dataset provides a balanced, controlled collection of UML diagrams for evaluating visual-to-structured interpretation. It contains 90 independently scoreable diagrams across three UML types and three complexity levels.

## 2. Composition

| Diagram type | IDs | Low | Medium | High | Total |
|---|---|---:|---:|---:|---:|
| Use Case | `UC001`–`UC030` | 10 | 10 | 10 | 30 |
| Class | `CL001`–`CL030` | 10 | 10 | 10 | 30 |
| Sequence | `SQ001`–`SQ030` | 10 | 10 | 10 | 30 |

Recommended numbering convention: 001–010 Low, 011–020 Medium, and 021–030 High. If the released index differs, the index is authoritative.

## 3. Case package

```text
benchmark/
├── index.json
├── usecase/<ID>/
├── class/<ID>/
└── sequence/<ID>/
```

Each case directory contains:

| File | Role | Model-visible? |
|---|---|---|
| `diagram.puml` | Canonical source used to render and audit the diagram | No |
| `diagram.png` | Fixed multimodal input | Yes |
| `metadata.json` | Indexing, provenance, type, domain, complexity, links | No |
| `gold.json` | Canonical answer key | No |

## 4. Required metadata

```json
{
  "diagram_id": "UC001",
  "diagram_type": "UseCase",
  "domain": "Service Portal",
  "complexity": "Low",
  "benchmark_version": "1.0",
  "source_format": "PlantUML",
  "image_file": "diagram.png",
  "source_file": "diagram.puml",
  "gold_file": "gold.json",
  "related_diagrams": ["CL001", "SQ001"]
}
```

Required fields are `diagram_id`, `diagram_type`, `domain`, `complexity`, `benchmark_version`, `image_file`, and `gold_file`. Optional provenance fields MAY include author, creation date, renderer version, checksum, review status, and related diagrams.

## 5. Image-generation controls

All PNGs SHOULD be rendered from the released PlantUML sources using a documented PlantUML and Java version. A release MUST avoid manual post-render editing. Rendering parameters, fonts, theme, scale, and background SHOULD remain consistent. Every image MUST be readable at its released resolution and MUST contain no answer-key annotations.

Recommended validation:

- PlantUML source parses successfully;
- PNG exists and is nonempty;
- expected diagram title/type is visible where intended;
- text is not clipped;
- connectors and arrowheads are mostly discernible;
- no unintended filename/path metadata appears in the image;
- source and image checksums are recorded for release.

## 6. Domains

Cases may use domains such as service portals, healthcare, e-commerce, education, banking, inventory, reservations, transportation, and administration. Domain distribution SHOULD reduce repeated templates and prevent a single vocabulary from dominating results. Domain is a stratification variable, not a score.

## 7. Complexity balance

Each diagram type contains equal Low, Medium, and High subsets. Complexity assignments MUST follow `COMPLEXITY.md` and SHOULD be independently reviewed. Complexity labels are stored in metadata and MUST not be revealed in the model prompt unless complexity classification is itself the task.

## 8. Gold-standard separation

Gold standards MUST be created from intended UML semantics and reviewed independently of model predictions. Model outputs MUST NOT be used to retroactively redefine the answer key. Ambiguities discovered during evaluation are resolved through documented adjudication and versioned correction.

## 9. Dataset index

`index.json` SHOULD contain one record per diagram with paths and stratification variables. The index MUST be validated for unique IDs, valid enum values, existing files, and correct totals.

Example:

```json
{
  "benchmark_version": "1.0",
  "cases": [
    {
      "diagram_id": "UC001",
      "diagram_type": "UseCase",
      "complexity": "Low",
      "domain": "Service Portal",
      "case_path": "usecase/UC001"
    }
  ]
}
```

## 10. Quality-assurance workflow

1. Author PlantUML source and intended semantics.
2. Render the image under controlled settings.
3. Create metadata and gold standard.
4. Run schema and referential-integrity checks.
5. Conduct visual review against source.
6. Conduct semantic review of gold standard.
7. Resolve disagreements and record reviewer status.
8. Freeze checksums and package release.

At least one reviewer other than the original case author SHOULD verify each gold standard.

## 11. Leakage controls

The released evaluation interface supplies only the PNG and canonical prompt. Scripts MUST not expose source, metadata, gold, related-case files, or directory labels to the model. Logs SHOULD confirm the exact transmitted image and prompt hash.

## 12. Split policy

Version 1.0 may be evaluated as a complete 90-case set or a declared pilot subset. The recommended pilot contains one Low, Medium, and High case from each diagram type (nine cases total). Pilot results MUST be labeled pilot and MUST not be presented as full benchmark results.

## 13. Dataset statistics to publish

A release summary SHOULD report counts by diagram type, complexity, and domain; element and relationship distributions; image dimensions; average source length; and validation status. These statistics describe the dataset and MUST not reveal hidden gold content in a blind setting.

## 14. Licensing and ethical use

The dataset release MUST identify its license and any third-party dependencies. Cases should avoid personally identifiable information, real credentials, confidential organizational structures, and copyrighted proprietary diagrams.

## 15. Corrections

A correction requires the affected ID, problem description, old/new checksums, gold/schema impact, evaluator impact, and release version. Silent replacement is prohibited.
