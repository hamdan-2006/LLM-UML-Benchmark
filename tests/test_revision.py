"""Regression checks for conditional model contrasts in both replay paths."""
from pathlib import Path

import pytest

from scripts.model_stats import signed_rank


def test_two_replays_use_same_model_contrast():
    root = Path(__file__).resolve().parents[1]
    assert (root / "scripts/model_stats.py").read_bytes() == (root / "replication/model_stats.py").read_bytes()


@pytest.mark.parametrize("x,w,p,n", [
    ([0, 0, 0], 0, 1, 0),
    ([0, 1, 0], 0, 1, 1),
    ([0, 1, 1, 2], 0, .25, 3),
    ([1, -1, 2], 1.5, .75, 3),
    ([-1, 2, 3, 4, 5, 6, 7, 8, 9], 1, .0078125, 9),
    ([1] * 12, 0, 2 / 4096, 12),
])
def test_conditional_signs(x, w, p, n):
    assert signed_rank(x) == (w, p, n, "exact_signs" if n else "all_tied")


def test_large_sample_and_invalid_values():
    assert signed_rank([1] * 13)[-1] == "asymptotic"
    with pytest.raises(ValueError):
        signed_rank([float("nan")])
