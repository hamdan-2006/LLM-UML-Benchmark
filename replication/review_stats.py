"""Recompute the scenario-aware rating analyses in Appendix E.

Run from the extracted archive with Python 3.12, or supply a bundle directory.
We use 90 diagrams to describe the two rating records. For inference we keep
all three views of each scenario together. The two records are paired, and the
second record began with a human-reviewed AI-assisted worksheet.
"""
from argparse import ArgumentParser
from collections import Counter
from itertools import permutations, product
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ITEMS = [f"c{i}" for i in range(1, 13)]
VIEWS = ["Use Case", "Class", "Sequence"]
LEVELS = ["Low", "Medium", "High"]
SEED, REPS = 2026, 3000


def exact_pratt(differences):
    """Two-sided signed-rank test, conditional on ranks and independent fair signs.

    Zeros contribute to rank assignment only. Integer double ranks retain all
    midranks. Subset-sum counts include each tied observation separately.
    """
    d = np.asarray(differences)
    assert d.ndim == 1 and np.array_equal(d, d.astype(int))
    doubled = (2 * stats.rankdata(abs(d))).astype(int)
    ranks = doubled[d != 0]
    total = int(ranks.sum())
    observed = min(int(doubled[d > 0].sum()), int(doubled[d < 0].sum()))
    ways = [1] + [0] * total
    for r in ranks:
        for t in range(total, int(r) - 1, -1):
            ways[t] += ways[t - r]
    assert sum(ways) == 2 ** len(ranks) and ways == ways[::-1]
    if len(ranks):
        w = stats.wilcoxon(d, zero_method="pratt", method="asymptotic").statistic
        assert w == observed / 2
    tail = sum(n for t, n in enumerate(ways) if min(t, total - t) <= observed)
    return dict(W=observed / 2, p=tail / (2 ** len(ranks)), n_nonzero=len(ranks))


def domain_pratt(differences, domains):
    """Keep scenario Pratt ranks, but reverse all signs in a domain together.

    Under the null, each independent domain's vector of paired differences
    is jointly sign symmetric. Enumerate all 2**10 assignments, including
    equal outcomes when signed ranks cancel inside a domain.
    """
    d = np.asarray(differences)
    blocks = np.asarray(domains)
    assert d.ndim == 1 and d.shape == blocks.shape and np.isfinite(d).all()
    signed = np.sign(d) * (2 * stats.rankdata(abs(d))).astype(int)
    totals = np.array([signed[blocks == b].sum() for b in np.unique(blocks)])
    assert totals.sum() == signed.sum() and 1 <= len(totals) <= 10
    signs = np.array(list(product((-1, 1), repeat=len(totals))))
    extreme = int(np.count_nonzero(abs(signs @ totals) >= abs(signed.sum())))
    return dict(n_domains=len(totals), domain_extreme=extreme,
                domain_assignments=len(signs), domain_p=extreme / len(signs))


def holm(p):
    order = np.argsort(p, kind="stable")
    out = np.maximum.accumulate(np.asarray(p)[order] * np.arange(len(p), 0, -1))
    return np.minimum(out[np.argsort(order)], 1.0)


def friedman3(matrix):
    """Tie-corrected Friedman statistic and exact within-block permutation tail.

    The tie pattern stays fixed in each block. Permuting the three labels
    uniformly gives equal probability to each distinct rank permutation.
    """
    x = np.asarray(matrix)
    assert x.ndim == 2 and x.shape[1] == 3
    q, p_asym = stats.friedmanchisquare(*x.T)
    ranks = (2 * stats.rankdata(x, axis=1) - 4).astype(int)
    target = int(np.sum(ranks.sum(axis=0) ** 2))
    assert np.isclose(q, 2 * target / np.sum(ranks ** 2))
    counts = {(0, 0): 1}
    for row in ranks:
        next_counts = Counter()
        for da, db, _ in set(permutations(row.tolist())):
            for (a, b), n in counts.items():
                next_counts[a + da, b + db] += n
        counts = next_counts
    tail = sum(n for (a, b), n in counts.items()
               if a * a + b * b + (a + b) ** 2 >= target)
    return dict(test="Friedman", n=len(x), chi2=q, p=tail / sum(counts.values()),
                p_method="exact within-block permutation", p_asymptotic=p_asym,
                Kendall_W=q / (2 * len(x)))


