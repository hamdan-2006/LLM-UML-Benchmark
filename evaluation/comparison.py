from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Generic, Iterable, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class ComparisonResult(Generic[T]):
    tp: int
    fp: int
    fn: int
    precision: float
    recall: float
    f1: float
    matched: tuple[T, ...]
    false_positives: tuple[T, ...]
    false_negatives: tuple[T, ...]

    def to_dict(self) -> dict:
        return {
            "tp": self.tp,
            "fp": self.fp,
            "fn": self.fn,
            "precision": self.precision,
            "recall": self.recall,
            "f1": self.f1,
            "matched": [repr(x) for x in self.matched],
            "false_positives": [repr(x) for x in self.false_positives],
            "false_negatives": [repr(x) for x in self.false_negatives],
        }


def compare_multisets(
    predicted: Iterable[T],
    expected: Iterable[T],
) -> ComparisonResult[T]:
    p = Counter(predicted)
    g = Counter(expected)

    matched: list[T] = []
    false_positives: list[T] = []
    false_negatives: list[T] = []

    for item in sorted(set(p) | set(g), key=repr):
        common = min(p[item], g[item])
        matched.extend([item] * common)
        if p[item] > common:
            false_positives.extend([item] * (p[item] - common))
        if g[item] > common:
            false_negatives.extend([item] * (g[item] - common))

    tp = len(matched)
    fp = len(false_positives)
    fn = len(false_negatives)
    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 1.0
    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall
        else 0.0
    )

    return ComparisonResult(
        tp=tp,
        fp=fp,
        fn=fn,
        precision=precision,
        recall=recall,
        f1=f1,
        matched=tuple(matched),
        false_positives=tuple(false_positives),
        false_negatives=tuple(false_negatives),
    )
