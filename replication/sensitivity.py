"""Check how scoring conventions affect the same 270 archived responses.

Run after analyze.py. The optional positional argument points to a trusted,
extracted replication package. We use that package's normalization and UUAF
functions. No prompt, diagram, answer key, prediction or main score is edited.
Each diagnostic changes just one rule relative to the source-corrected score.
The separate "archived" row describes the original keys before correction.
"""
import argparse
import json
import re
import sys
from difflib import SequenceMatcher
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy.stats import friedmanchisquare

from model_stats import signed_rank


RULES = ("composite", "archived", "relaxed_score", "undirected", "one_to_one",
         "plain_guards", "score_60", "score_80", "score_90", "score_100",
         "candidate_keys", "without_function", "unique_messages", "strict_format")


def strict_format(composite, representation, direct, dimensions):
    """Withhold format credit for repaired output. Keep the content and divisor."""
    if dimensions not in (4, 5) or not 0 <= representation <= 1:
        raise ValueError("Invalid dimension count or representation score")
    return composite if direct else composite - representation / dimensions


def holm(p):
    order = np.argsort(p)
    adjusted = np.maximum.accumulate(np.asarray(p)[order] * np.arange(len(p), 0, -1))
    return adjusted[np.argsort(order)].clip(max=1)


def match(eligible, quality=None):
    """Maximum-cardinality matching. Break ties by total similarity if supplied.

    We can assign at most k pairs. A bonus of k + 1 per qualifying edge
    therefore takes priority over all quality values in [0, 1] combined.
    Zero-weight assignments merely pad the solution and are discarded.
    """
    if not eligible.size:
        return set()
    k = min(eligible.shape)
    weights = eligible * (k + 1 + (0 if quality is None else quality))
    rows, cols = linear_sum_assignment(weights, maximize=True)
    return {(int(i), int(j)) for i, j in zip(rows, cols) if eligible[i, j]}


def paired_f1(count, n_predictions, n_references):
    total = n_predictions + n_references
    return 2 * count / total if total else 1.0


def requirement_diagnostic(pred, gold, did, model, edges):
    # Positions index the sorted, deduplicated normalized strings, not raw IDs.
    ratios = np.array([[SequenceMatcher(None, p, g).ratio() for g in gold]
                       for p in pred]).reshape(len(pred), len(gold))
    eligible = ratios >= .70
    selected = match(eligible, ratios)
    for i, j in zip(*np.nonzero(eligible)):
        edges.append(dict(id=did, model=model, prediction=pred[i], reference=gold[j],
                          ratio=ratios[i, j], selected_one_to_one=(i, j) in selected))
    return dict(predictions=len(pred), references=len(gold),
                predictions_matching_multiple=int((eligible.sum(axis=1) > 1).sum()),
                references_matching_multiple=int((eligible.sum(axis=0) > 1).sum()),
                one_to_one_count=len(selected),
                one_to_one_f1=paired_f1(len(selected), len(pred), len(gold)))


def reverse_association(edge):
    src, dst, kind, label, left, right = edge
    return dst, src, kind, label, right, left


def association_diagnostic(predicted, reference):
    """Permit reversal only between plain associations, at each component.

    A multiplicity match normally ignores edge type. Keep that direct match
    when a directional edge was mislabeled as an association. Independently
    sorting all plain associations could otherwise destroy existing credit.
    """
    scores = {}
    for name, slots in (("exact", (0, 1, 2, 3, 4, 5)), ("type", (0, 1, 2)),
                        ("multiplicity", (0, 1, 4, 5))):
        eligible = np.zeros((len(predicted), len(reference)), dtype=bool)
        for i, p in enumerate(predicted):
            for j, g in enumerate(reference):
                options = [p]
                if g[2] == p[2] == "association":
                    options.append(reverse_association(p))
                eligible[i, j] = any(all(a[k] == g[k] for k in slots) for a in options)
        scores[name] = paired_f1(len(match(eligible)), len(predicted), len(reference))
    return scores


def without_visibility(obj):
    # The caller supplies a fresh normalized object for this check.
    for cls in obj["classes"].values():
        for name in ("attributes", "operations"):
            cls[name] = sorted({re.sub(r"^[+#~-]\s*", "", x) for x in cls[name]})
    return obj


def without_brackets(obj):
    def plain(x):
        return x[1:-1].strip() if x.startswith("[") and x.endswith("]") else x
    obj["combined_fragments"] = sorted({(k, plain(x), plain(y))
                                         for k, x, y in obj["combined_fragments"]})
    return obj


