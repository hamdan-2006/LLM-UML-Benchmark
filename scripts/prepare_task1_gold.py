from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def load(path): return json.loads(path.read_text(encoding="utf-8"))
def save(path, data): path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

def convert(diagram_id, gold):
    fr = gold.get("functional_requirements", [])
    if diagram_id.startswith("UC"):
        return {
            "diagram_id": diagram_id,
            "diagram_type": "UseCase",
            "actors": gold.get("actors", []),
            "use_cases": gold.get("use_cases", []),
            "associations": gold.get("associations", gold.get("relationships", [])),
            "include_relationships": gold.get("include_relationships", gold.get("include", [])),
            "extend_relationships": gold.get("extend_relationships", gold.get("extend", [])),
            "generalizations": gold.get("generalizations", []),
            "functional_requirements": fr,
        }
    if diagram_id.startswith("CL"):
        classes = gold.get("classes", [])
        if classes and isinstance(classes[0], str):
            mapped = {name: {"attributes": [], "operations": []} for name in classes}
            for item in gold.get("attributes", []):
                if isinstance(item, dict) and item.get("class") in mapped:
                    mapped[item["class"]]["attributes"].append(item.get("declaration", ""))
            for item in gold.get("operations", []):
                if isinstance(item, dict) and item.get("class") in mapped:
                    mapped[item["class"]]["operations"].append(item.get("declaration", ""))
            classes = [{"name": name, **values} for name, values in mapped.items()]
        return {
            "diagram_id": diagram_id,
            "diagram_type": "Class",
            "classes": classes,
            "relationships": gold.get("relationships", []),
            "functional_requirements": fr,
        }
    messages = []
    for i, item in enumerate(gold.get("messages", []), start=1):
        if isinstance(item, dict):
            messages.append({
                "sequence": int(item.get("sequence", i)),
                "sender": item.get("sender", ""),
                "receiver": item.get("receiver", ""),
                "message": item.get("message", ""),
                "type": item.get("type", "synchronous"),
            })
    fragments = [{
        "type": x.get("type", ""),
        "condition": x.get("condition", ""),
        "else_condition": x.get("else_condition", ""),
    } for x in gold.get("combined_fragments", []) if isinstance(x, dict)]
    return {
        "diagram_id": diagram_id,
        "diagram_type": "Sequence",
        "participants": gold.get("participants", []),
        "messages": messages,
        "combined_fragments": fragments,
        "functional_requirements": fr,
    }

def main():
    count = 0
    for case_group in sorted((ROOT/"benchmark"/"cases").iterdir()):
        if not case_group.is_dir(): continue
        for case_dir in sorted(case_group.iterdir()):
            if not case_dir.is_dir(): continue
            did = case_dir.name
            save(case_dir/"task1_gold.json", convert(did, load(case_dir/"gold.json")))
            count += 1
            print(f"[OK] {did}")
    print(f"\nTask 1 gold standards created: {count}")

if __name__ == "__main__":
    main()
