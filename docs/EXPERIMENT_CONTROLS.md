# Experimental Controls

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


## Reference configuration

| Control | Version 1.0 setting |
|---|---|
| Models | OpenAI `gpt-4.1`; Anthropic `claude-sonnet-5`; Google `gemini-3.1-pro-preview` |
| Runs per diagram | 1 |
| Temperature | 0.2 for GPT-4.1 and Gemini, provider default for Claude |
| Top-p | 1.0 for GPT-4.1 and Gemini, provider default for Claude |
| Max output tokens | 4,096 for GPT-4.1 and 8,192 for Claude and Gemini |
| Context | One independent request per case |
| Input | Identical released PNG |
| Prompt | Identical diagram-type prompt across providers |
| Evaluation | Identical parser, schema, normalizer, gold, evaluator |

Exact provider model IDs returned/configured at execution time MUST be recorded because aliases may change. If a listed model is unavailable, the replacement creates a new experimental condition and must be named explicitly.

## Settings held fixed within providers

- diagram content and rendering;
- prompt wording and schema;
- case scope and order policy;
- decoding parameters where supported;
- run count;
- output-token ceiling;
- retry policy;
- parser/evaluator versions;
- requirement matcher configuration.

## Uncontrolled/provider-specific factors

All 90 archived PNGs contain compressed PlantUML source in image metadata. The runner supplied the PNG and the prompt. It did not separately send the source, schema or reference answer. We cannot determine whether provider preprocessing exposed the metadata to the models. A pixel-only comparison would require new trials using images stripped of source metadata.

Provider infrastructure, hidden system behavior, model revisions behind aliases, image preprocessing, safety systems, and nondeterminism may differ. These limitations should be acknowledged rather than treated as controlled.

## One-run rationale and limitation

One run per case controls cost and provides a uniform snapshot across 90 cases. It does not estimate within-model response variability. Results must therefore be interpreted as performance under the recorded execution, not a stable distributional estimate.

## Temporal control

Comparative runs SHOULD occur within a narrow date window. Dates, model identifiers, SDK versions, and API response metadata are recorded. Repeating the benchmark later should be treated as a temporal replication.

## No corrective prompting

Models receive no feedback after an invalid or incorrect answer. Schema-validation retries are prohibited in the primary condition because they create an interactive repair task.

## Environment variables

Keys are supplied through environment variables such as `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, and `GOOGLE_API_KEY`. Secrets are never committed or logged.
