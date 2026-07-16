from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from evaluation.comparison import ComparisonResult, compare_multisets
from evaluation.parser.models import (
    ClassModel,
    SequenceModel,
    UseCaseModel,
)


@dataclass(frozen=True)
class DiagramComparison:
    diagram_type: str
    concept_results: dict[str, ComparisonResult[Any]]

    def to_dict(self) -> dict:
        return {
            "diagram_type": self.diagram_type,
            "concept_results": {
                name: result.to_dict()
                for name, result in self.concept_results.items()
            },
        }


def compare_usecase(
    predicted: UseCaseModel,
    expected: UseCaseModel,
) -> DiagramComparison:
    return DiagramComparison(
        diagram_type="UseCase",
        concept_results={
            "actors": compare_multisets(
                predicted.actors,
                expected.actors,
            ),
            "use_cases": compare_multisets(
                predicted.use_cases,
                expected.use_cases,
            ),
            "associations": compare_multisets(
                predicted.associations,
                expected.associations,
            ),
            "include_relationships": compare_multisets(
                predicted.include_relationships,
                expected.include_relationships,
            ),
            "extend_relationships": compare_multisets(
                predicted.extend_relationships,
                expected.extend_relationships,
            ),
            "generalizations": compare_multisets(
                predicted.generalizations,
                expected.generalizations,
            ),
            "functional_requirements": compare_multisets(
                predicted.functional_requirements,
                expected.functional_requirements,
            ),
        },
    )


def compare_class(
    predicted: ClassModel,
    expected: ClassModel,
) -> DiagramComparison:
    pred_class_names = [value.name for value in predicted.classes]
    gold_class_names = [value.name for value in expected.classes]

    pred_attributes = [
        (value.name, attribute)
        for value in predicted.classes
        for attribute in value.attributes
    ]
    gold_attributes = [
        (value.name, attribute)
        for value in expected.classes
        for attribute in value.attributes
    ]

    pred_operations = [
        (value.name, operation)
        for value in predicted.classes
        for operation in value.operations
    ]
    gold_operations = [
        (value.name, operation)
        for value in expected.classes
        for operation in value.operations
    ]

    pred_relationship_core = [
        (
            value.source,
            value.target,
            value.relationship_type,
        )
        for value in predicted.relationships
    ]
    gold_relationship_core = [
        (
            value.source,
            value.target,
            value.relationship_type,
        )
        for value in expected.relationships
    ]

    pred_multiplicity = [
        (
            value.source,
            value.target,
            value.source_multiplicity,
            value.target_multiplicity,
        )
        for value in predicted.relationships
    ]
    gold_multiplicity = [
        (
            value.source,
            value.target,
            value.source_multiplicity,
            value.target_multiplicity,
        )
        for value in expected.relationships
    ]

    return DiagramComparison(
        diagram_type="Class",
        concept_results={
            "classes": compare_multisets(
                pred_class_names,
                gold_class_names,
            ),
            "attributes": compare_multisets(
                pred_attributes,
                gold_attributes,
            ),
            "operations": compare_multisets(
                pred_operations,
                gold_operations,
            ),
            "relationships_exact": compare_multisets(
                predicted.relationships,
                expected.relationships,
            ),
            "relationship_types": compare_multisets(
                pred_relationship_core,
                gold_relationship_core,
            ),
            "multiplicities": compare_multisets(
                pred_multiplicity,
                gold_multiplicity,
            ),
            "functional_requirements": compare_multisets(
                predicted.functional_requirements,
                expected.functional_requirements,
            ),
        },
    )


def compare_sequence(
    predicted: SequenceModel,
    expected: SequenceModel,
) -> DiagramComparison:
    pred_message_core = [
        (value.sender, value.receiver, value.name)
        for value in predicted.messages
    ]
    gold_message_core = [
        (value.sender, value.receiver, value.name)
        for value in expected.messages
    ]

    pred_message_type = [
        (
            value.sender,
            value.receiver,
            value.name,
            value.message_type,
        )
        for value in predicted.messages
    ]
    gold_message_type = [
        (
            value.sender,
            value.receiver,
            value.name,
            value.message_type,
        )
        for value in expected.messages
    ]

    pred_order = [
        (
            value.sequence,
            value.sender,
            value.receiver,
            value.name,
        )
        for value in predicted.messages
    ]
    gold_order = [
        (
            value.sequence,
            value.sender,
            value.receiver,
            value.name,
        )
        for value in expected.messages
    ]

    return DiagramComparison(
        diagram_type="Sequence",
        concept_results={
            "participants": compare_multisets(
                predicted.participants,
                expected.participants,
            ),
            "messages": compare_multisets(
                pred_message_core,
                gold_message_core,
            ),
            "message_types": compare_multisets(
                pred_message_type,
                gold_message_type,
            ),
            "message_order": compare_multisets(
                pred_order,
                gold_order,
            ),
            "combined_fragments": compare_multisets(
                predicted.combined_fragments,
                expected.combined_fragments,
            ),
            "functional_requirements": compare_multisets(
                predicted.functional_requirements,
                expected.functional_requirements,
            ),
        },
    )


def compare_by_type(diagram_type: str, predicted, expected) -> DiagramComparison:
    if diagram_type == "UseCase":
        return compare_usecase(predicted, expected)
    if diagram_type == "Class":
        return compare_class(predicted, expected)
    if diagram_type == "Sequence":
        return compare_sequence(predicted, expected)
    raise ValueError(f"Unsupported diagram type: {diagram_type}")
