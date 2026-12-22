"""Two-sided signed-rank tests for model contrasts on matched observations."""
from itertools import product
import numpy as np
from scipy.stats import rankdata, wilcoxon


def signed_rank(differences):
    """Return W, p, number of nonzero pairs and the method used.

    Ranking only nonzero differences implements the Wilcox convention.
    For up to 12 informative pairs, enumerate the equally likely sign
    assignments conditional on the tied absolute ranks. At most 4096
    assignments are needed. Larger samples retain the archived approximation.
    """
    x = np.asarray(differences, dtype=float).round(12)
    if x.ndim != 1 or x.size == 0 or not np.isfinite(x).all():
        raise ValueError("Expected a nonempty vector of finite paired differences")
    x = x[x != 0]
    n = len(x)
    if not n:
        return 0.0, 1.0, 0, "all_tied"
    if n <= 12:
        ranks = rankdata(abs(x), method="average")
        w = min(ranks[x > 0].sum(), ranks[x < 0].sum())
        distance = float(abs(np.sign(x) @ ranks))
        signs = np.array(list(product((-1, 1), repeat=n)), dtype=np.int8)
        p = float(np.mean(abs(signs @ ranks) >= distance))
        return float(w), p, n, "exact_signs"
    result = wilcoxon(x, zero_method="wilcox", correction=False,
                      alternative="two-sided", method="approx")
    return float(result.statistic), float(result.pvalue), n, "asymptotic"
