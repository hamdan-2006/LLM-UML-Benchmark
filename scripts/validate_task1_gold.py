import json
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_MAP = {"UC":"usecase.schema.json","CL":"class.schema.json","SQ":"sequence.schema.json"}

def load(path): return json.loads(path.read_text(encoding="utf-8"))

def main():
    validators = {
        prefix: Draft202012Validator(load(ROOT/"schemas"/"task1"/name))
        for prefix, name in SCHEMA_MAP.items()
    }
    valid, errors = 0, []
    for group in sorted((ROOT/"benchmark"/"cases").iterdir()):
        if not group.is_dir(): continue
        for case_dir in sorted(group.iterdir()):
            if not case_dir.is_dir(): continue
            did = case_dir.name
            path = case_dir/"task1_gold.json"
            if not path.exists():
                errors.append(f"{did}: missing task1_gold.json")
                continue
            issues = list(validators[did[:2]].iter_errors(load(path)))
            if issues:
                errors.extend(f"{did}: {issue.message}" for issue in issues)
            else:
                valid += 1
                print(f"[VALID] {did}")
    print(f"\nValid cases: {valid}\nErrors: {len(errors)}")
    if errors:
        for error in errors: print("-", error)
        raise SystemExit(1)
    if valid != 90:
        raise SystemExit(f"Expected 90 valid cases, found {valid}.")
    print("All 90 Task 1 gold standards are valid.")

if __name__ == "__main__":
    main()
