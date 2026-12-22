"""Audit message order, endpoints, guard text and Use Case references.

Run after analyze.py and sensitivity.py. These diagnostics leave scores intact.
The two proposed Class sources have no trial responses and are never scored.
"""
import csv
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent
INPUTS = ROOT / "inputs"
OUT = ROOT / "results"

# Manual transcription of the rendered alt and else guards, in top-to-bottom
# order. These brackets are visible in the PNGs, absent from PlantUML text.
# This is a visual observation. The replay checks the image hashes and labels,
# without inferring rendered punctuation from the embedded source.
VISIBLE_GUARDS = {
    "SQ011": ("[eligible and book available]", "[not eligible or unavailable]"),
    "SQ012": ("[time slot available]", "[time slot unavailable]"),
    "SQ013": ("[prerequisite satisfied and seat available]", "[prerequisite missing or section full]"),
    "SQ014": ("[payment approved]", "[payment declined]"),
    "SQ015": ("[authenticated and sufficient funds]", "[authentication failed or insufficient funds]"),
    "SQ016": ("[seat available and payment approved]", "[no seat or payment declined]"),
    "SQ017": ("[room available]", "[room unavailable]"),
    "SQ018": ("[leave balance valid]", "[insufficient leave balance]"),
    "SQ019": ("[all items available]", "[one or more items unavailable]"),
    "SQ020": ("[capacity available]", "[event full]"),
}

# Each pair gives the original declaration and the only replacement allowed.
# CL001 assumes a shared catalog, including books nobody has yet searched for.
# CL030 allows a submission to remain unscheduled pending or after a decision.
PROPOSALS = {
    "CL001": ('Patron "1" -- "0..*" Book : searches', 'Patron "0..*" -- "0..*" Book : searches'),
    "CL030": ('Session "1" -- "0..*" Submission : schedules', 'Session "0..1" -- "0..*" Submission : schedules'),
}


def load(name):
    return json.loads((INPUTS / name).read_text(encoding="utf-8"))


def table(name):
    with (OUT / name).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    by_id = {(r["id"], r["model"]): r for r in rows}
    assert len(rows) == len(by_id), name
    return by_id


def write(name, rows):
    with (OUT / name).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def check_proposals():
    for did, (old, new) in PROPOSALS.items():
        historical = (INPUTS / "diagrams" / did / "diagram.puml").read_bytes()
        proposed = (ROOT / "errata" / "sequence_alignment" / f"{did}.puml").read_bytes()
        assert historical.count(old.encode()) == 1, did
        assert historical.replace(old.encode(), new.encode()) == proposed, did


def f1(a, b):
    n = len(a) + len(b)
    return 2 * (Counter(a) & Counter(b)).total() / n if n else 1.0


def same(expected, observed):
    assert math.isclose(float(expected), float(observed), abs_tol=1e-10, rel_tol=1e-10), (expected, observed)


def fragments(obj, strip=False):
    # Missing else_condition counts as empty in the archived scorer. The
    # independent schema check below still rejects missing required fields.
    def text(s):
        return s[1:-1].strip() if strip and s.startswith("[") and s.endswith("]") else s
    return [(f["type"], text(f["condition"]), text(f.get("else_condition", "")))
            for f in obj["combined_fragments"]]


