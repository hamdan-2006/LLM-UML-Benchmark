"""Small synthetic fixtures for offline scoring and matched comparisons."""

import json
from pathlib import Path

import pandas as pd
import pytest

from evaluation.task1.metrics import req_score
from scripts.analyze_experiments import (
    MODEL_ORDER,
    SCENARIO_METRICS,
    holm_adjust,
    paired_tests,
    scenario_means,
)
from scripts.replay_task1 import corrected_key


def test_threshold_is_inclusive_and_many_to_many():
    config = json.loads(
        (Path(__file__).resolve().parents[1] / "config/evaluation_v1.json").read_text()
    )
    assert config["requirement_threshold"] == 0.70
    target = "abcdefghij"
    # Seven of ten characters match. Two predictions can share one reference.
    assert req_score([target, "abcdefgxyz"], [target])["f1"] == 1
    assert req_score([target], [target, "abcdefgxyz"])["f1"] == 1
    assert req_score(["abcdefwxyz"], [target])["f1"] == 0
    assert req_score([], [])["f1"] == 1
    assert req_score([], [target])["f1"] == 0


def test_return_requires_evidence_and_preserves_input():
    source = 'actor "Reader" as R\nparticipant "Desk" as D\nR -> D: ask()\nD --> R: reply()\n'
    base = {"diagram_type": "Sequence", "messages": [{"sequence": 1}]}
    change = dict(sequence=2, sender="Desk", receiver="Reader", message="reply()", type="return")
    result = corrected_key(base, change, source)
    assert result["messages"][-1] == change and len(base["messages"]) == 1
    with pytest.raises(ValueError):
        corrected_key(result, change, source)
    with pytest.raises(ValueError):
        corrected_key(base, dict(change, sender="Reader"), source)


def make_examples():
    metadata = pd.DataFrame(
        {
            "diagram_id": ["a", "b", "c"],
            "common_case_id": ["case"] * 3,
            "diagram_type": ["Class", "Sequence", "UseCase"],
            "complexity": ["Low"] * 3,
            "domain": ["Example"] * 3,
        }
    )
    data = pd.concat([metadata.assign(model=m) for m in MODEL_ORDER], ignore_index=True)
    for metric in SCENARIO_METRICS:
        data[metric] = [0.1, 0.2, 0.6] * 3
    return data, metadata


def test_scenario_aggregation_by_index():
    data, metadata = make_examples()
    scores = scenario_means(data.iloc[::-1].drop(columns=["common_case_id"]), metadata)
    assert len(scores) == 3
    assert scores.uml_understanding_score.tolist() == pytest.approx([0.3] * 3)


@pytest.mark.parametrize("problem", ["duplicate", "unpaired", "mislabel", "score", "missing"])
def test_incomplete_or_invalid_blocks_fail(problem):
    data, metadata = make_examples()
    if problem == "duplicate":
        data = pd.concat([data, data.iloc[:1]])
    elif problem == "unpaired":
        data = data.iloc[1:]
    elif problem == "mislabel":
        data.loc[0, "diagram_type"] = "Sequence"
    elif problem == "score":
        data.loc[0, "functional_understanding"] = float("nan")
    else:
        data = data[data.diagram_id != "c"]
    with pytest.raises(ValueError):
        scenario_means(data, metadata)


def test_tied_comparisons_and_holm():
    data, _ = make_examples()
    omnibus, pairs = paired_tests(data, "uml_understanding_score", "All diagrams")
    assert omnibus["friedman_p"] == 1
    assert all(pair["p_holm"] == 1 for pair in pairs)
    assert holm_adjust([0.03, 0.01, 0.04]) == pytest.approx([0.06, 0.03, 0.06])
