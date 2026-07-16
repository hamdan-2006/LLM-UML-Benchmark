# Root Repository Recommendations

## Keep

The following root folders are appropriate and should remain:

- `.github/`
- `benchmark/`
- `config/`
- `docs/`
- `evaluation/`
- `experiments/`
- `prompts/`
- `providers/`
- `schemas/`
- `scripts/`
- `tests/`

The following root files should also remain:

- `.env.example`
- `.gitignore`
- `CITATION.cff`
- `LICENSE`
- `pyproject.toml`
- `README.md`
- `requirements.txt`
- `requirements-dev.txt`

## Required checks

1. Ensure `providers/`, `evaluation/`, and `scripts/` contain `__init__.py` files if they are installed as Python packages.
2. Ensure `experiments/`, `benchmark/cases/`, and `benchmark/index/` contain `.gitkeep` files so the empty folders remain in Git.
3. Confirm that every command declared in `pyproject.toml` points to an existing function named `main`.
4. Confirm that all paths named in `README.md` and the documentation exist with matching capitalization.
5. Do not commit generated model outputs, API keys, private data, or unpublished benchmark cases.

## Do not add unless the code uses them

Avoid introducing duplicate folders such as `outputs/`, `results/`, or `data/` when the current architecture already uses `experiments/` and `benchmark/`. Duplicate artifact locations make the benchmark harder to reproduce.

## Recommended future additions

These are useful but not mandatory for the initial v1.0 release:

- `SECURITY.md` for vulnerability and credential-disclosure reporting;
- `MANIFEST.in` if prompts, schemas, or configuration files must be included in a built Python distribution;
- a dependency lock file or release-specific frozen environment file;
- GitHub issue and pull-request templates;
- a release workflow after the repository and DOI are finalized.
