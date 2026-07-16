from __future__ import annotations

from dataclasses import dataclass, field
from typing import FrozenSet, Tuple


@dataclass(frozen=True, order=True)
class UseCaseAssociation:
    actor: str
    use_case: str


@dataclass(frozen=True, order=True)
class IncludeRelationship:
    base: str
    included: str


@dataclass(frozen=True, order=True)
class ExtendRelationship:
    extension: str
    base: str


@dataclass(frozen=True, order=True)
class Generalization:
    specialized: str
    general: str


@dataclass(frozen=True)
class UseCaseModel:
    diagram_id: str
    actors: FrozenSet[str]
    use_cases: FrozenSet[str]
    associations: FrozenSet[UseCaseAssociation]
    include_relationships: FrozenSet[IncludeRelationship]
    extend_relationships: FrozenSet[ExtendRelationship]
    generalizations: FrozenSet[Generalization]
    functional_requirements: FrozenSet[str]


@dataclass(frozen=True, order=True)
class UmlClass:
    name: str
    attributes: FrozenSet[str] = field(default_factory=frozenset, compare=True)
    operations: FrozenSet[str] = field(default_factory=frozenset, compare=True)


@dataclass(frozen=True, order=True)
class ClassRelationship:
    source: str
    target: str
    relationship_type: str
    label: str
    source_multiplicity: str
    target_multiplicity: str


@dataclass(frozen=True)
class ClassModel:
    diagram_id: str
    classes: Tuple[UmlClass, ...]
    relationships: FrozenSet[ClassRelationship]
    functional_requirements: FrozenSet[str]


@dataclass(frozen=True, order=True)
class SequenceMessage:
    sequence: int
    sender: str
    receiver: str
    name: str
    message_type: str


@dataclass(frozen=True, order=True)
class CombinedFragment:
    fragment_type: str
    condition: str
    else_condition: str


@dataclass(frozen=True)
class SequenceModel:
    diagram_id: str
    participants: Tuple[str, ...]
    messages: Tuple[SequenceMessage, ...]
    combined_fragments: FrozenSet[CombinedFragment]
    functional_requirements: FrozenSet[str]
