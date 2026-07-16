from __future__ import annotations

import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return

    fields: list[str] = []
    seen: set[str] = set()
    for row in rows:
        for key in row:
            if key not in seen:
                fields.append(key)
                seen.add(key)

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def describe(values: Iterable[float]) -> dict[str, float | int | None]:
    data = [float(value) for value in values]
    if not data:
        return {
            "n": 0,
            "mean": None,
            "median": None,
            "std_dev": None,
            "minimum": None,
            "maximum": None,
            "ci95_low": None,
            "ci95_high": None,
        }

    n = len(data)
    mean = statistics.fmean(data)
    median = statistics.median(data)
    std_dev = statistics.stdev(data) if n > 1 else 0.0
    margin = 1.96 * std_dev / math.sqrt(n) if n > 1 else 0.0

    return {
        "n": n,
        "mean": mean,
        "median": median,
        "std_dev": std_dev,
        "minimum": min(data),
        "maximum": max(data),
        "ci95_low": mean - margin,
        "ci95_high": mean + margin,
    }


def build_summary(
    rows: list[dict[str, Any]],
    *,
    run_manifest: dict[str, Any],
) -> dict[str, Any]:
    dimensions = [
        "structural_understanding",
        "relationship_understanding",
        "behavioral_understanding",
        "functional_understanding",
        "representation_quality",
        "uml_understanding_score",
    ]

    summary: dict[str, Any] = {
        "run_id": run_manifest.get("run_id"),
        "provider": run_manifest.get("provider"),
        "model_id": run_manifest.get("model_id"),
        "temperature": run_manifest.get("temperature"),
        "top_p": run_manifest.get("top_p"),
        "runs_per_case": run_manifest.get("runs_per_case"),
        "evaluated_cases": len(rows),
        "overall": {},
        "by_diagram_type": {},
        "by_complexity": {},
        "by_domain": {},
    }

    for dimension in dimensions:
        summary["overall"][dimension] = describe(
            row[dimension]
            for row in rows
            if isinstance(row.get(dimension), (int, float))
        )

    for group_name, field in [
        ("by_diagram_type", "diagram_type"),
        ("by_complexity", "complexity"),
        ("by_domain", "domain"),
    ]:
        grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for row in rows:
            grouped[str(row.get(field, ""))].append(row)

        for key, group_rows in grouped.items():
            summary[group_name][key] = {
                dimension: describe(
                    row[dimension]
                    for row in group_rows
                    if isinstance(row.get(dimension), (int, float))
                )
                for dimension in dimensions
            }

    return summary


def write_run_package(
    run_root: Path,
    *,
    case_rows: list[dict[str, Any]],
    detailed_rows: dict[str, list[dict[str, Any]]],
    error_rows: dict[str, list[dict[str, Any]]],
    run_manifest: dict[str, Any],
) -> None:
    assessment_dir = run_root / "assessment"
    details_dir = run_root / "details"
    errors_dir = run_root / "errors"
    statistics_dir = run_root / "statistics"

    write_csv(assessment_dir / "case_assessment.csv", case_rows)
    write_csv(
        assessment_dir / "usecase_assessment.csv",
        [row for row in case_rows if row["diagram_type"] == "UseCase"],
    )
    write_csv(
        assessment_dir / "class_assessment.csv",
        [row for row in case_rows if row["diagram_type"] == "Class"],
    )
    write_csv(
        assessment_dir / "sequence_assessment.csv",
        [row for row in case_rows if row["diagram_type"] == "Sequence"],
    )

    for diagram_type, rows in detailed_rows.items():
        filename = {
            "UseCase": "usecase_detailed_metrics.csv",
            "Class": "class_detailed_metrics.csv",
            "Sequence": "sequence_detailed_metrics.csv",
        }[diagram_type]
        write_csv(details_dir / filename, rows)

    for diagram_type, rows in error_rows.items():
        filename = {
            "UseCase": "usecase_errors.csv",
            "Class": "class_errors.csv",
            "Sequence": "sequence_errors.csv",
        }[diagram_type]
        write_csv(errors_dir / filename, rows)

    summary = build_summary(case_rows, run_manifest=run_manifest)
    save_json(assessment_dir / "model_assessment.json", summary)
    save_json(statistics_dir / "descriptive_statistics.json", summary)
