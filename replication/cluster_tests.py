"""Exact label permutations for fixed diagram-level ranks, after analyze.py.

Run python -B cluster_tests.py in the bundle. These are conditional sensitivity
tests. For the omnibus null, each block's joint response vector is invariant
to relabeling the three models. For a pair the corresponding null permits a
joint swap of the two labels (a common sign flip). Label assignments are
independent across blocks. A scenario keeps all its views together. A domain
keeps all its scenarios and views together. Behavior uses Sequence alone.

The pooled statistic and effect size still describe diagram-level ranks.
The conditional reference distribution changes. No score averaging, model
reruns or Monte Carlo draws are involved. The nominal columns in the output
reproduce the original analyses for comparison.
"""
from collections import Counter
from itertools import combinations, permutations
from math import isclose
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata


RESULTS = Path(__file__).resolve().parent / "results"
POOLED = ["composite", "structural", "relationship", "functional"]
INDEX = ["domain", "scenario", "view", "id"]


def read(name):
    return pd.read_csv(RESULTS / (name + ".csv"), float_precision="round_trip")


def omnibus(scores, block):
    """Upper tail of the usual tie-corrected Friedman Q under joint permutations."""
    # Twice the centered midranks are integers and each row sums to zero.
    ranks = (2 * rankdata(scores, axis=1, method="average") - 4).astype(int)
    assert (ranks.sum(axis=1) == 0).all()
    ranks_by_block = pd.DataFrame(ranks, index=scores.index).groupby(level=block).sum()
    target = int((ranks.sum(axis=0) ** 2).sum())
    scale = int((ranks ** 2).sum())
    # The denominator stays fixed under relabeling, even with ties.
    q = 2 * target / scale if scale else 0.0

    # A common label permutation permutes the three sums of a block. Distinct
    # permutations of those sums have equal multiplicity. Count each once.
    # We need two coordinates since the third is minus their sum.
    counts = {(0, 0): 1}
    for row in ranks_by_block.to_numpy().tolist():
        next_counts = Counter()
        for dx, dy, _ in set(permutations(row)):
            for (x, y), freq in counts.items():
                next_counts[x + dx, y + dy] += freq
        counts = next_counts
    tail = sum(freq for (x, y), freq in counts.items()
               if x*x + y*y + (x+y)**2 >= target)
    total = sum(counts.values())
    return dict(n_diagrams=len(scores), informative_diagrams=int(ranks.any(axis=1).sum()),
                n_blocks=len(ranks_by_block), informative_blocks=int(ranks_by_block.any(axis=1).sum()),
                chi2=q, Kendall_W=q / (2 * len(scores)), extreme=tail, assignments=total,
                p_exact=tail / total)


def paired(differences, block):
    """Two-sided exact tail of the diagram-level signed-rank statistic."""
    # Rank all nonzero diagram differences together before summing within
    # blocks. A common swap negates the whole signed sum for a block.
    d = differences.to_numpy()
    ranks = np.zeros(len(d), dtype=int)
    ranks[d != 0] = (2 * rankdata(abs(d[d != 0]), method="average")).astype(int)
    signed = ranks * np.sign(d).astype(int)
    sums = pd.Series(signed, index=differences.index).groupby(level=block).sum()
    target = abs(int(sums.sum()))
    w = (int(ranks.sum()) - target) / 4
    # Zero sums are invariant. For all other blocks keep both signs, including
    # separate flips of blocks with the same absolute rank sum.
    counts = {0: 1}
    for weight in sums[sums != 0].abs().tolist():
        next_counts = Counter()
        for value, freq in counts.items():
            next_counts[value + weight] += freq
            next_counts[value - weight] += freq
        counts = next_counts
    tail = sum(freq for value, freq in counts.items() if abs(value) >= target)
    total = sum(counts.values())
    assert total == 2 ** int((sums != 0).sum())
    return dict(n_diagrams=len(d), nonzero_diagrams=int((d != 0).sum()), n_blocks=len(sums),
                informative_blocks=int((sums != 0).sum()), delta=d.mean(), W=w,
                extreme=tail, assignments=total, p_exact=tail / total)


