"""Immutable Editing intent."""

from dataclasses import dataclass
from enum import StrEnum

from contexts.editing.domain.errors import InvalidEditOperationError


class EditOperationKind(StrEnum):
    ADD = "ADD"
    REMOVE = "REMOVE"
    REPLACE = "REPLACE"
    RESHAPE = "RESHAPE"
    REFINE = "REFINE"


@dataclass(frozen=True, slots=True)
class EditOperation:
    kind: EditOperationKind

    def __post_init__(self) -> None:
        if not isinstance(self.kind, EditOperationKind):
            raise InvalidEditOperationError("kind must be an EditOperationKind")
