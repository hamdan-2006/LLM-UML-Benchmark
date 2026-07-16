# LLM–UML Benchmark v1.0

A reproducible, multi-provider benchmark for evaluating how well multimodal large language models interpret UML diagrams.

Version 1.0 implements **Task 1: Diagram → Structured UML JSON** for three UML diagram types:

- Use case diagrams
- Class diagrams
- Sequence diagrams

The benchmark uses diagram-specific canonical schemas and prompts, consistent experimental controls across providers, deterministic normalization, and the UML Understanding Assessment Framework (UUAF) for evaluation.

## Current release scope

| Component | Version 1.0 status |
|---|---|
| Task 1: Diagram → Structured UML JSON | Implemented |
| Use case diagrams | Supported |
| Class diagrams | Supported |
| Sequence diagrams | Supported |
| Low, medium, and high complexity | Supported |
| OpenAI provider adapter | Supported |
| Anthropic Claude provider adapter | Supported |
| Google Gemini provider adapter | Supported |
| Tasks 2–6 | Planned extensions |

## Repository structure

```text
.github/             Continuous-integration workflows
benchmark/           Benchmark cases, metadata, gold standards, and indexes
config/              Model, provider, experiment, and evaluation configuration

docs/                Authoritative benchmark documentation

evaluation/          Parsing, normalization, matching, scoring, and reporting
experiments/         Generated experiment runs; contents are not committed
prompts/task1/        Canonical Task 1 prompts by diagram type
providers/            Provider-specific API adapters
schemas/task1/        Canonical Task 1 JSON Schemas
scripts/              Command-line experiment and evaluation utilities
tests/                Deterministic offline tests
```

The documentation in `docs/` defines the benchmark. The source code implements that specification.

## Installation

### 1. Create and activate a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
source .venv/bin/activate
```

### 2. Install the project

```bash
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
pip install -e .
```

Python 3.11 or 3.12 is recommended.

## Configure provider credentials

Copy `.env.example` to `.env`, then add only the API keys required for the providers you plan to run.

```powershell
Copy-Item .env.example .env
```

```bash
cp .env.example .env
```

Never commit `.env` or expose API keys in experiment artifacts.

## Validate the repository

Run the environment and benchmark checks before starting an experiment:

```bash
python -m scripts.check_api_environment
python -m scripts.validate_benchmark
python -m pytest -q -m "not live_api"
```

The default test suite is offline and does not call paid model APIs.

## Run Task 1

Pilot runs:

```bash
python -m scripts.run_task1 --provider openai --scope pilot
python -m scripts.run_task1 --provider claude --scope pilot
python -m scripts.run_task1 --provider gemini --scope pilot
```

Full runs:

```bash
python -m scripts.run_task1 --provider openai --scope full
python -m scripts.run_task1 --provider claude --scope full
python -m scripts.run_task1 --provider gemini --scope full
```

A full run requires complete benchmark cases and a valid full-case configuration.

## Evaluate a run

```bash
python -m scripts.evaluate_task1_semantic experiments/<provider>/<run-folder>
python -m scripts.evaluate_task1_uuaf experiments/<provider>/<run-folder>
```

## Reproducing the Statistical Analysis


After completing and evaluating the full Task 1 experiments, run the
benchmark analysis pipeline from the repository root:

```bash
python -m scripts.analyze_experiments \
    --experiments experiments \
    --output reproduced_analysis

The evaluator produces case-level scores, diagram-type summaries, detailed matching results, error-analysis files, and descriptive statistics inside the selected run directory.

## Reproducibility requirements

Every reported experiment should preserve:

- benchmark version and case manifest;
- provider and exact model identifier;
- generation parameters;
- prompt and schema snapshots;
- input and artifact hashes;
- API response metadata and token usage when available;
- execution timestamps and durations;
- parsing, JSON-recovery, and schema-validation status;
- evaluator and normalization versions.

See `docs/REPRODUCIBILITY.md` and `docs/EXPERIMENT_CONTROLS.md` for the complete protocol.

## Documentation

Start with:

- `docs/BENCHMARK_SPEC.md`
- `docs/QUICK_START.md`
- `docs/TASK1_PROTOCOL.md`
- `docs/JSON_SCHEMA.md`
- `docs/EVALUATION_PROTOCOL.md`
- `docs/REPRODUCIBILITY.md`

## Citation

Citation metadata is provided in `CITATION.cff`. Add the final repository URL and archival DOI when the public release is created.

## License

The software and documentation are distributed under the MIT License. Verify that diagram images, datasets, and third-party materials are also eligible for public redistribution before including them in a release.