def adjust_holm(rows):
    """One family of three model contrasts for this outcome and blocking unit."""
    floor = 0.0
    for i, row in enumerate(sorted(rows, key=lambda r: r["p_exact"])):
        floor = max(floor, min(1.0, (len(rows) - i) * row["p_exact"]))
        row["adjusted"] = floor


def data():
    # Use the full-precision corrected scores, then round once for ranking.
    z = read("key_comparison").merge(
        read("cases")[["id", "model", "scenario", "domain", "view", "complexity"]],
        on=["id", "scenario", "model"], validate="one_to_one")
    assert len(z) == 270 and set(z.model) == {"claude", "gemini", "openai"}
    assert (z.groupby("id")[["scenario", "domain", "view", "complexity"]].nunique() == 1).all().all()
    assert z.id.nunique() == 90 and set(z.view) == {"UseCase", "Class", "Sequence"}
    assert z.groupby(["scenario", "model"]).view.nunique().eq(3).all()
    meta = z[["scenario", "domain", "complexity"]].drop_duplicates()
    assert len(meta) == 30 and meta.scenario.is_unique and meta.domain.nunique() == 10
    assert meta.complexity.nunique() == 3 and meta.groupby(["domain", "complexity"]).size().eq(1).all()
    z["composite"] = z.corrected
    for name in POOLED[1:] + ["behavioral"]:
        z[name] = z["corrected_" + name + "_understanding"]
    sq = z[z.view == "Sequence"].merge(read("brackets")[["id", "model", "before", "after"]],
                                        on=["id", "model"], validate="one_to_one")
    assert len(sq) == 90 and np.allclose(sq.before, sq.behavioral, rtol=0, atol=1e-12)
    return z, sq


def run():
    if not __debug__:
        raise RuntimeError("Enable assertions for the cluster checks.")
    main, sequence = data()
    nominal = read("friedman").set_index(["analysis", "outcome"])
    pairs = read("paired").set_index(["analysis", "outcome", "a", "b"])
    tests, contrasts = [], []
    for outcome in POOLED + ["behavioral"]:
        behavior = outcome == "behavioral"
        frame = sequence if behavior else main
        for rule in (["baseline", "plain_guards"] if behavior else ["baseline"]):
            field = "after" if rule == "plain_guards" else outcome
            scores = frame.pivot(index=INDEX, columns="model", values=field).round(12)
            assert scores.shape == (30 if behavior else 90, 3) and np.isfinite(scores).all().all()
            original = (read("bracket_test").iloc[0] if rule == "plain_guards" else
                        nominal.loc[("Sequence" if behavior else "Pooled", outcome)])
            for block in (["scenario"] if behavior else ["scenario", "domain"]):
                result = omnibus(scores, block)
                assert isclose(result["chi2"], original.chi2, abs_tol=1e-10)
                assert isclose(result["Kendall_W"], original.W, abs_tol=1e-10)
                tests.append(dict(outcome=outcome, rule=rule, block=block, **result,
                                  p_asymptotic=original.p))
                if behavior:
                    continue
                family = []
                for a, b in combinations(scores.columns, 2):
                    result = paired((scores[a] - scores[b]).round(12), block)
                    old = pairs.loc[("Pooled", outcome, a, b)]
                    assert result["W"] == old.W and result["nonzero_diagrams"] == old.nonzero
                    assert isclose(result["delta"], old.delta, abs_tol=1e-10)
                    family.append(dict(outcome=outcome, block=block, a=a, b=b, **result,
                                       nominal_adjusted=old.adjusted))
                adjust_holm(family)
                contrasts.extend(family)

    assert len(tests) == 10 and len(contrasts) == 24
    for name, rows in [("cluster_omnibus", tests), ("cluster_paired", contrasts)]:
        pd.DataFrame(rows).to_csv(RESULTS / (name + ".csv"), index=False, float_format="%.12g")
    print("Verified 10 exact omnibus tests and 24 paired contrasts with joint label permutations.")


if __name__ == "__main__":
    run()
