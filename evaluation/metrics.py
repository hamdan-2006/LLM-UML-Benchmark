import json
from collections import Counter

def canon(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))

def flatten(value):
    if isinstance(value, list):
        return [canon(x) for x in value]
    if isinstance(value, dict):
        out = []
        for key, item in value.items():
            if isinstance(item, list):
                out.extend(canon({"category": key, "value": x}) for x in item)
            else:
                out.append(canon({"category": key, "value": item}))
        return out
    return [] if value is None else [canon(value)]

def prf1(predicted, expected):
    p, g = Counter(predicted), Counter(expected)
    tp = sum(min(p[x], g[x]) for x in p)
    fp, fn = sum(p.values()) - tp, sum(g.values()) - tp
    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": precision, "recall": recall, "f1": f1}

def evaluate(predicted, expected):
    e = prf1(flatten(predicted.get("elements")), flatten(expected.get("elements")))
    r = prf1(flatten(predicted.get("relationships")), flatten(expected.get("relationships")))
    f = prf1(flatten(predicted.get("functional_requirements")), flatten(expected.get("functional_requirements")))
    return {
        "elements": e,
        "relationships": r,
        "functional_requirements": f,
        "macro_f1": (e["f1"] + r["f1"] + f["f1"]) / 3,
    }
