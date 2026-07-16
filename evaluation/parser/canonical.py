from __future__ import annotations

from typing import Any

from evaluation.normalization.rules import (
    normalize_declaration,
    normalize_multiplicity,
    normalize_requirement,
    normalize_text,
    normalize_unique,
)
from evaluation.parser.models import (
    ClassModel,
    ClassRelationship,
    CombinedFragment,
    ExtendRelationship,
    Generalization,
    IncludeRelationship,
    SequenceMessage,
    SequenceModel,
    UmlClass,
    UseCaseAssociation,
    UseCaseModel,
)


class ParseModelError(ValueError):
    pass


def _requirements(data: dict[str, Any]) -> frozenset[str]:
    values = []
    for item in data.get("functional_requirements", []):
        if isinstance(item, dict):
            values.append(item.get("requirement", ""))
        else:
            values.append(item)
    return normalize_unique(values, function=normalize_requirement)


def parse_usecase(data: dict[str, Any]) -> UseCaseModel:
    try:
        associations = frozenset(
            UseCaseAssociation(
                actor=normalize_text(item["actor"]),
                use_case=normalize_text(item["use_case"]),
            )
            for item in data.get("associations", [])
            if isinstance(item, dict)
        )
        includes = frozenset(
            IncludeRelationship(
                base=normalize_text(item["base"]),
                included=normalize_text(item["included"]),
            )
            for item in data.get("include_relationships", [])
            if isinstance(item, dict)
        )
        extends = frozenset(
            ExtendRelationship(
                extension=normalize_text(item["extension"]),
                base=normalize_text(item["base"]),
            )
            for item in data.get("extend_relationships", [])
            if isinstance(item, dict)
        )
        generalizations = frozenset(
            Generalization(
                specialized=normalize_text(item["specialized"]),
                general=normalize_text(item["general"]),
            )
            for item in data.get("generalizations", [])
            if isinstance(item, dict)
        )
        return UseCaseModel(
            diagram_id=normalize_text(data.get("diagram_id", "")),
            actors=normalize_unique(data.get("actors", [])),
            use_cases=normalize_unique(data.get("use_cases", [])),
            associations=associations,
            include_relationships=includes,
            extend_relationships=extends,
            generalizations=generalizations,
            functional_requirements=_requirements(data),
        )
    except (KeyError, TypeError, ValueError) as error:
        raise ParseModelError(f"Invalid use case model: {error}") from error


def parse_class(data: dict[str, Any]) -> ClassModel:
    try:
        classes = []
        for item in data.get("classes", []):
            if isinstance(item, str):
                classes.append(UmlClass(name=normalize_text(item)))
                continue
            if not isinstance(item, dict):
                continue
            classes.append(
                UmlClass(
                    name=normalize_text(item.get("name", "")),
                    attributes=normalize_unique(
                        item.get("attributes", []),
                        function=normalize_declaration,
                    ),
                    operations=normalize_unique(
                        item.get("operations", []),
                        function=normalize_declaration,
                    ),
                )
            )

        relationships = frozenset(
            ClassRelationship(
                source=normalize_text(item.get("source", "")),
                target=normalize_text(item.get("target", "")),
                relationship_type=normalize_text(item.get("type", "")),
                label=normalize_text(item.get("label", "")),
                source_multiplicity=normalize_multiplicity(
                    item.get("source_multiplicity", "")
                ),
                target_multiplicity=normalize_multiplicity(
                    item.get("target_multiplicity", "")
                ),
            )
            for item in data.get("relationships", [])
            if isinstance(item, dict)
        )

        return ClassModel(
            diagram_id=normalize_text(data.get("diagram_id", "")),
            classes=tuple(sorted(classes, key=lambda value: value.name)),
            relationships=relationships,
            functional_requirements=_requirements(data),
        )
    except (TypeError, ValueError) as error:
        raise ParseModelError(f"Invalid class model: {error}") from error


def parse_sequence(data: dict[str, Any]) -> SequenceModel:
    try:
        participants = tuple(
            normalize_text(
                item.get("name", "") if isinstance(item, dict) else item
            )
            for item in data.get("participants", [])
        )
        participants = tuple(value for value in participants if value)

        messages = []
        for position, item in enumerate(data.get("messages", []), start=1):
            if not isinstance(item, dict):
                continue
            messages.append(
                SequenceMessage(
                    sequence=int(item.get("sequence", position)),
                    sender=normalize_text(item.get("sender", "")),
                    receiver=normalize_text(item.get("receiver", "")),
                    name=normalize_text(item.get("message", "")),
                    message_type=normalize_text(item.get("type", "")),
                )
            )

        fragments = frozenset(
            CombinedFragment(
                fragment_type=normalize_text(item.get("type", "")),
                condition=normalize_text(item.get("condition", "")),
                else_condition=normalize_text(
                    item.get("else_condition", "")
                ),
            )
            for item in data.get("combined_fragments", [])
            if isinstance(item, dict)
        )

        return SequenceModel(
            diagram_id=normalize_text(data.get("diagram_id", "")),
            participants=participants,
            messages=tuple(sorted(messages, key=lambda value: value.sequence)),
            combined_fragments=fragments,
            functional_requirements=_requirements(data),
        )
    except (TypeError, ValueError) as error:
        raise ParseModelError(f"Invalid sequence model: {error}") from error


def parse_by_type(diagram_type: str, data: dict[str, Any]):
    if diagram_type == "UseCase":
        return parse_usecase(data)
    if diagram_type == "Class":
        return parse_class(data)
    if diagram_type == "Sequence":
        return parse_sequence(data)
    raise ParseModelError(f"Unsupported diagram type: {diagram_type}")
