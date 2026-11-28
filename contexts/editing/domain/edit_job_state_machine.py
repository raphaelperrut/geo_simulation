"""Acceptance and reversal transitions owned by Editing."""

from enum import StrEnum

from contexts.editing.domain.errors import InvalidEditJobTransitionError


class EditJobStatus(StrEnum):
    DRAFT = "DRAFT"
    READY = "READY"
    APPLIED = "APPLIED"
    REVERTED = "REVERTED"
    REJECTED = "REJECTED"


_TRANSITIONS: dict[EditJobStatus, frozenset[EditJobStatus]] = {
    EditJobStatus.DRAFT: frozenset({EditJobStatus.READY, EditJobStatus.REJECTED}),
    EditJobStatus.READY: frozenset({EditJobStatus.APPLIED, EditJobStatus.REJECTED}),
    EditJobStatus.APPLIED: frozenset({EditJobStatus.REVERTED}),
    EditJobStatus.REVERTED: frozenset(),
    EditJobStatus.REJECTED: frozenset(),
}


def require_transition(current: EditJobStatus, target: EditJobStatus) -> None:
    if not isinstance(target, EditJobStatus) or target not in _TRANSITIONS[current]:
        raise InvalidEditJobTransitionError(f"EditJob transition {current} -> {target} is invalid")
