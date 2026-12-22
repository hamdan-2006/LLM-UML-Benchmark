# Quick Start

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


For offline reproduction, follow the [full replay guide](../replication/README.md). No credentials or provider calls are needed. The live workflow below requires separately supplied cases and an index. Model requests may incur charges.

## 1. Install

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements-dev.txt
pip install -e .
```

## 2. Configure keys

Copy `.env.example` to `.env` and set only the providers you intend to run. Never commit `.env`.

```text
OPENAI_API_KEY=...
ANTHROPIC_API_KEY=...
GOOGLE_API_KEY=...
```

## 3. Place/verify data

Use the [case layout](../benchmark/README.md) with diagram.png, diagram.puml, metadata.json, gold.json and task1_gold.json. The index belongs at benchmark/index/index.csv.

```bash
python -m scripts.validate_benchmark
```

## 4. Run tests

```bash
pytest -q
```

## 5. Run the nine-case pilot

```bash
python -m scripts.run_task1 --provider openai --scope pilot
python -m scripts.run_task1 --provider claude --scope pilot
python -m scripts.run_task1 --provider gemini --scope pilot
```

## 6. Evaluate

```bash
python -m scripts.evaluate_task1_semantic "experiments/openai/REPLACE_WITH_RUN_ID"
python -m scripts.evaluate_task1_uuaf "experiments/openai/REPLACE_WITH_RUN_ID"
```

Use the corresponding provider folder for other runs.

## 7. Run the full benchmark

Replace `--scope pilot` with `--scope full`. Do not mix pilot and full results in the same summary.

## 8. Check outputs

Confirm the run folder contains a manifest, raw responses, parsed predictions, errors, and case records. Confirm evaluation creates case-level and summary outputs and that attempted/evaluated counts match expectations.

## 9. Common problems

- **API key not set:** set the expected environment variable in the active shell or `.env`.
- **Processed 0 diagrams:** validate index paths and scope configuration.
- **Invalid JSON:** inspect raw output; do not manually edit the scored prediction.
- **Schema errors:** verify the correct diagram-specific prompt/schema was selected.
- **Unequal case counts:** investigate failures before comparing provider means.
