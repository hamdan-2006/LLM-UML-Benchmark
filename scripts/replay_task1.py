"""Check archived Task 1 responses under both key versions without provider calls."""

from __future__ import annotations
import argparse
import csv
import hashlib
import json
import math
import re
from pathlib import Path
from statistics import fmean
from jsonschema import Draft202012Validator
from evaluation.parser.json_response import parse_json_response
from scripts import evaluate_task1_uuaf as u

ROOT = Path(__file__).resolve().parents[1]
METHODS = {
    "Class": (u.normalize_class, u.evaluate_class, u.dims_cl),
    "Sequence": (u.normalize_sequence, u.evaluate_sequence, u.dims_sq),
    "UseCase": (u.normalize_usecase, u.evaluate_usecase, u.dims_uc),
}


def check(condition, context):
    if not condition:
        raise ValueError(context)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def same(value, expected):
    if value is None:
        return expected == ""
    return math.isclose(value, float(expected), rel_tol=0, abs_tol=1e-12)


def corrected_key(key, change, source):
    """Verify one missing final reply in the benchmark's PlantUML subset."""
    names = dict(
        (alias, name)
        for name, alias in re.findall(r'^(?:actor|participant) "([^"]+)" as (\w+)', source, re.M)
    )
    arrows = re.findall(r"^\s*(\w+) (-+>+) (\w+): (.+)$", source, re.M)
    check(
        key["diagram_type"] == "Sequence" and len(arrows) == len(key["messages"]) + 1,
        "Expected a single missing sequence message",
    )
    sender, arrow, receiver, text = arrows[-1]
    check(
        arrow == "-->"
        and change
        == dict(
            sequence=len(arrows),
            sender=names[sender],
            receiver=names[receiver],
            message=text.strip(),
            type="return",
        ),
        "Final reply disagrees with diagram source",
    )
    return dict(key, messages=key["messages"] + [change])


def export_runs(output, data, configs):
    """Write new assessment files only after every response passed verification."""
    output.mkdir(parents=True, exist_ok=False)
    for model, rows in data.items():
        dest = output / model / (model + "_task1_full_replay") / "assessment"
        dest.mkdir(parents=True)
        u.write_csv(dest / "case_assessment.csv", rows)
        summary = {key: configs[model][key] for key in ("provider", "model_id", "run_id")}
        keys = [
            k
            for k in rows[0]
            if k.endswith("_understanding")
            or k in ("representation_quality", "uml_understanding_score")
        ]
        summary["dimensions"] = {k: fmean(r[k] for r in rows if r[k] is not None) for k in keys}
        summary["evaluated_cases"] = len(rows)
        u.save(dest / "model_assessment.json", summary)


