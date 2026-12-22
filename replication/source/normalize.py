import re
import unicodedata

def norm_text(value):
    text = unicodedata.normalize("NFKC", str(value or ""))
    text = text.replace("→", "->").replace("⇒", "->")
    text = re.sub(r"\s+", " ", text.strip())
    return text.casefold()

def norm_decl(value):
    text = norm_text(value)
    text = re.sub(r"\s*:\s*", ":", text)
    text = re.sub(r"\s*,\s*", ",", text)
    text = re.sub(r"\s*\(\s*", "(", text)
    text = re.sub(r"\s*\)\s*", ")", text)
    return text

def norm_mult(value):
    text = norm_text(value).replace(" ", "")
    return {"*":"0..*","many":"0..*","one":"1"}.get(text, text)

def norm_requirements(data):
    out = []
    for item in data.get("functional_requirements", []):
        text = item.get("requirement", "") if isinstance(item, dict) else str(item)
        text = re.sub(r"^fr\d+\s*[:.-]?\s*", "", norm_text(text))
        text = re.sub(r"[.;]+$", "", text)
        if text:
            out.append(text)
    return sorted(set(out))

def normalize_usecase(data):
    return {
        "actors": sorted(set(norm_text(x) for x in data.get("actors", []) if norm_text(x))),
        "use_cases": sorted(set(norm_text(x) for x in data.get("use_cases", []) if norm_text(x))),
        "associations": sorted(set((norm_text(x.get("actor")), norm_text(x.get("use_case"))) for x in data.get("associations", data.get("relationships", [])) if isinstance(x, dict))),
        "include_relationships": sorted(set((norm_text(x.get("base")), norm_text(x.get("included"))) for x in data.get("include_relationships", []) if isinstance(x, dict))),
        "extend_relationships": sorted(set((norm_text(x.get("extension")), norm_text(x.get("base"))) for x in data.get("extend_relationships", []) if isinstance(x, dict))),
        "generalizations": sorted(set((norm_text(x.get("specialized")), norm_text(x.get("general"))) for x in data.get("generalizations", []) if isinstance(x, dict))),
        "functional_requirements": norm_requirements(data),
    }

def normalize_class(data):
    classes = {}
    for item in data.get("classes", []):
        if isinstance(item, str):
            classes[norm_text(item)] = {"attributes": [], "operations": []}
        elif isinstance(item, dict):
            name = norm_text(item.get("name"))
            if name:
                classes[name] = {
                    "attributes": sorted(set(norm_decl(x) for x in item.get("attributes", []))),
                    "operations": sorted(set(norm_decl(x) for x in item.get("operations", []))),
                }
    relationships = sorted(set(
        (
            norm_text(x.get("source")),
            norm_text(x.get("target")),
            norm_text(x.get("type")),
            norm_text(x.get("label")),
            norm_mult(x.get("source_multiplicity")),
            norm_mult(x.get("target_multiplicity")),
        )
        for x in data.get("relationships", [])
        if isinstance(x, dict)
    ))
    return {"classes": classes, "relationships": relationships, "functional_requirements": norm_requirements(data)}

def normalize_sequence(data):
    participants = [norm_text(x.get("name", x) if isinstance(x, dict) else x) for x in data.get("participants", [])]
    messages = []
    for i, x in enumerate(data.get("messages", []), start=1):
        if isinstance(x, dict):
            messages.append((
                int(x.get("sequence", i)),
                norm_text(x.get("sender")),
                norm_text(x.get("receiver")),
                norm_text(x.get("message")),
                norm_text(x.get("type")),
            ))
    fragments = sorted(set(
        (norm_text(x.get("type")), norm_text(x.get("condition")), norm_text(x.get("else_condition")))
        for x in data.get("combined_fragments", [])
        if isinstance(x, dict)
    ))
    return {
        "participants": [x for x in participants if x],
        "messages": sorted(messages),
        "combined_fragments": fragments,
        "functional_requirements": norm_requirements(data),
    }
