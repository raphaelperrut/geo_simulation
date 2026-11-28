from dataclasses import FrozenInstanceError
from typing import cast

import pytest

from contexts.editing.domain.edit_operation import EditOperation, EditOperationKind
from contexts.editing.domain.errors import InvalidEditOperationError

pytestmark = pytest.mark.geo


@pytest.mark.parametrize("kind", list(EditOperationKind))
def test_edit_operation_is_an_immutable_value(kind: EditOperationKind) -> None:
    operation = EditOperation(kind)

    assert operation == EditOperation(kind)
    with pytest.raises(FrozenInstanceError):
        operation.kind = EditOperationKind.REFINE  # type: ignore[misc]


@pytest.mark.parametrize("kind", ["ADD", "ANALYZE", "SEGMENT", "VECTORIZE", "UNKNOWN"])
def test_edit_operation_requires_an_editing_enum_member(kind: str) -> None:
    with pytest.raises(InvalidEditOperationError):
        EditOperation(cast(EditOperationKind, kind))