def sequence(did, model, pred, gold, row, guards, sensitivity):
    """Compare labels in returned array order, before sorting or normalizing."""
    p, g = pred["messages"], gold["messages"]
    numbered = lambda msgs: [(v["sequence"], v["message"]) for v in msgs]
    assert [q["sequence"] for q in g] == list(range(1, len(g) + 1)), did
    matches = sum(a == b for a, b in zip(numbered(p), numbered(g), strict=True))
    assert matches == len(g), (did, model)
    different = lambda k: {q["sequence"] for a, q in zip(p, g, strict=True) if a[k] != q[k]}
    senders, receivers = different("sender"), different("receiver")
    endpoints = senders | receivers
    links = lambda msgs: [(v["sender"], v["receiver"], v["message"]) for v in msgs]
    msg_f1 = f1(links(p), links(g))
    order_f1 = f1(list(zip(numbered(p), links(p))), list(zip(numbered(g), links(g))))
    typed_f1 = f1(list(zip(links(p), (v["type"] for v in p))),
                  list(zip(links(g), (v["type"] for v in g))))
    same(msg_f1, 1 - len(endpoints) / len(g))
    same(order_f1, msg_f1)
    same(row["f1_messages"], msg_f1)
    same(row["f1_message_order"], order_f1)
    same(row["f1_message_type"], typed_f1)
    # The same message link contributes to structure and relationships.
    # Absolute position adds no further discrepancies on these responses.
    same(row["structural"], (float(row["f1_participants"]) + msg_f1) / 2)
    same(row["relationship"], (msg_f1 + typed_f1) / 2)

    a, b = fragments(pred), fragments(gold)
    frag_f1 = f1(a, b)
    plain_f1 = f1(fragments(pred, True), fragments(gold, True))
    same(row["f1_combined_fragments"], frag_f1)
    same(plain_f1, 1)
    before = (order_f1 + frag_f1) / 2
    after = (order_f1 + plain_f1) / 2
    same(row["behavioral"], before)
    same(guards["before"], before)
    same(guards["after"], after)
    same(sensitivity["plain_guards"], float(row["composite"]) + (after - before) / 5)

    retained = ""
    if did in VISIBLE_GUARDS:
        visible = VISIBLE_GUARDS[did]
        assert b == [("alt", *(s[1:-1] for s in visible))], did
        retained = a == [("alt", *visible)]
        assert retained or a == b, (did, model)
    assert (frag_f1 < 1) == (retained is True), (did, model)
    # Type alone at matched label and position. The official typed F1
    # additionally requires matching endpoints and includes every type.
    async_types = [a["type"] for a, q in zip(p, g, strict=True) if q["type"] == "asynchronous"]
    return dict(id=did, model=model, messages=len(g), exact_number_and_label=matches,
                async_reference=len(async_types), async_type_correct=async_types.count("asynchronous"),
                async_predicted=sum(msg["type"] == "asynchronous" for msg in p),
                empty_fragment_pair=int(not a and not b),
                wrong_sender=len(senders), wrong_receiver=len(receivers),
                wrong_endpoint_messages=len(endpoints),
                affected_message_numbers=" ".join(map(str, sorted(endpoints))),
                f1_messages=msg_f1, f1_message_order=order_f1,
                fragments=len(b), both_visible_brackets_retained=retained,
                f1_fragments=frag_f1, f1_fragments_without_brackets=plain_f1,
                behavioral=before, behavioral_without_brackets=after)


# Check each link against this object's own declared names. This checks role
# consistency only. Whether a link appears in the image is scored separately.
FIELDS = {
    "associations": ("actor", "use_case"),
    "include_relationships": ("base", "included"),
    "extend_relationships": ("extension", "base"),
    "generalizations": ("specialized", "general"),
}


