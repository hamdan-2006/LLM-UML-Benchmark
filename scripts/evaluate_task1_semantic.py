from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evaluation.aggregation.uuaf import aggregate_uuaf
from evaluation.comparators.semantic import compare_by_type
from evaluation.parser.canonical import parse_by_type
from evaluation.reporting.reports import save_json, write_run_package


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def required_field_completeness(
    parsed: dict[str, Any],
    schema: dict[str, Any],
) -> float:
    required = schema.get("required", [])
    if not required:
        return 1.0
    return sum(key in parsed for key in required) / len(required)


def operational_row(
    diagram_id: str,
    diagram_type: str,
    comparison,
) -> dict[str, Any]:
    row: dict[str, Any] = {
        "diagram_id": diagram_id,
        "diagram_type": diagram_type,
    }
    for concept, result in comparison.concept_results.items():
        row[f"{concept}_tp"] = result.tp
        row[f"{concept}_fp"] = result.fp
        row[f"{concept}_fn"] = result.fn
        row[f"{concept}_precision"] = result.precision
        row[f"{concept}_recall"] = result.recall
        row[f"{concept}_f1"] = result.f1
    return row


def errors_for_comparison(
    diagram_id: str,
    diagram_type: str,
    comparison,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for concept, result in comparison.concept_results.items():
        for item in result.false_positives:
            rows.append(
                {
                    "diagram_id": diagram_id,
                    "diagram_type": diagram_type,
                    "concept": concept,
                    "error_type": "false_positive",
                    "expected": "",
                    "generated": repr(item),
                }
            )
        for item in result.false_negatives:
            rows.append(
                {
                    "diagram_id": diagram_id,
                    "diagram_type": diagram_type,
                    "concept": concept,
                    "error_type": "false_negative",
                    "expected": repr(item),
                    "generated": "",
                }
            )
    return rows


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Evaluate one UMLBench Task 1 model run using canonical "
            "UML objects, semantic comparators, and UUAF aggregation."
        )
    )
    parser.add_argument("run_folder")
    parser.add_argument(
        "--project-root",
        default=str(ROOT),
        help="UMLBench repository root. Defaults to the script's parent.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    project_root = Path(args.project_root).resolve()
    run_root = Path(args.run_folder).resolve()

    manifest_path = run_root / "run_manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(
            f"Run manifest was not found: {manifest_path}"
        )

    manifest = load_json(manifest_path)
    cases = manifest.get("cases", [])
    if not cases:
        raise ValueError("The run manifest contains no cases.")

    case_rows: list[dict[str, Any]] = []
    detailed_rows: dict[str, list[dict[str, Any]]] = {
        "UseCase": [],
        "Class": [],
        "Sequence": [],
    }
    error_rows: dict[str, list[dict[str, Any]]] = {
        "UseCase": [],
        "Class": [],
        "Sequence": [],
    }

    for position, item in enumerate(cases, start=1):
        diagram_id = item["diagram_id"]
        diagram_type = item["diagram_type"]
        output_dir = run_root / item["relative_path"]
        execution_path = output_dir / "execution.json"

        if not execution_path.exists():
            raise FileNotFoundError(
                f"{diagram_id}: missing execution.json"
            )

        execution = load_json(execution_path)
        number = int(diagram_id[-3:])
        case_dir = (
            project_root
            / "benchmark"
            / "cases"
            / f"CASE{number:03d}"
            / diagram_id
        )
        metadata = load_json(case_dir / "metadata.json")

        common: dict[str, Any] = {
            "diagram_id": diagram_id,
            "diagram_type": diagram_type,
            "domain": metadata.get("domain", ""),
            "complexity": metadata.get("complexity", ""),
            "status": item.get("status", "unknown"),
            "json_valid": False,
            "schema_valid": bool(execution.get("schema_valid", False)),
            "required_field_completeness": 0.0,
            "structural_understanding": 0.0,
            "relationship_understanding": 0.0,
            "behavioral_understanding": None,
            "functional_understanding": 0.0,
            "representation_quality": 0.0,
            "uml_understanding_score": 0.0,
            "elapsed_seconds": execution.get("elapsed_seconds"),
            "input_tokens": execution.get("input_tokens"),
            "output_tokens": execution.get("output_tokens"),
            "total_tokens": (
                (execution.get("input_tokens") or 0)
                + (execution.get("output_tokens") or 0)
            ),
        }

        if item.get("status") not in {"success", "schema_error"}:
            case_rows.append(common)
            print(
                f"[{position:03d}/{len(cases):03d}] "
                f"{diagram_id}: skipped ({item.get('status')})"
            )
            continue

        predicted_path = output_dir / "parsed.json"
        gold_path = case_dir / "task1_gold.json"
        schema_path = output_dir / "schema_snapshot.json"

        for required_path in (predicted_path, gold_path, schema_path):
            if not required_path.exists():
                raise FileNotFoundError(
                    f"{diagram_id}: missing {required_path.name}"
                )

        predicted_raw = load_json(predicted_path)
        gold_raw = load_json(gold_path)
        schema = load_json(schema_path)

        predicted_model = parse_by_type(diagram_type, predicted_raw)
        gold_model = parse_by_type(diagram_type, gold_raw)
        comparison = compare_by_type(
            diagram_type,
            predicted_model,
            gold_model,
        )

        completeness = required_field_completeness(
            predicted_raw,
            schema,
        )
        assessment = aggregate_uuaf(
            comparison,
            json_valid=True,
            schema_valid=common["schema_valid"],
            required_field_completeness=completeness,
        )

        common.update(
            {
                "json_valid": True,
                "required_field_completeness": completeness,
                **assessment.to_dict(),
            }
        )
        case_rows.append(common)
        detailed_rows[diagram_type].append(
            operational_row(diagram_id, diagram_type, comparison)
        )
        error_rows[diagram_type].extend(
            errors_for_comparison(
                diagram_id,
                diagram_type,
                comparison,
            )
        )

        save_json(
            output_dir / "semantic_comparison.json",
            comparison.to_dict(),
        )
        save_json(
            output_dir / "uuaf_assessment.json",
            assessment.to_dict(),
        )

        print(
            f"[{position:03d}/{len(cases):03d}] "
            f"{diagram_id}: evaluated"
        )

    write_run_package(
        run_root,
        case_rows=case_rows,
        detailed_rows=detailed_rows,
        error_rows=error_rows,
        run_manifest=manifest,
    )

    print("\nEvaluation completed.")
    print(f"Assessment: {run_root / 'assessment'}")
    print(f"Details:    {run_root / 'details'}")
    print(f"Errors:     {run_root / 'errors'}")
    print(f"Statistics: {run_root / 'statistics'}")


if __name__ == "__main__":
    main()
