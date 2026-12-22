from collections import Counter
from difflib import SequenceMatcher

def prf1(predicted, expected):
    p, g = Counter(predicted), Counter(expected)
    tp = sum(min(p[x], g[x]) for x in p)
    fp, fn = sum(p.values()) - tp, sum(g.values()) - tp
    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": precision, "recall": recall, "f1": f1, "tp": tp, "fp": fp, "fn": fn}

def req_score(predicted, expected, threshold=0.70):
    if not predicted and not expected:
        return {"coverage": 1.0, "supported_precision": 1.0, "unsupported_rate": 0.0, "f1": 1.0}
    if not predicted:
        return {"coverage": 0.0, "supported_precision": 1.0, "unsupported_rate": 0.0, "f1": 0.0}
    if not expected:
        return {"coverage": 1.0, "supported_precision": 0.0, "unsupported_rate": 1.0, "f1": 0.0}
    matrix = [[SequenceMatcher(None, p, g).ratio() for g in expected] for p in predicted]
    pred_supported = [max(row) >= threshold for row in matrix]
    gold_covered = [max(matrix[i][j] for i in range(len(predicted))) >= threshold for j in range(len(expected))]
    precision = sum(pred_supported) / len(predicted)
    recall = sum(gold_covered) / len(expected)
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"coverage": recall, "supported_precision": precision, "unsupported_rate": 1 - precision, "f1": f1}

def summarize(dimensions, requirements):
    structure = sum(v["f1"] for v in dimensions.values()) / len(dimensions)
    return {
        "dimensions": dimensions,
        "requirements": requirements,
        "structure_macro_f1": structure,
        "overall_score": 0.85 * structure + 0.15 * requirements["f1"],
    }

def evaluate_usecase(p, g):
    dims = {
        "actors": prf1(p["actors"], g["actors"]),
        "use_cases": prf1(p["use_cases"], g["use_cases"]),
        "associations": prf1(p["associations"], g["associations"]),
        "include_relationships": prf1(p["include_relationships"], g["include_relationships"]),
        "extend_relationships": prf1(p["extend_relationships"], g["extend_relationships"]),
        "generalizations": prf1(p["generalizations"], g["generalizations"]),
    }
    return summarize(dims, req_score(p["functional_requirements"], g["functional_requirements"]))

def evaluate_class(p, g):
    pred_classes, gold_classes = list(p["classes"]), list(g["classes"])
    pred_attrs = [(c,a) for c,v in p["classes"].items() for a in v["attributes"]]
    gold_attrs = [(c,a) for c,v in g["classes"].items() for a in v["attributes"]]
    pred_ops = [(c,o) for c,v in p["classes"].items() for o in v["operations"]]
    gold_ops = [(c,o) for c,v in g["classes"].items() for o in v["operations"]]
    pred_core = [(r[0],r[1],r[2]) for r in p["relationships"]]
    gold_core = [(r[0],r[1],r[2]) for r in g["relationships"]]
    pred_mult = [(r[0],r[1],r[4],r[5]) for r in p["relationships"]]
    gold_mult = [(r[0],r[1],r[4],r[5]) for r in g["relationships"]]
    dims = {
        "classes": prf1(pred_classes, gold_classes),
        "attributes": prf1(pred_attrs, gold_attrs),
        "operations": prf1(pred_ops, gold_ops),
        "relationships_exact": prf1(p["relationships"], g["relationships"]),
        "relationship_type": prf1(pred_core, gold_core),
        "multiplicity": prf1(pred_mult, gold_mult),
    }
    return summarize(dims, req_score(p["functional_requirements"], g["functional_requirements"]))

def evaluate_sequence(p, g):
    pred_core = [(m[1],m[2],m[3]) for m in p["messages"]]
    gold_core = [(m[1],m[2],m[3]) for m in g["messages"]]
    pred_type = [(m[1],m[2],m[3],m[4]) for m in p["messages"]]
    gold_type = [(m[1],m[2],m[3],m[4]) for m in g["messages"]]
    pred_order = [(m[0],m[1],m[2],m[3]) for m in p["messages"]]
    gold_order = [(m[0],m[1],m[2],m[3]) for m in g["messages"]]
    dims = {
        "participants": prf1(p["participants"], g["participants"]),
        "messages": prf1(pred_core, gold_core),
        "message_type": prf1(pred_type, gold_type),
        "message_order": prf1(pred_order, gold_order),
        "combined_fragments": prf1(p["combined_fragments"], g["combined_fragments"]),
    }
    return summarize(dims, req_score(p["functional_requirements"], g["functional_requirements"]))
