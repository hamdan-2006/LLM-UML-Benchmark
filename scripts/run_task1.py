from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import yaml
from jsonschema import Draft202012Validator

from providers.factory import create_provider
from evaluation.parser.json_response import parse_json_response


PROMPT_MAP = {
    "UseCase": "usecase.md",
    "Class": "class.md",
    "Sequence": "sequence.md",
}

SCHEMA_MAP = {
    "UseCase": "usecase.schema.json",
    "Class": "class.schema.json",
    "Sequence": "sequence.schema.json",
}


def load_yaml(path: Path) -> dict[str, Any]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            data,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def sha256(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(
            lambda: file.read(65536),
            b"",
        ):
            digest.update(chunk)

    return digest.hexdigest()


def discover(case_ids: list[str]) -> list[dict[str, str]]:
    index_path = ROOT / "benchmark" / "index" / "index.csv"

    with index_path.open(
        newline="",
        encoding="utf-8",
    ) as file:
        rows = list(csv.DictReader(file))

    if not case_ids:
        return rows

    allowed = set(case_ids)

    selected = [
        row
        for row in rows
        if row["id"] in allowed
    ]

    discovered = {
        row["id"]
        for row in selected
    }

    missing = sorted(allowed - discovered)

    if missing:
        raise ValueError(
            f"Cases absent from benchmark index: {missing}"
        )

    return selected


def schema_errors_to_json(
    issues: list[Any],
) -> list[dict[str, str]]:
    return [
        {
            "path": ".".join(
                str(value)
                for value in issue.path
            ),
            "message": issue.message,
        }
        for issue in issues
    ]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Run UMLBench Task 1 using OpenAI, Claude, or Gemini."
        )
    )

    parser.add_argument(
        "--provider",
        required=True,
        choices=[
            "openai",
            "claude",
            "gemini",
        ],
    )

    parser.add_argument(
        "--scope",
        default="pilot",
        choices=[
            "pilot",
            "full",
        ],
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    model_config_path = (
        ROOT
        / "config"
        / "models"
        / f"{args.provider}.yaml"
    )

    scope_config_path = (
        ROOT
        / "config"
        / (
            "pilot_cases.yaml"
            if args.scope == "pilot"
            else "full_cases.yaml"
        )
    )

    model_config = load_yaml(model_config_path)
    scope_config = load_yaml(scope_config_path)

    cases = discover(
        scope_config.get(
            "case_ids",
            [],
        )
    )

    provider = create_provider(
        model_config["provider"]
    )

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%dT%H%M%SZ")

    run_id = (
        f"{args.provider}_task1_"
        f"{args.scope}_{timestamp}"
    )

    run_root = (
        ROOT
        / "experiments"
        / args.provider
        / run_id
    )

    run_root.mkdir(
        parents=True,
        exist_ok=False,
    )

    manifest: list[dict[str, Any]] = []

    for position, row in enumerate(
        cases,
        start=1,
    ):
        diagram_id = row["id"]
        diagram_type = row["diagram_type"]

        case_path = ROOT / row["path"]

        prompt_path = (
            ROOT
            / "prompts"
            / "task1"
            / PROMPT_MAP[diagram_type]
        )

        schema_path = (
            ROOT
            / "schemas"
            / "task1"
            / SCHEMA_MAP[diagram_type]
        )

        prompt = prompt_path.read_text(
            encoding="utf-8"
        )

        schema = load_json(schema_path)

        validator = Draft202012Validator(
            schema
        )

        output_dir = (
            run_root
            / "cases"
            / diagram_id
            / "run_001"
        )

        output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        (
            output_dir
            / "prompt_snapshot.md"
        ).write_text(
            prompt,
            encoding="utf-8",
        )

        save_json(
            output_dir
            / "schema_snapshot.json",
            schema,
        )

        started = time.perf_counter()

        status = "success"
        error_text: str | None = None
        schema_valid = False
        direct_json_valid = False
        recovered_json_valid = False
        json_recovery_method: str | None = None

        try:
            result = provider.generate(
                prompt=prompt,
                image_path=case_path / "diagram.png",
                model_config=model_config,
            )

            elapsed = (
                time.perf_counter()
                - started
            )

            raw_response_path = (
                output_dir
                / "raw_response.txt"
            )

            raw_response_path.write_text(
                result.text,
                encoding="utf-8",
            )

            parse_result = parse_json_response(
                result.text
            )

            direct_json_valid = (
                parse_result.direct_json_valid
            )

            recovered_json_valid = (
                parse_result.recovered_json_valid
            )

            json_recovery_method = (
                parse_result.recovery_method
            )

            if parse_result.data is None:
                status = "parse_error"
                error_text = (
                    parse_result.error
                    or "Unable to parse or recover JSON."
                )

            else:
                parsed = parse_result.data

                save_json(
                    output_dir
                    / "parsed.json",
                    parsed,
                )

                issues = list(
                    validator.iter_errors(
                        parsed
                    )
                )

                schema_valid = not issues

                if issues:
                    status = "schema_error"

                    save_json(
                        output_dir
                        / "schema_errors.json",
                        schema_errors_to_json(
                            issues
                        ),
                    )

                else:
                    status = "success"

            execution_record = {
                **result.metadata_dict(),

                "diagram_id": diagram_id,
                "diagram_type": diagram_type,
                "run_number": 1,

                "temperature": model_config.get(
                    "temperature"
                ),
                "top_p": model_config.get(
                    "top_p"
                ),
                "max_output_tokens": (
                    model_config.get(
                        "max_output_tokens"
                    )
                ),

                "elapsed_seconds": elapsed,

                "direct_json_valid": (
                    direct_json_valid
                ),
                "recovered_json_valid": (
                    recovered_json_valid
                ),
                "json_recovery_method": (
                    json_recovery_method
                ),

                "schema_valid": schema_valid,
                "status": status,
                "error": error_text,

                "image_sha256": sha256(
                    case_path
                    / "diagram.png"
                ),
                "prompt_sha256": sha256(
                    prompt_path
                ),
                "schema_sha256": sha256(
                    schema_path
                ),
            }

            save_json(
                output_dir
                / "execution.json",
                execution_record,
            )

        except Exception as error:
            elapsed = (
                time.perf_counter()
                - started
            )

            status = "provider_error"

            error_text = (
                f"{type(error).__name__}: "
                f"{error}"
            )

            save_json(
                output_dir
                / "execution.json",
                {
                    "diagram_id": diagram_id,
                    "diagram_type": diagram_type,
                    "run_number": 1,

                    "provider": args.provider,
                    "model_id": model_config[
                        "model_id"
                    ],

                    "temperature": (
                        model_config.get(
                            "temperature"
                        )
                    ),
                    "top_p": (
                        model_config.get(
                            "top_p"
                        )
                    ),
                    "max_output_tokens": (
                        model_config.get(
                            "max_output_tokens"
                        )
                    ),

                    "elapsed_seconds": elapsed,

                    "direct_json_valid": False,
                    "recovered_json_valid": False,
                    "json_recovery_method": None,

                    "schema_valid": False,
                    "status": status,
                    "error": error_text,

                    "image_sha256": sha256(
                        case_path
                        / "diagram.png"
                    ),
                    "prompt_sha256": sha256(
                        prompt_path
                    ),
                    "schema_sha256": sha256(
                        schema_path
                    ),
                },
            )

        manifest.append(
            {
                "diagram_id": diagram_id,
                "diagram_type": diagram_type,
                "status": status,

                "direct_json_valid": (
                    direct_json_valid
                ),
                "recovered_json_valid": (
                    recovered_json_valid
                ),
                "json_recovery_method": (
                    json_recovery_method
                ),

                "schema_valid": schema_valid,

                "relative_path": (
                    output_dir
                    .relative_to(
                        run_root
                    )
                    .as_posix()
                ),
            }
        )

        print(
            f"[{position:03d}/"
            f"{len(cases):03d}] "
            f"{diagram_id}: {status}"
        )

    run_manifest = {
        "run_id": run_id,
        "task": (
            "Task 1 - Diagram to Structured UML"
        ),

        "provider": args.provider,
        "model_id": model_config[
            "model_id"
        ],

        "temperature": (
            model_config.get(
                "temperature"
            )
        ),
        "top_p": (
            model_config.get(
                "top_p"
            )
        ),
        "max_output_tokens": (
            model_config.get(
                "max_output_tokens"
            )
        ),

        "runs_per_case": 1,
        "scope": args.scope,

        "prompt_version": (
            model_config.get(
                "prompt_version",
                "1.0.0",
            )
        ),
        "schema_version": (
            model_config.get(
                "schema_version",
                "1.0.0",
            )
        ),
        "evaluation_version": (
            model_config.get(
                "evaluation_version",
                "1.0.0",
            )
        ),

        "cases": manifest,
    }

    save_json(
        run_root
        / "run_manifest.json",
        run_manifest,
    )

    counts: dict[str, int] = {}

    for item in manifest:
        item_status = item["status"]

        counts[item_status] = (
            counts.get(
                item_status,
                0,
            )
            + 1
        )

    print("\n" + "=" * 60)
    print("RUN SUMMARY")
    print("=" * 60)

    print(
        f"Total cases: "
        f"{len(manifest)}"
    )

    for item_status in sorted(
        counts
    ):
        print(
            f"{item_status}: "
            f"{counts[item_status]}"
        )

    direct_count = sum(
        bool(
            item[
                "direct_json_valid"
            ]
        )
        for item in manifest
    )

    recovered_count = sum(
        bool(
            item[
                "recovered_json_valid"
            ]
        )
        for item in manifest
    )

    schema_count = sum(
        bool(
            item[
                "schema_valid"
            ]
        )
        for item in manifest
    )

    print(
        f"Direct JSON valid: "
        f"{direct_count}/"
        f"{len(manifest)}"
    )

    print(
        f"Recoverable JSON: "
        f"{recovered_count}/"
        f"{len(manifest)}"
    )

    print(
        f"Schema valid: "
        f"{schema_count}/"
        f"{len(manifest)}"
    )

    print(
        f"\nRun folder: "
        f"{run_root}"
    )


if __name__ == "__main__":
    main()