from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from jsonschema import Draft202012Validator


SCHEMAS = {
    "UC": "usecase.schema.json",
    "CL": "class.schema.json",
    "SQ": "sequence.schema.json",
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--project-root",
        default=str(Path(__file__).resolve().parent.parent),
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = Path(args.project_root).resolve()
    cases_root = root / "benchmark" / "cases"
    schema_root = root / "schemas" / "task1"
    index_path = root / "benchmark" / "index" / "index.csv"

    validators = {
        prefix: Draft202012Validator(
            load_json(schema_root / filename)
        )
        for prefix, filename in SCHEMAS.items()
    }

    with index_path.open(newline="", encoding="utf-8") as file:
        index_rows = list(csv.DictReader(file))

    indexed_ids = {row["id"] for row in index_rows}
    discovered_ids: set[str] = set()
    errors: list[str] = []

    for group in sorted(cases_root.iterdir()):
        if not group.is_dir():
            continue
        for case_dir in sorted(group.iterdir()):
            if not case_dir.is_dir():
                continue

            diagram_id = case_dir.name
            discovered_ids.add(diagram_id)

            for filename in (
                "diagram.png",
                "diagram.puml",
                "metadata.json",
                "gold.json",
                "task1_gold.json",
            ):
                path = case_dir / filename
                if not path.exists():
                    errors.append(
                        f"{diagram_id}: missing {filename}"
                    )
                elif path.stat().st_size == 0:
                    errors.append(
                        f"{diagram_id}: empty {filename}"
                    )

            task1_path = case_dir / "task1_gold.json"
            if task1_path.exists():
                issues = list(
                    validators[diagram_id[:2]].iter_errors(
                        load_json(task1_path)
                    )
                )
                for issue in issues:
                    location = ".".join(
                        str(value) for value in issue.path
                    )
                    errors.append(
                        f"{diagram_id} {location}: {issue.message}"
                    )

            if diagram_id not in indexed_ids:
                errors.append(
                    f"{diagram_id}: absent from benchmark index"
                )

    missing_folders = sorted(indexed_ids - discovered_ids)
    for diagram_id in missing_folders:
        errors.append(
            f"{diagram_id}: indexed but case folder is absent"
        )

    if len(discovered_ids) != 90:
        errors.append(
            f"Expected 90 cases; discovered {len(discovered_ids)}"
        )

    print("=" * 60)
    print("UMLBENCH PRE-FLIGHT VALIDATION")
    print("=" * 60)
    print(f"Cases discovered: {len(discovered_ids)}")
    print(f"Index entries: {len(index_rows)}")
    print(f"Errors: {len(errors)}")

    if errors:
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)

    print("PASS: benchmark is ready for controlled execution.")


if __name__ == "__main__":
    main()