def role_errors(obj, did, model):
    roles = {"actor": set(obj["actors"]), "use_case": set(obj["use_cases"])}
    assert roles["actor"].isdisjoint(roles["use_case"]), did

    def role(label):
        return next((r for r, labels in roles.items() if label in labels), "undeclared")

    for collection, fields in FIELDS.items():
        for i, link in enumerate(obj[collection], 1):
            for field in fields:
                expected = "actor" if field == "actor" else "use_case"
                if collection == "generalizations":
                    # UML generalizations can join two actors or two use cases.
                    # Every generalization here has a declared specialized end.
                    expected = role(link["specialized"])
                    assert expected != "undeclared", (did, model, i)
                actual = role(link[field])
                if actual != expected:
                    yield dict(id=did, model=model, collection=collection, item_number=i,
                               field=field, value=link[field], expected_role=expected, declared_role=actual)


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions to run the diagnostics.")
    check_proposals()
    records = load("records.json")
    additions = load("sequence_additions.json")
    assert set(additions) == set(VISIBLE_GUARDS)
    validators = {v: Draft202012Validator(load(v + "_schema_snapshot.json"))
                  for v in ("UseCase", "Class", "Sequence")}
    cases, guards = table("cases.csv"), table("brackets.csv")
    sensitivity = table("sensitivity_cases.csv")
    seq, uc, errors = [], [], []
    passed = 0
    for did, record in sorted(records.items()):
        gold = record["key"]
        view = gold["diagram_type"]
        if did in additions:
            gold = {**gold, "messages": gold["messages"] + [additions[did]]}
        if view == "UseCase":
            assert not list(role_errors(gold, did, "reference")), did
        image_hash = hashlib.sha256((INPUTS / "diagrams" / did / "diagram.png").read_bytes()).hexdigest()
        for model, run in sorted(record["responses"].items()):
            key = did, model
            pred, row = run["parsed"], cases[key]
            assert run["log"]["image_sha256"] == image_hash, key
            valid = validators[view].is_valid(pred)
            assert valid == run["log"]["schema_valid"] == (row["schema"] == "True"), key
            passed += valid
            if view == "Sequence":
                seq.append(sequence(did, model, pred, gold, row, guards[key], sensitivity[key]))
            elif view == "UseCase":
                invalid = list(role_errors(pred, did, model))
                errors.extend(invalid)
                counts = {k: len(pred[k]) for k in FIELDS}
                absent = [field for field in FIELDS if not pred[field] and not gold[field]]
                for field in absent:
                    same(row["f1_" + field], 1.0)
                uc.append(dict(id=did, model=model, schema_pass=valid,
                               both_empty_count=len(absent), both_empty_fields=" ".join(absent),
                               representation=float(row["representation"]), **counts,
                               endpoint_fields=2 * sum(counts.values()),
                               wrong_roles=len(invalid), roles_pass=not invalid))

    assert len(seq) == len(uc) == 90 and len(cases) == 270 and passed == 266
    assert sum(r["exact_number_and_label"] for r in seq) == 870
    for m, expected in {"gemini": 24, "openai": 0, "claude": 0}.items():
        sq_rows = [r for r in seq if r["model"] == m]
        uc_rows = [r for r in uc if r["model"] == m]
        assert sum(r["async_reference"] for r in sq_rows) == 26
        assert sum(r["async_type_correct"] for r in sq_rows) == expected
        if m == "gemini":
            assert sum(r["async_predicted"] for r in sq_rows) == 26
        assert sum(r["empty_fragment_pair"] for r in sq_rows) == 10
        assert sum(r["both_empty_count"] for r in uc_rows) == 51
        low = [r for r in uc_rows if cases[r["id"], m]["complexity"] == "Low"]
        assert len(low) == 10 and all(r["both_empty_count"] == 3 for r in low)
    assert sum(r["wrong_endpoint_messages"] for r in seq) == 15
    assert sum(r["wrong_endpoint_messages"] > 0 for r in seq) == 6
    assert {(r["id"], r["model"]) for r in seq if r["both_visible_brackets_retained"]} == {
        (d, "gemini") for d in VISIBLE_GUARDS if d not in {"SQ011", "SQ016"}}
    assert all(r["schema_pass"] and r["representation"] == 1 for r in uc)
    assert sum(r["endpoint_fields"] for r in uc) == 1508
    assert len(errors) == 8 and all(e["declared_role"] == "actor" and
                                    e["expected_role"] == "use_case" for e in errors)
    assert Counter((e["id"], e["model"]) for e in errors) == {
        ("UC021", "openai"): 2, ("UC025", "openai"): 2,
        ("UC027", "openai"): 3, ("UC029", "openai"): 1}
    write("sequence_diagnostics.csv", seq)
    write("usecase_roles.csv", uc)
    write("usecase_role_errors.csv", errors)
    print("Verified 870 ordered message labels, 15 endpoint discrepancies in six responses, "
          "eight bracket penalties and eight wrong-role references in four Use Case responses. "
          "Checked two untested Class proposals separately.")


if __name__ == "__main__":
    main()