def icc(x):
    """Two-way single-rating absolute agreement and consistency, paired columns."""
    x = np.asarray(x, dtype=float)
    n, k = x.shape
    grand = x.mean()
    row = x.mean(axis=1)
    col = x.mean(axis=0)
    ss_rows = k * ((row - grand) ** 2).sum()
    ss_cols = n * ((col - grand) ** 2).sum()
    msr = ss_rows / (n - 1)
    msc = ss_cols / (k - 1)
    mse = (((x - grand) ** 2).sum() - ss_rows - ss_cols) / ((n - 1) * (k - 1))
    base = msr + (k - 1) * mse
    return np.array([(msr - mse) / (base + k * (msc - mse) / n),
                     (msr - mse) / base])


def kappa(a, b, levels, weighted=True):
    counts = np.array([[(np.logical_and(a == u, b == v)).sum() for v in levels]
                       for u in levels], dtype=float)
    assert counts.sum() == len(a) == len(b)
    index = np.arange(len(levels))
    weights = np.subtract.outer(index, index)**2 if weighted else 1 - np.eye(len(levels))
    expected = np.outer(counts.sum(axis=1), counts.sum(axis=0)) / counts.sum()
    return 1 - (counts * weights).sum() / (expected * weights).sum()


def run(root):
    if not __debug__:
        raise RuntimeError("Enable assertions for the reviewer checks.")
    root = Path(root)
    out = root / "results"
    out.mkdir(exist_ok=True)

    def save(rows, name):
        pd.DataFrame(rows).to_csv(out / (name + ".csv"), index=False, float_format="%.12g")

    data = pd.read_csv(root / "inputs/reviews.csv", keep_default_na=False)
    link = pd.read_csv(root / "inputs/review_map.csv").rename(columns={"worksheet_id": "id"})
    assert len(link) == 90 and link.id.is_unique and len(data) == 180
    data = data.merge(link, on=["id", "assigned", "view"], how="left", validate="many_to_one")
    assert data.scenario_id.notna().all() and data[ITEMS].isin(range(1, 6)).all().all()
    idx = pd.MultiIndex.from_product([sorted(link.scenario_id.unique()), VIEWS, [1, 2]],
                                    names=["scenario_id", "view", "reviewer"])
    ordered = data.set_index(idx.names, verify_integrity=True).reindex(idx)
    assert len(ordered) == 180 and ordered[ITEMS].notna().all().all()
    meta = ordered.reset_index()[["scenario_id", "benchmark_domain", "assigned"]].drop_duplicates()
    assert len(meta) == 30 and meta.scenario_id.is_unique
    assert meta.groupby(["benchmark_domain", "assigned"]).size().eq(1).all()
    assert set(meta.assigned) == set(LEVELS) and meta.benchmark_domain.nunique() == 10
    # Dimensions: scenario, diagram type, reviewer and criterion.
    x = ordered[ITEMS].to_numpy(int).reshape(30, 3, 2, 12)
    diagram = x.sum(axis=3).reshape(90, 2)
    item_sums = x.sum(axis=1)
    totals = item_sums.sum(axis=2)
    records = [ordered.xs(j, level="reviewer") for j in [1, 2]]
    assert records[0].index.equals(records[1].index)
    groups = records[0].id.str.split("-").str[1].to_numpy().reshape(30, 3)
    assert np.all(groups == groups[:, :1]) and len(set(groups[:, 0])) == 30
    group_means = pd.DataFrame(totals / 36, columns=["1", "2"])
    group_means.insert(0, "group", groups[:, 0])
    save(group_means.sort_values("group"), "review_groups")

    # Order domain labels exactly as the first axis of x, regardless of file order.
    domains = meta.set_index("scenario_id").loc[idx.levels[0], "benchmark_domain"].to_numpy()
    assert np.array_equal(idx.get_level_values(0)[::6], idx.levels[0])
    assert len(set(domains)) == 10 and set(Counter(domains).values()) == {3}
    # Diagram-level descriptive agreement and scenario-level paired contrasts.
    rows = []
    for i, name in enumerate(ITEMS):
        values = x[:, :, :, i].reshape(90, 2)
        a, b = values.T
        differences = item_sums[:, 1, i] - item_sums[:, 0, i]
        test = exact_pratt(differences)
        test.update(domain_pratt(differences, domains))
        rows.append(dict(criterion=name, kappa=kappa(a, b, range(1, 6)),
                         ICC=icc(values)[0], n_diagrams=90, n_scenarios=30, **test))
    items = pd.DataFrame(rows)
    items["adjusted"] = holm(items.p)
    items["domain_adjusted"] = holm(items.domain_p)
    save(items, "agreement_items")

    correlations = []
    for level, values in [("diagram", diagram), ("scenario", totals)]:
        a, b = values.T
        absolute, consistency = icc(values)
        cov = np.cov(values.T)
        assert np.isclose(consistency, 2 * cov[0, 1] / np.trace(cov))
        row = dict(unit=level, n=len(a), Pearson=stats.pearsonr(a, b).statistic,
                   Spearman=stats.spearmanr(a, b).statistic, ICC_A=absolute, ICC_C=consistency)
        if level == "diagram":
            row["actions_kappa"] = kappa(records[0].action, records[1].action,
                                         ["Retain", "Revise", "Remove"], False)
        else:
            row.update(exact_pratt(b - a))
            grouped = pd.read_csv(out / "review_groups.csv")
            assert np.isclose(row["Spearman"], stats.spearmanr(grouped["1"], grouped["2"]).statistic)
        correlations.append(row)
    save(correlations, "review_correlations")

    # Each paired bootstrap sample contains 30 whole scenarios with replacement.
    # Each contributes all three diagrams to the two diagram-level ICCs.
    draws = np.random.default_rng(SEED).integers(0, len(x), size=(REPS, len(x)))
    boot = diagram.reshape(30, 3, 2)[draws].reshape(REPS, 90, 2)
    limits = np.percentile(np.stack([icc(sample) for sample in boot]), [2.5, 97.5], axis=0)
    assert np.isfinite(limits).all()
    save([dict(icc=name, lower=limits[0, i], upper=limits[1, i],
               resampling_unit="scenario", n_clusters=30, reps=REPS, seed=SEED)
          for i, name in enumerate(["absolute", "consistency"])], "review_intervals")
    means = x.mean(axis=(0, 1))
    ci = np.percentile(item_sums[draws].sum(axis=1) / 90, [2.5, 97.5], axis=0)
    save([dict(reviewer=r+1, criterion=c, mean=means[r, i], lower=ci[0, r, i],
               upper=ci[1, r, i], n_clusters=30, reps=REPS, seed=SEED)
          for r in range(2) for i, c in enumerate(ITEMS)], "review_criterion_intervals")

    # Compare views within scenarios and complexity levels across scenarios.
    # Check the latter again within each of the ten shared application domains.
    diagnostics = []
    for j, record in enumerate(records):
        alpha = (12 / 11) * (1 - record[ITEMS].var().sum() / diagram[:, j].var(ddof=1))
        common = dict(reviewer=j+1, alpha=alpha,
                      kappa=kappa(record.assigned, record.perceived, LEVELS),
                      unique_profiles=len(record[ITEMS].drop_duplicates()),
                      most_repetitions=record.groupby(ITEMS).size().max())
        views = diagram[:, j].reshape(30, 3)
        diagnostics.append(dict(**common, factor="view", unit="scenario",
                                **friedman3(views)))
        by_level = meta.assign(total=totals[:, j]).pivot(
            index="benchmark_domain", columns="assigned", values="total")[LEVELS]
        h, p = stats.kruskal(*by_level.to_numpy().T)
        n, k = by_level.size, len(LEVELS)
        diagnostics.append(dict(**common, factor="assigned", unit="scenario",
                                test="Kruskal-Wallis", n=n, H=h, p=p,
                                p_method="chi-square approximation", p_asymptotic=p,
                                eta_squared_H=(h - k + 1) / (n - k)))
        diagnostics.append(dict(**common, factor="assigned", unit="domain",
                                **friedman3(by_level)))
    save(diagnostics, "review_diagnostics")
    print("Verified 90 diagram pairs and 30 matched scenarios. Rebuilt reviewer statistics.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("bundle", nargs="?", type=Path, default=Path(__file__).resolve().parent)
    run(parser.parse_args().bundle)
