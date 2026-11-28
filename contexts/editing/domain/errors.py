"""Domain errors owned by Editing."""


class EditingError(ValueError):
    """An Editing invariant was violated."""


class InvalidEditOperationError(EditingError):
    """The operation is outside Editing's vocabulary."""


class InvalidEditJobError(EditingError):
    """The job identity, session reference, scope or operation is invalid."""


class InvalidEditJobTransitionError(EditingError):
    """The requested transition is outside the Editing lifecycle."""


class EditJobVersionConflictError(EditingError):
    """The caller's expected version differs from the current job version."""

    def __init__(self, expected_version: int, current_version: int) -> None:
        self.expected_version = expected_version
        self.current_version = current_version
        super().__init__(f"expected EditJob version {expected_version}, found {current_version}")