def replay(folder: Path, output: Path | None = None):
    if output is not None:
        check(
            not output.exists() and not output.resolve().is_relative_to(folder.resolve()),
            "Choose a new output directory outside the input bundle",
        )
    inputs = folder / "inputs"
    records = load(inputs / "records.json")
    extra = load(inputs / "sequence_additions.json")
    with (ROOT / "benchmark/metadata/task1_metadata.csv").open(
        encoding="utf-8-sig", newline=""
    ) as f:
        meta = {r["diagram_id"]: r for r in csv.DictReader(f)}
    check(len(meta) == 90 and set(records) == set(meta), "Diagram index mismatch")
    with (inputs / "reported.csv").open(encoding="utf-8-sig", newline="") as f:
        archived = list(csv.DictReader(f))
    original = {(r["provider"], r["diagram_id"]): r for r in archived}
    check(len(archived) == len(original) == 270, "Expected 270 distinct archived scores")
    data = {m: [] for m in ("claude", "gemini", "openai")}
    configs = {m: load(inputs / (m + ".json")) for m in data}
    check(set(extra) == {f"SQ{x:03}" for x in range(11, 21)}, "Unexpected correction scope")
    with (folder / "results/key_comparison.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    target = {(x["model"], x["id"]): x for x in rows}
    check(len(rows) == len(target) == 270, "Expected 270 distinct comparison rows")
    sums = {}
    changed = 0
    for did, rec in sorted(records.items()):
        key = rec["key"]
        view = key["diagram_type"]
        md = rec["metadata"]
        check(
            md["id"] == did
            and view == md["diagram_type"]
            and all(
                md[k] == meta[did][k]
                for k in ("common_case_id", "diagram_type", "domain", "complexity")
            ),
            (did, "metadata"),
        )
        norm, evaluate, dims = METHODS[view]
        schema = load(ROOT / "schemas/task1" / (view.lower() + ".schema.json"))
        check(schema == load(inputs / (view + "_schema_snapshot.json")), (did, "schema"))
        prompt = ROOT / "prompts/task1" / (view.lower() + ".md")
        check(
            prompt.read_text(encoding="utf-8")
            == (inputs / (view + "_prompt_snapshot.md")).read_text(encoding="utf-8"),
            (did, "prompt"),
        )
        img = inputs / "diagrams" / did / "diagram.png"
        digest = hashlib.sha256(img.read_bytes()).hexdigest()
        new = key
        if did in extra:
            source = img.with_suffix(".puml").read_text(encoding="utf-8")
            new = corrected_key(key, extra[did], source)
        if view == "Sequence":
            check(len(new["messages"]) == int(meta[did]["num_relationships"]), (did, "messages"))
        prompt_hash = hashlib.sha256(
            (inputs / (view + "_prompt_snapshot.md")).read_bytes()
        ).hexdigest()
        schema_hash = hashlib.sha256(
            (inputs / (view + "_schema_snapshot.json")).read_bytes()
        ).hexdigest()
        validator = Draft202012Validator(schema)
        validator.validate(key)
        validator.validate(new)
        check(set(rec["responses"]) == {"gemini", "claude", "openai"}, (did, "model set"))
        for model, run in rec["responses"].items():
            log = run["log"]
            check(log["image_sha256"] == digest, (did, model, "image"))
            check(
                log["prompt_sha256"] == prompt_hash and log["schema_sha256"] == schema_hash,
                (did, model, "prompt or schema hash"),
            )
            check(
                log["diagram_id"] == did
                and log["provider"] == model == configs[model]["provider"]
                and log["model_id"] == configs[model]["model_id"],
                (did, model, "run identity"),
            )
            parsed = parse_json_response(run["raw"])
            check(
                parsed.data == run["parsed"]
                and parsed.recovery_method == log["json_recovery_method"]
                and parsed.direct_json_valid == log["direct_json_valid"],
                (did, model, "parse"),
            )
            ok = validator.is_valid(parsed.data)
            check(log["schema_valid"] == ok, (did, model, "schema validity"))
            representation = (1 + int(ok) + u.completeness(parsed.data, schema)) / 3
            expected = target[model, did]
            check(expected["scenario"] == md["common_case_id"], (did, "scenario"))
            scores = []
            for version, reference in (("original", key), ("corrected", new)):
                d = dims(evaluate(norm(parsed.data), norm(reference)))
                d["representation_quality"] = representation
                for k, v in d.items():
                    check(same(v, expected[version + "_" + k]), (model, did, version, k))
                score = u.composite(d)
                check(same(score, expected[version]), (model, did, version, "composite"))
                if version == "original":
                    baseline = original[model, did]
                    check(
                        all(same(v, baseline[k]) for k, v in d.items())
                        and same(score, baseline["uml_understanding_score"]),
                        (model, did, "archive"),
                    )
                else:
                    data[model].append(
                        dict(
                            diagram_id=did,
                            diagram_type=view,
                            domain=md["domain"],
                            complexity=md["complexity"],
                            common_case_id=md["common_case_id"],
                            **d,
                            uml_understanding_score=score,
                        )
                    )
                sums.setdefault((model, version), []).append(score)
                scores.append(score)
            delta = scores[1] - scores[0]
            check(same(delta, expected["delta"]), (model, did, "delta"))
            check((abs(delta) > 1e-12) == (did in extra), (model, did, "scope"))
            changed += int(abs(delta) > 1e-12)
    check(changed == 30, "Expected 30 changed scores")
    if output is not None:
        export_runs(output, data, configs)
    for model in ("gemini", "claude", "openai"):
        print(
            f"{model:8}  archived {fmean(sums[model, 'original']):.9f}  corrected {fmean(sums[model, 'corrected']):.9f}"
        )
    print(
        "PASS. Replayed 270 responses with each key version. All dimensions agree. 30 composites changed."
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("bundle", type=Path, help="Extracted archive with inputs and results")
    ap.add_argument("--output", type=Path, help="New folder for corrected analyzer inputs")
    args = ap.parse_args()
    replay(args.bundle.resolve(), args.output)
