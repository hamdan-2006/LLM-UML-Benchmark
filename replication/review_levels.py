"""Describe agreement on the same 90 diagrams, pooled and by assigned level.

Each observation is one diagram with two 12-item means and two decisions.
Cross-tab columns list Reviewer 1 first. A blank action kappa means that
expected agreement is one. Only the pooled row reports the decomposition.
No independence assumption or significance test is used here.
"""
from pathlib import Path

import numpy as np
import pandas as pd

LEVELS = ["Low", "Medium", "High"]
ACTIONS = ["Retain", "Revise"]


def summarize(level, scores, actions):
    x = scores.to_numpy(dtype=float)
    n, k = x.shape
    # Two-way, single-measure absolute agreement ICC(A,1).
    row = x.mean(axis=1, keepdims=True)
    col = x.mean(axis=0)
    ms_rows = k * row.var(ddof=1)
    ms_cols = n * col.var(ddof=1)
    ms_error = np.square(x - row - col + x.mean()).sum() / ((n - 1) * (k - 1))
    icc = (ms_rows - ms_error) / (
        ms_rows + (k - 1) * ms_error + k * (ms_cols - ms_error) / n
    )
    tab = pd.crosstab(actions[1], actions[2]).reindex(
        index=ACTIONS, columns=ACTIONS, fill_value=0
    ).to_numpy()
    assert tab.sum() == n
    observed = np.trace(tab) / n
    expected = (tab.sum(axis=0) @ tab.sum(axis=1)) / (n * n)
    return dict(assigned=level, n=n, r1_mean=col[0], r2_mean=col[1],
                r1_sd=x[:, 0].std(ddof=1), r2_sd=x[:, 1].std(ddof=1),
                r2_minus_r1=col[1] - col[0], ICC_A1=icc,
                Pearson=scores[1].corr(scores[2]),
                Spearman=scores[1].rank().corr(scores[2].rank()),
                retain_retain=tab[0, 0], retain_revise=tab[0, 1],
                revise_retain=tab[1, 0], revise_revise=tab[1, 1],
                action_agreement=observed,
                action_kappa=(observed - expected) / (1 - expected) if expected < 1 else None)


def run(root):
    if not __debug__:
        raise RuntimeError("Enable assertions for the reviewer checks.")
    data = pd.read_csv(root / "inputs/reviews.csv", keep_default_na=False)
    items = [f"c{i}" for i in range(1, 13)]
    assert len(data) == 180 and data[items].isin(range(1, 6)).all().all()
    assert data.action.isin(ACTIONS).all() and data.assigned.isin(LEVELS).all()
    data["score"] = data[items].sum(axis=1) / len(items)
    paired = data.pivot(index=["assigned", "id"], columns="reviewer", values=["score", "action"])
    assert len(paired) == paired.index.get_level_values("id").nunique() == 90
    assert paired.notna().all().all() and set(data.reviewer) == {1, 2}
    scores, actions = paired.score.astype(float), paired.action
    rows = [summarize("Pooled", scores, actions)]
    for level in LEVELS:
        assert len(scores.loc[level]) == 30
        rows.append(summarize(level, scores.loc[level], actions.loc[level]))

    # Repeat each level mean for its own diagrams. The same denominator (n-1)
    # in all three covariances preserves the total = between + within identity.
    means = scores.groupby(level="assigned").transform("mean")
    centered = scores - means
    total, between, within = (a[1].cov(a[2]) for a in (scores, means, centered))
    assert np.isclose(total, between + within) and total != 0
    rows[0].update(total_covariance=total, between_level_covariance=between,
                   within_level_covariance=within, between_level_share=between / total,
                   centered_Pearson=centered[1].corr(centered[2]))
    out = root / "results"
    out.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(out / "review_levels.csv", index=False, float_format="%.12g")
    print("Rebuilt pooled and within-level agreement for 90 diagram pairs.")


if __name__ == "__main__":
    run(Path(__file__).resolve().parent)
