from __future__ import annotations

import os
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    all_present = True
    for provider in ("openai", "claude", "gemini"):
        config = yaml.safe_load(
            (ROOT / "config" / "models" / f"{provider}.yaml").read_text(encoding="utf-8")
        )
        variable = str(config["api_key_environment_variable"])
        present = bool(os.getenv(variable))
        if provider == "gemini":
            present = present or bool(os.getenv("GEMINI_API_KEY"))
            variable = "GEMINI_API_KEY or GOOGLE_API_KEY"
        status = "SET" if present else "MISSING"
        print(f"{provider:8} | {config['model_id']:24} | {variable:32} | {status}")
        all_present = all_present and present

    if not all_present:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
