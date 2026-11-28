from itertools import product

import pytest

from contexts.editing.domain.edit_job_state_machine import EditJobStatus, require_transition
from contexts.editing.domain.errors import InvalidEditJobTransitionError

pytestmark = pytest.mark.geo

EXPECTED_TRANSITIONS = {
    ("DRAFT", "READY"),
    ("DRAFT", "REJECTED"),
    ("READY", "APPLIED"),
    ("READY", "REJECTED"),
    ("APPLIED", "REVERTED"),
}


@pytest.mark.parametrize(("current", "target"), list(product(EditJobStatus, repeat=2)))
def test_editing_lifecycle_graph(current: EditJobStatus, target: EditJobStatus) -> None:
    if (current.value, target.value) in EXPECTED_TRANSITIONS:
        require_transition(current, target)
    else:
        with pytest.raises(InvalidEditJobTransitionError):
            require_transition(current, target)
