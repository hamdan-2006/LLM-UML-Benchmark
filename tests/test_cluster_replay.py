"""Independent tiny examples for the offline permutation tests."""
from itertools import permutations, product

import numpy as np
import pandas as pd
import pytest
from scipy.stats import friedmanchisquare

from replication.cluster_tests import omnibus, paired


def test_joint_permutation_on_two_scenarios():
    x = np.array([[1, 1, 2], [3, 2, 1], [1, 3, 2], [3, 3, 1]])
    df = pd.DataFrame(x, index=pd.Index([1, 1, 2, 2], name="scenario"))
    check = omnibus(df, "scenario")
    actual = friedmanchisquare(*x.T).statistic
    stats = []
    for a, b in product(permutations(range(3)), repeat=2):
        shuffled = np.vstack((x[:2, a], x[2:, b]))
        stats.append(friedmanchisquare(*shuffled.T).statistic)
    assert check["chi2"] == pytest.approx(actual)
    assert check["p_exact"] == pytest.approx(np.mean(np.array(stats) >= actual - 1e-12))


def test_block_swap_cancellation_and_ties():
    idx = pd.Index([1, 1, 2, 2, 3, 3], name="scenario")
    diffs = pd.Series([1., -1., 2., 0., 3., 3.], index=idx)
    check = paired(diffs, "scenario")
    assert check["p_exact"] == .5
    assert paired(diffs * 0, "scenario")["p_exact"] == 1
    assert omnibus(pd.DataFrame(np.ones((6, 3)), index=idx), "scenario")["p_exact"] == 1
