# LLM–UML Benchmark v1.0

A reproducible, multi-provider benchmark for evaluating how well multimodal large language models interpret UML diagrams.

Version 1.0 implements **Task 1: Diagram → Structured UML JSON** for three UML diagram types:

- Use case diagrams
- Class diagrams
- Sequence diagrams

The benchmark uses diagram-specific canonical schemas and prompts, consistent experimental controls across providers, deterministic normalization, and the UML Understanding Assessment Framework (UUAF) for evaluation.

## Offline replay

The repository contains code, prompts, schemas and summary metadata. The case tree, index and responses travel separately. A checkout suffices for unit tests. For offline replay, supply an extracted data bundle containing the archived records, input snapshots, corrections and score comparisons. No credentials or provider calls are needed.

After installation, run these commands from the repository root. Choose a fresh output path outside the bundle.

~~~sh
python -B -m scripts.replay_task1 /path/to/bundle --output replay_runs
python -B -m scripts.analyze_experiments --experiments replay_runs --output replay_results
~~~

The first command checks the archived responses with the original and corrected references, verifies the scores and exports corrected assessments. Omit --output for a read-only check. The second command calculates per-diagram, per-type, complexity and scenario results. See [analysis](docs/analysis.md) and [metrics](docs/METRICS.md). The bundle's own scripts also reproduce its graphics and supplemental analyses.

### Full offline analysis with replication bundle 1.4.0

For all supplementary tables and figures, start in a fresh Python 3.12 environment with a separately supplied, extracted version 1.4.0 bundle. Choose a new destination outside the bundle.

~~~sh
python -m pip install -r replication/requirements.txt
python -B replication/reproduce.py --bundle /path/to/bundle --out ../rebuilt
~~~

This pipeline uses repository code, verifies the supplied manifest and checks the rebuilt results against the archived tables. The [replication guide](replication/README.md) describes the matched tests, alternate scoring rules and limits of the original prompts and reference answers. Benchmark version 1.0.0 identifies the historical inputs. The replay release has its own version.

For pooled inference use cluster_omnibus.csv and cluster_paired.csv from this full runner. The smaller script exports the same current tests in table3_current_tests.csv and pooled_block_pairs.csv. Its table4_principal_tests.csv retains the nominal historical tests. The full runner adds exact tests by scenario and domain, score-weight diagnostics, two proposed Class corrections, message and link audits, and agreement within complexity levels. It preserves the archived responses.

The 1.4.0 replay adds a [parser recovery comparison](replication/README.md#parser-recovery-and-the-score-comparison), a domain-level sensitivity check for reviewer contrasts and diagnostics for message types and matching empty sets. The baseline scores stay unchanged.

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
benchmark/           Metadata and schemas with space for separately supplied cases and index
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

Run the offline tests on the checkout. For live experiments, supply the separate case tree and credentials before running the environment and benchmark checks.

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

## Evaluate a new run

For new predictions, install the corrected case tree and validate it first. This command reads local task1_gold.json files directly. Use scripts.replay_task1 above to check archived and corrected versions side by side.

```sh
python -m scripts.evaluate_task1_uuaf experiments/PROVIDER/RUN_FOLDER
```

The semantic script and the legacy summary use different rules. The semantic and UUAF scripts can overwrite shared assessment and detail files. Use isolated copies if comparing evaluators. Read the UUAF case table for publication scores. Do not mix the other evaluator's diagnostics or weighted summaries with UUAF scores.

## Reproducing the Statistical Analysis


After completing and evaluating the full Task 1 experiments, run the
benchmark analysis pipeline from the repository root:

```bash
python -m scripts.analyze_experiments \
    --experiments experiments \
    --output reproduced_analysis
```

The analyzer summarizes the supplied runs. It keeps the legacy output filenames for compatibility. Use the standalone bundle for its complete tables and figures.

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