def summarize(cases):
    means, tests, pairs, blocks = [], [], [], []
    for rule in RULES:
        table = cases.groupby(["scenario", "model"])[rule].mean().unstack()
        assert table.shape == (30, 3) and np.isfinite(table.to_numpy()).all()
        z = table.round(12)
        leads = z.eq(z.max(axis=1), axis=0)
        changes = (cases[rule] - cases.composite).abs() > 1e-12
        for m in table:
            means.append(dict(rule=rule, model=m, mean=table[m].mean(),
                              sole_top=int((leads[m] & leads.sum(axis=1).eq(1)).sum()),
                              shared_top=int((leads[m] & leads.sum(axis=1).gt(1)).sum()),
                              changed=int((changes & cases.model.eq(m)).sum())))
            for scenario, value in table[m].items():
                blocks.append(dict(rule=rule, scenario=scenario, model=m, composite=value))
        stat, p = friedmanchisquare(*z.to_numpy().T)
        tests.append(dict(rule=rule, n=len(z), changed=int(changes.sum()),
                          chi2=stat, p=p, W=stat/(2*len(z))))
        group = []
        for a, b in combinations(z.columns, 2):
            diff = (z[a] - z[b]).round(12)
            w, p, n, method = signed_rank(diff.to_numpy())
            group.append(dict(rule=rule, a=a, b=b, delta=diff.mean(),
                              W=w, p=p, nonzero=n, method=method))
        for r, adjusted in zip(group, holm([r["p"] for r in group])):
            pairs.append(dict(**r, adjusted=adjusted))
    return dict(scenario_sensitivity=means, sensitivity_tests=tests,
                sensitivity_pairs=pairs, sensitivity_scenarios=blocks)


