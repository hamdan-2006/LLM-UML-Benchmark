from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from evaluation.comparators.semantic import DiagramComparison


@dataclass(frozen=True)
class UuafAssessment:
    structural_understanding: float
    relationship_understanding: float
    behavioral_understanding: Optional[float]
    functional_understanding: float
    representation_quality: float
    uml_understanding_score: float

    def to_dict(self) -> dict:
        return {
            "structural_understanding": self.structural_understanding,
            "relationship_understanding": self.relationship_understanding,
            "behavioral_understanding": self.behavioral_understanding,
            "functional_understanding": self.functional_understanding,
            "representation_quality": self.representation_quality,
            "uml_understanding_score": self.uml_understanding_score,
        }


def _mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def aggregate_uuaf(
    comparison: DiagramComparison,
    *,
    json_valid: bool,
    schema_valid: bool,
    required_field_completeness: float,
) -> UuafAssessment:
    c = comparison.concept_results

    if comparison.diagram_type == "UseCase":
        structural = _mean(
            [c["actors"].f1, c["use_cases"].f1]
        )
        relationship = _mean(
            [
                c["associations"].f1,
                c["include_relationships"].f1,
                c["extend_relationships"].f1,
                c["generalizations"].f1,
            ]
        )
        behavioral = None
        functional = c["functional_requirements"].f1

    elif comparison.diagram_type == "Class":
        structural = _mean(
            [
                c["classes"].f1,
                c["attributes"].f1,
                c["operations"].f1,
            ]
        )
        relationship = _mean(
            [
                c["relationships_exact"].f1,
                c["relationship_types"].f1,
                c["multiplicities"].f1,
            ]
        )
        behavioral = None
        functional = c["functional_requirements"].f1

    elif comparison.diagram_type == "Sequence":
        structural = _mean(
            [c["participants"].f1, c["messages"].f1]
        )
        relationship = _mean(
            [c["messages"].f1, c["message_types"].f1]
        )
        behavioral = _mean(
            [c["message_order"].f1, c["combined_fragments"].f1]
        )
        functional = c["functional_requirements"].f1

    else:
        raise ValueError(comparison.diagram_type)

    representation = _mean(
        [
            1.0 if json_valid else 0.0,
            1.0 if schema_valid else 0.0,
            max(0.0, min(1.0, required_field_completeness)),
        ]
    )

    components = [
        structural,
        relationship,
        functional,
        representation,
    ]
    if behavioral is not None:
        components.append(behavioral)

    return UuafAssessment(
        structural_understanding=structural,
        relationship_understanding=relationship,
        behavioral_understanding=behavioral,
        functional_understanding=functional,
        representation_quality=representation,
        uml_understanding_score=_mean(components),
    )
