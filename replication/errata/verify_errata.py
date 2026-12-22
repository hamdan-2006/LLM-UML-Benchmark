"""Check this release's candidate keys, prompts and proposed sequence sources offline.

Run python errata/verify_errata.py [path/to/replication/package].
This checks source anchors and the supported sequence syntax. It cannot establish
whether a paraphrase is semantically adequate or replace independent human review.
"""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator
from PIL import Image

HERE = Path(__file__).resolve().parent
VIEWS = {"UC": "UseCase", "CL": "Class", "SQ": "Sequence"}
TOTALS = {"UC": 186, "CL": 176, "SQ": 204}
# Each tuple lists the checks (call and response name), then the success action.
GATES = {
    11: (
        [("verifyEligibility", "eligible"), ("checkAvailability", "available")],
        "createLoan",
    ),
    12: ([("checkAvailability", "availabilityResult")], "create"),
    13: (
        [("checkPrerequisite", "prerequisiteResult"), ("hasSeat", "seatAvailable")],
        "create",
    ),
    14: ([("processPayment", "paymentResult")], "createOrder"),
    15: (
        [("authenticate", "authenticationResult"), ("validateFunds", "fundsAvailable")],
        "createTransfer",
    ),
    16: (
        [("checkSeatAvailability", "seatResult"), ("processPayment", "paymentResult")],
        "issueTicket",
    ),
    17: ([("checkAvailability", "availabilityResult")], "create"),
    18: ([("validateBalance", "validationResult")], "create"),
    19: ([("checkAvailability", "availabilityResult")], "create"),
    20: ([("checkCapacity", "capacityResult")], "create"),
}
MESSAGE = re.compile(r"(\w+) (->|-->|->>) (\w+): (.+)")


def read(path):
    return path.read_text(encoding="utf-8")


