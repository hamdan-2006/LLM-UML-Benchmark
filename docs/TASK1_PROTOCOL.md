# Task 1 Protocol — Diagram → Structured UML JSON

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


## 1. Objective

Task 1 measures whether a multimodal model can convert the semantics visible in a UML diagram into a standardized JSON representation suitable for deterministic automated evaluation.

## 2. Unit of analysis

The unit is one model response to one diagram under one declared run configuration. With one run per case and 90 cases, a provider produces 90 prediction records. Failed calls remain part of the audit trail.

## 3. Inputs

The runner MUST provide exactly:

1. the released `diagram.png` bytes;
2. the canonical prompt matching the diagram type; and
3. transport-level instructions needed to submit an image and receive text.

The runner MUST NOT expose PlantUML source, metadata, gold standard, related diagrams, expected complexity, or prior model answers.

**Historical input exception.** All 90 archived PNGs contain compressed PlantUML source in image metadata. The runner supplied the PNG and the prompt. It did not separately send the source, schema or reference answer. We cannot determine whether provider preprocessing exposed the metadata to the models. A pixel-only comparison would require new trials using images stripped of source metadata.

## 4. Outputs

The expected response is one JSON object conforming to `schemas/task1/<diagram-type>.schema.json`. The object includes common identification/description fields plus type-specific elements and relationships. Required fields MUST be present even when their value is an empty array.

## 5. Canonical prompts

The prompt set contains one prompt for each type:

- `prompts/task1/usecase.md`
- `prompts/task1/class.md`
- `prompts/task1/sequence.md`

Every provider MUST receive identical semantic instructions and field definitions. Provider adapters MAY change message-envelope syntax only.

## 6. Controlled execution

Version 1.0 reference controls:

| Parameter | Value |
|---|---|
| Providers | OpenAI, Anthropic Claude, Google Gemini |
| Runs per case | 1 |
| Temperature | 0.2 for GPT-4.1 and Gemini, provider default for Claude |
| Top-p | 1.0 for GPT-4.1 and Gemini, provider default for Claude |
| Maximum output tokens | 4,096 for GPT-4.1 and 8,192 for Claude and Gemini |
| Prompt | Same type-specific prompt across providers |
| Image | Same released PNG bytes |
| Parser/evaluator | Same version across providers |

If an API does not expose or honor a parameter, the run record MUST state that fact. A provider-specific default MUST not be reported as explicitly controlled.

## 7. Run order

Case order SHOULD be fixed by configuration or a recorded deterministic shuffle. A fresh request is sent for each diagram. Conversational state MUST NOT carry between cases.

## 8. Retry policy

Automatic retries MAY occur only for transport errors, rate limits, or service unavailability. A retry MUST use the same input and settings and MUST be logged. Semantic dissatisfaction, invalid JSON, or schema failure is not a valid reason to rerun unless the study explicitly defines a multi-attempt condition. The first completed response is the scored response under a one-run design.

## 9. Raw evidence

For every attempt, preserve:

- diagram ID and image checksum;
- provider and exact model ID;
- prompt name/version/hash;
- request settings;
- timestamps and latency where available;
- raw response text;
- provider response/request identifier where permitted;
- token usage where available;
- status and error details.

API keys and sensitive headers MUST NOT be logged.

## 10. Parsing

Parsing proceeds conservatively:

1. attempt direct JSON parsing;
2. if necessary, remove a single Markdown code fence;
3. if necessary, identify one unambiguous top-level JSON object;
4. check for recoverable missing closing delimiters,
5. reject output with no recoverable object or multiple ambiguous objects.

The parser MUST preserve the raw response and record whether recovery was applied. It MUST NOT add missing semantic content.

In the archived replay, recovery removed Markdown fences from 33 responses and completed closing delimiters for 13 others. We report direct and recovered validity separately.

## 11. Schema validation

The parsed object is validated against the diagram-specific canonical schema. Validation output SHOULD include boolean validity and a list of violated paths/rules. Schema-invalid predictions may still receive semantic diagnostic scores if the evaluator can safely map fields, but representation quality records the failure.

## 12. Normalization

Normalization is applied separately to prediction and gold data. Allowed operations include Unicode normalization, trimming, whitespace collapse, case folding for comparison, punctuation normalization, deterministic ordering, and explicitly documented UML aliases. IDs and names in archived raw outputs remain unchanged.

Not allowed: adding omitted entities, converting a wrong relationship type to the expected type, guessing message order, or deleting unsupported content merely to improve score.

## 13. Scoring

Scoring produces:

- JSON validity;
- schema validity;
- required-field completeness;
- element-level TP/FP/FN, precision, recall, and F1;
- relationship-level TP/FP/FN, precision, recall, and F1;
- sequence behavioral measures where applicable;
- requirement coverage/F1 and unsupported requirement rate;
- UUAF dimension scores; and
- an overall score under the released aggregation rule.

Definitions are in `METRICS.md` and `EVALUATION_FRAMEWORK_V2.md`.

## 14. Failure handling

| Failure | Required treatment |
|---|---|
| API/transport failure after policy | status=`failed`; no fabricated prediction |
| Empty response | invalid/failed output; retain raw evidence |
| Invalid JSON | JSON validity=0; attempt only documented recovery |
| Wrong schema/type | schema validity=0; score only safely comparable fields |
| Refusal | retain refusal text; mark non-success |
| Truncation | record finish reason; score returned content without completion |

## 15. Required run outputs

Recommended structure:

```text
experiments/<provider>/<run-id>/
├── run_manifest.json
├── raw/<diagram-id>.txt
├── predictions/<diagram-id>.json
├── records.jsonl
└── errors.jsonl
```

Evaluation adds case-level CSV/JSON, summaries, statistics, and error-analysis files.

## 16. Pilot scope

The reference nine-case pilot is `CL001`, `CL011`, `CL021`, `SQ001`, `SQ011`, `SQ021`, `UC001`, `UC011`, and `UC021`. It is intended to validate the pipeline across type and complexity. It is not a substitute for the 90-case experiment.

## 17. Interpretation

Task 1 measures diagram-to-structured interpretation under a constrained output contract. It does not independently measure the quality of free-form explanations, executable reconstruction, cross-diagram consistency, or human usefulness.
