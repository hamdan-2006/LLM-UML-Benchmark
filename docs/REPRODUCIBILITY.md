# Reproducibility Protocol

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


For offline reproduction, follow the [full replay guide](../replication/README.md). No credentials or provider calls are needed. The live workflow below requires separately supplied cases and an index. Model requests may incur charges.

## 1. Environment

Recommended minimums:

- Python 3.11+
- Java 11+
- a pinned PlantUML release
- pinned Python dependencies from lock/requirements files
- provider SDK versions recorded in the run manifest

## 2. Reproducibility layers

- **Data:** release tag, case index, file checksums.
- **Instrument:** prompt/schema versions and hashes.
- **Execution:** exact models, settings, dates, SDKs, retries.
- **Evaluation:** parser, normalizer, evaluator, matcher versions.
- **Reporting:** scripts/configuration used to produce tables.

## 3. Illustrative run documentation

```json
{
  "benchmark_version": "1.0",
  "task": "task1",
  "scope": "full",
  "provider": "openai",
  "model": "gpt-4.1",
  "run_count": 1,
  "temperature": 0.2,
  "top_p": 1.0,
  "max_output_tokens": 4096,
  "prompt_version": "1.0",
  "schema_version": "1.0",
  "evaluation_version": "1.0.0",
  "started_at_utc": "YYYY-MM-DDTHH:MM:SSZ",
  "environment": {"python": "3.11.x", "sdk": "..."}
}
```

## 4. Reference workflow

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
pip install -e .
python -m scripts.check_api_environment
python -m scripts.validate_benchmark
pytest -q
python -m scripts.run_task1 --provider openai --scope full
python -m scripts.evaluate_task1_semantic "experiments/openai/REPLACE_WITH_RUN_ID"
python -m scripts.evaluate_task1_uuaf "experiments/openai/REPLACE_WITH_RUN_ID"
```

Repeat the run/evaluation commands for Claude and Gemini.

## 5. Determinism

Evaluation and normalization MUST be deterministic. API generation may remain nondeterministic even with low temperature. If providers support seeds, record them but do not assume identical output across time or infrastructure.

## 6. Artifact retention

Archive run manifests, raw outputs, parsed predictions, error logs, case-level results, summary files, software commit hash, and environment export. Do not archive API keys.

## 7. Reproduction checklist

A third party should be able to identify the exact benchmark tag, obtain case files, verify checksums, install dependencies, validate the dataset, rerun a provider, and evaluate archived predictions. Any unavailable proprietary model or changed API must be stated as a reproducibility constraint.