def unique_fields(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Repeated field in JSON object")
    return obj


def lines(text):
    return [line.strip() for line in text.splitlines() if line.strip()]


def original(inputs, did):
    file = inputs / "diagrams" / did / "diagram.puml"
    source = lines(read(file))
    with Image.open(file.with_suffix(".png")) as image:
        embedded = lines(image.info["plantuml"].split("@enduml")[0])
    assert source == embedded + ["@enduml"], did
    return source


def anchors(kind, source):
    """Recover the complete, ordered evidence lists for each qualifying item."""
    if kind == "UC":
        actors = {s.split()[-1]: s for s in source if s.startswith("actor ")}
        for s in source:
            if s.startswith("usecase "):
                alias = s.split(" as ")[1]
                edges = [e for e in source if e.endswith(" --> " + alias)]
                yield [s, *(actors[e.split()[0]] for e in edges), *edges]
    elif kind == "CL":
        owner = None
        for s in source:
            if s.startswith("class "):
                owner = s
            elif s == "}":
                owner = None
            elif s.startswith("+") and "(" in s:
                assert owner, s
                yield [owner, s]
    else:
        for s in source:
            msg = MESSAGE.fullmatch(s)
            if msg and re.fullmatch(r"\w+\(.*\)", msg[4]):
                yield [s]


def verify_prompts(inputs):
    files = inputs.parent / "errata" / "prompts"
    assert {p.stem for p in files.glob("*.md")} == set(VIEWS.values())
    validators = {}
    for prefix, view in VIEWS.items():
        schema = json.loads(read(inputs / f"{view}_schema_snapshot.json"))
        Draft202012Validator.check_schema(schema)
        validators[prefix] = Draft202012Validator(schema)
        prompt = read(files / f"{view}.md")
        old = read(inputs / f"{view}_prompt_snapshot.md")
        template = old[old.index("{") : old.rindex("}") + 1]
        assert prompt.count(template) == 1 and "The system shall" in prompt, view
        assert "FR1, FR2" in prompt and "only when no qualifying action" in prompt, view
        example = json.loads(template)
        assert example["diagram_type"] == view, view
        assert set(example) == set(schema["required"]), view
        example["diagram_id"] = f"{prefix}001"
        example["functional_requirements"][0]["requirement"] = "Example only."
        validators[prefix].validate(example)
    return validators


def verify_candidates(inputs, validators):
    candidates = json.loads(
        read(inputs.parent / "errata" / "candidate_requirements.json"), object_pairs_hook=unique_fields
    )
    records = json.loads(read(inputs / "records.json"))
    additions = json.loads(read(inputs / "sequence_additions.json"))
    assert (
        set(records)
        == set(candidates)
        == {f"{kind}{i:03}" for kind in VIEWS for i in range(1, 31)}
    )
    assert set(additions) == {f"SQ{i:03}" for i in GATES}
    totals = Counter()
    for did, requirements in candidates.items():
        kind = did[:2]
        expected = list(anchors(kind, original(inputs, did)))
        assert len(requirements) == len(expected) > 0, did
        items = []
        for i, (r, evidence) in enumerate(zip(requirements, expected), 1):
            assert set(r) == {"id", "requirement", "evidence"}, (did, i)
            assert r["id"] == f"FR{i}" and r["evidence"] == evidence, (did, i)
            assert re.fullmatch(r"The system shall [a-z].+\.", r["requirement"]), (
                did,
                i,
            )
            if kind == "UC":
                for anchor in evidence:
                    if anchor.startswith("actor "):
                        role = anchor[6:].split(" as ")[0].strip('"').casefold()
                        words = r["requirement"].casefold().removesuffix(".").split()
                        assert set(role.split()) <= set(words), (did, i, role)
            items.append({"id": r["id"], "requirement": r["requirement"]})
        assert len({r["requirement"].casefold() for r in items}) == len(items), did
        projected = {**records[did]["key"], "functional_requirements": items}
        assert projected["diagram_id"] == did
        if did in additions:
            projected["messages"] = projected["messages"] + [additions[did]]
        validators[kind].validate(projected)
        # Independently compare coverage against the structured reference keys.
        if kind == "UC":
            assert projected["use_cases"] == [a[0].split('"')[1] for a in expected], did
        elif kind == "CL":
            ops = [
                (c["name"], op) for c in projected["classes"] for op in c["operations"]
            ]
            assert ops == [(a[0].split()[1], a[1]) for a in expected], did
        else:
            calls = [m["message"] for m in projected["messages"] if "(" in m["message"]]
            assert calls == [a[0].split(": ", 1)[1] for a in expected], did
        totals[kind] += len(items)
    assert totals == TOTALS, totals
    # Examples of over-specific or generic claims avoided in this candidate set.
    avoid = {
        "UC005": "identify|credentials",
        "SQ001": "availab",
        "SQ002": "status",
        "SQ004": r"names?|prices?",
        "SQ009": r"prices?",
        "SQ010": r"date|time|location",
        **{
            f"CL{i:03}": r"multiplicit|lifecycle|maintain the classes|support the operations"
            for i in range(11, 31)
        },
    }
    for did, terms in avoid.items():
        assert all(
            not re.search(terms, r["requirement"], re.IGNORECASE)
            for r in candidates[did]
        ), did
    return totals


def verify_sequence(inputs, n, checks, commit):
    """Verify every path in the proposed success-nested alt/else subset."""
    did = f"SQ{n:03}"
    old = original(inputs, did)
    source = lines(read(inputs.parent / "errata" / "sequence_sources" / (did + ".puml")))
    assert source != old and source[-1] == "@enduml", did
    first = next(i for i, s in enumerate(old) if MESSAGE.fullmatch(s))
    assert source[: first + 1] == old[: first + 1], did
    assert old[first + 1].startswith("alt "), did
    roles = {
        s.split()[-1]
        for s in source[:first]
        if s.startswith(("actor ", "participant "))
    }
    request = MESSAGE.fullmatch(source[first])
    actor, system = request[1], request[3]
    body = source[first:-1]
    position = 0

    def take_messages():
        nonlocal position
        messages = []
        while position < len(body):
            m = MESSAGE.fullmatch(body[position])
            if not m:
                break
            sender, arrow, receiver, label = m.groups()
            assert {sender, receiver} <= roles, (did, body[position])
            messages.append((sender, arrow, receiver, label))
            position += 1
        return messages

    def paths(level):
        nonlocal position
        block = take_messages()
        if level == len(checks):
            assert block and block[0][3].startswith(commit + "("), did
            return [block]
        call, result = checks[level]
        assert len(block) >= 2, did
        a, arrow, b, label = block[-2]
        assert arrow == "->" and label.startswith(call + "("), did
        assert block[-1] == (b, "-->", a, result), did
        assert body[position].split()[:2] == ["alt", result], did
        position += 1
        success = paths(level + 1)
        assert body[position].startswith("else "), did
        position += 1
        failure = take_messages()
        assert failure and body[position] == "end", did
        position += 1
        return [block + rest for rest in success + [failure]]

    traces = paths(0)
    assert position == len(body) and len(traces) == 1 + len(checks), did
    reasons = set()
    for i, trace in enumerate(traces):
        operations = [m[3].split("(")[0] for m in trace]
        available = len(checks) if i == 0 else len(checks) - i + 1
        for j, (call, _) in enumerate(checks):
            assert operations.count(call) == int(j < available), (did, i, call)
        assert operations.count(commit) == int(i == 0), (did, i)
        assert operations.count("displayFailure") == int(i != 0), (did, i)
        assert trace[-1][:3] == (system, "-->", actor), (did, i)
        if i:
            assert re.fullmatch(r"displayFailure\(\w+\)", trace[-1][3]), (did, i)
            reasons.add(trace[-1][3])
        if n == 14:
            assert operations[:4] == [
                "checkout",
                "calculateTotal",
                "total",
                "submitPayment",
            ]
            assert operations[-2] == ("paymentDeclined" if i else "orderConfirmation")
    assert len(reasons) == len(checks), did
    return len(traces)


def main():
    if not __debug__:
        raise RuntimeError("Run without the Python optimization flag")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", nargs="?", type=Path, default=HERE.parent)
    inputs = parser.parse_args().package.resolve() / "inputs"
    validators = verify_prompts(inputs)
    totals = verify_candidates(inputs, validators)
    assert {p.stem for p in (inputs.parent / "errata" / "sequence_sources").glob("*.puml")} == {
        f"SQ{n:03}" for n in GATES
    }
    paths = sum(verify_sequence(inputs, n, *spec) for n, spec in GATES.items())
    assert paths == 24
    print(
        f"PASS. Three prompt templates, {sum(totals.values())} candidate statements "
        f"{dict(totals)} and evidence for 90 original sources. "
        f"Checked {paths} paths across 10 proposed sequence sources."
    )


if __name__ == "__main__":
    main()