def run(root):
    if not __debug__:
        raise RuntimeError("Enable assertions to verify the diagnostics.")
    root = Path(root).resolve()
    if not (root / "source" / "uuaf.py").is_file():
        raise ValueError("Expected an extracted replication package with source/uuaf.py.")
    # Import the exact evaluator from the trusted replication bundle.
    sys.path.insert(0, str(root))
    from source.uuaf import (dims_cl, dims_sq, evaluate_class, evaluate_sequence,
                            normalize_class, normalize_sequence)
    from source.normalize import norm_requirements
    from source.json_response import parse_json_response
    from source.metrics import req_score

    def load(path):
        return json.loads((root / path).read_text(encoding="utf-8"))

    output = root / "results"
    key_scores = pd.read_csv(output / "key_comparison.csv", float_precision="round_trip")
    records = load("inputs/records.json")
    replies = load("inputs/sequence_additions.json")
    proposed = load("errata/candidate_requirements.json")
    assert len(records) == 90 and set(proposed) == set(records)
    assert len(key_scores) == 270 and not key_scores.duplicated(["id", "model"]).any()
    rows, edges, reversals = [], [], []
    for observed in key_scores.itertuples(index=False):
        did, m = observed.id, observed.model
        rec = records[did]
        assert observed.scenario == rec["metadata"]["common_case_id"]
        key = rec["key"]
        if did in replies:
            key = dict(key, messages=key["messages"] + [replies[did]])
        predicted = rec["responses"][m]["parsed"]
        view = key["diagram_type"]
        k = 5 if view == "Sequence" else 4
        main = observed.corrected
        row = dict(id=did, scenario=observed.scenario, model=m, view=view,
                   complexity=rec["metadata"]["complexity"], composite=main,
                   archived=observed.original, relaxed_score=main,
                   undirected=main, plain_guards=main)
        p, g = norm_requirements(predicted), norm_requirements(key)
        old_f = observed.corrected_functional_understanding
        assert abs(req_score(p, g)["f1"] - old_f) < 1e-12
        row.update(requirement_diagnostic(p, g, did, m, edges))
        row["functional"] = old_f
        # Re-average the applicable dimensions separately for each diagram.
        row["without_function"] = (k * main - old_f) / (k - 1)
        raw = rec["responses"][m]["raw"]
        parsed = parse_json_response(raw)
        assert parsed.data == predicted and parsed.recovered_json_valid
        row["parse_method"] = parsed.recovery_method
        row["strict_format"] = strict_format(
            main, observed.corrected_representation_quality, parsed.direct_json_valid, k
        )
        row["unique_messages"] = main
        row["one_to_one"] = main + (row["one_to_one_f1"] - old_f)/k
        assert row["one_to_one_f1"] <= old_f + 1e-12
        candidates = norm_requirements({"functional_requirements": proposed[did]})
        assert candidates and len(candidates) == len(proposed[did])
        row["candidate_n"] = len(candidates)
        row["candidate_f1"] = req_score(p, candidates)["f1"]
        row["candidate_keys"] = main + (row["candidate_f1"] - old_f)/k
        for pct in (60, 80, 90, 100):
            val = req_score(p, g, pct/100)["f1"]
            row[f"score_{pct}"] = main + (val - old_f)/k
        if view == "Class":
            a, b = normalize_class(predicted), normalize_class(key)
            details = evaluate_class(a, b)
            old_r = observed.corrected_relationship_understanding
            assert abs(dims_cl(details)["relationship_understanding"] - old_r) < 1e-12
            s = association_diagnostic(a["relationships"], b["relationships"])
            new_r = sum(s.values())/3
            row["undirected"] = main + (new_r - old_r)/k
            assert new_r >= old_r - 1e-12
            if abs(new_r - old_r) > 1e-12:
                flipped = [x for x in a["relationships"] if x[2] == "association"
                           and x not in b["relationships"]
                           and reverse_association(x) in b["relationships"]]
                assert flipped
                for x in flipped:
                    reversals.append(dict(id=did, model=m, source=x[0], target=x[1],
                                          label=x[3], source_multiplicity=x[4],
                                          target_multiplicity=x[5], before=old_r, after=new_r,
                                          exact_after=s["exact"], type_after=s["type"],
                                          multiplicity_after=s["multiplicity"]))
            relaxed = evaluate_class(without_visibility(a), without_visibility(b))
            new_s = dims_cl(relaxed)["structural_understanding"]
            row["relaxed_score"] = main + (new_s-observed.corrected_structural_understanding)/k
        elif view == "Sequence":
            # On these responses the order term repeats the message score exactly.
            # Redistribute the 60% extraction weight from 6 slots to 4.
            sq = evaluate_sequence(normalize_sequence(predicted), normalize_sequence(key))
            terms = {key: val["f1"] for key, val in sq["dimensions"].items()}
            msg = terms["messages"]
            assert terms["message_order"] == msg
            others = sum(terms[t] for t in ("participants", "message_type", "combined_fragments"))
            row["unique_messages"] = main + .05 * (others - 3 * msg)
            a = without_brackets(normalize_sequence(predicted))
            b = without_brackets(normalize_sequence(key))
            new_b = dims_sq(evaluate_sequence(a, b))["behavioral_understanding"]
            row["plain_guards"] = main + (new_b-observed.corrected_behavioral_understanding)/k
        rows.append(row)
    cases = pd.DataFrame(rows)
    assert cases.groupby(["model", "scenario"])["view"].nunique().eq(3).all()
    assert cases.loc[:, list(RULES)].map(lambda x: -1e-12 <= x <= 1+1e-12).all().all()
    assert {(x["id"], x["model"]) for x in reversals} == {("CL020", "gemini"), ("CL029", "openai")}
    assert (cases.predictions_matching_multiple > 0).sum() == 40
    ex = cases[cases.id == "UC005"]
    assert len(ex) == 3 and ex.functional.eq(1).all() and ex.one_to_one_f1.eq(.8).all()
    assert cases.parse_method.value_counts().to_dict() == {
        "direct": 224, "markdown_fence_removed": 33, "missing_delimiters_completed": 13
    }
    assert cases.strict_format.lt(cases.composite).equals(cases.parse_method.ne("direct"))
    outputs = summarize(cases)
    outputs.update(sensitivity_cases=cases, requirement_matches=edges, association_changes=reversals)
    summary = pd.DataFrame(outputs["sensitivity_pairs"])
    baseline = pd.read_csv(output / "paired.csv")
    base = baseline[(baseline.analysis == "Scenario") & (baseline.outcome == "composite")]
    join = base.merge(summary[summary.rule == "composite"], on=["a", "b"], validate="one_to_one")
    assert len(join) == 3
    for field in ("delta", "W", "p", "adjusted"):
        assert np.allclose(join[field+"_x"], join[field+"_y"], atol=1e-10, rtol=1e-10)
    for name, data in outputs.items():
        pd.DataFrame(data).to_csv(output / f"{name}.csv", index=False, float_format="%.17g")
    print(f"Verified {len(RULES)} scoring rules, {len(summary)} paired scenario contrasts and "
          f"{len(reversals)} undirected association reversals.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", nargs="?", type=Path, default=Path(__file__).resolve().parent,
                        help="trusted replication package directory (default: script folder)")
    run(parser.parse_args().bundle)
