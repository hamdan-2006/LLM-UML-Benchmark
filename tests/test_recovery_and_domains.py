"""The replay treats JSON parsing and reviewer grouping as separate choices."""
from pathlib import Path
import sys

import pytest

from replication.review_stats import domain_pratt, exact_pratt

# The archive also runs standalone, with its own sibling model_stats module.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "replication"))
try:
    from replication.sensitivity import strict_format
finally:
    sys.path.pop(0)


@pytest.mark.parametrize("k", [4, 5])
def test_recovery_preserves_content_and_divisor(k):
    assert strict_format(.8, 1., False, k) == pytest.approx(.8 - 1 / k)
    assert strict_format(.7, 2 / 3, True, k) == .7
    assert strict_format(.7, 2 / 3, False, k) == pytest.approx(.7 - 2 / (3 * k))


def test_ordered_scenario_ranks_with_domain_flips():
    d = [0, 1, -1, 3, 5, 6]
    assert domain_pratt(d, list(range(6)))["domain_p"] == exact_pratt(d)["p"]
    # The first domain cancels. All assignments have the same absolute sum.
    assert domain_pratt(d, [1, 1, 1, 2, 2, 2])["domain_p"] == 1
    result = domain_pratt([1, 2, 3, 4], [1, 2, 1, 2])
    assert result["domain_extreme"] == 2 and result["domain_assignments"] == 4
    assert result["domain_p"] == .5


def test_ties_keep_all_domain_assignments():
    result = domain_pratt([0] * 30, list(range(10)) * 3)
    assert result["domain_p"] == 1 and result["domain_extreme"] == 1024
