from dataclasses import FrozenInstanceError
from typing import Any

import pytest

from contexts.ai.application.geo_1002_matriz_operacao_backend import (
    OPERATION_BACKEND_MATRIX,
    BackendAvailability,
    UnknownEditType,
    backend_candidates_for,
)

pytestmark = pytest.mark.ai_conformance

EXPECTED_FAMILIES = {
    "remove": ("LaMa",),
    "add": ("Qwen", "PowerPaint"),
    "replace": ("Qwen", "PowerPaint"),
    "path": ("SDXL+ControlNet",),
    "refine": ("LaMa", "Qwen"),
    "land-use": ("Qwen", "Text2Earth"),
}


@pytest.mark.parametrize(("edit_type", "families"), EXPECTED_FAMILIES.items())
def test_candidates_follow_exact_preference_order(
    edit_type: str, families: tuple[str, ...]
) -> None:
    assert tuple(candidate.family for candidate in backend_candidates_for(edit_type)) == families


def test_each_family_has_an_explicit_state_and_no_candidate_is_executable() -> None:
    assert OPERATION_BACKEND_MATRIX.keys() == EXPECTED_FAMILIES.keys()
    candidates = {
        candidate
        for edit_type in EXPECTED_FAMILIES
        for candidate in backend_candidates_for(edit_type)
    }
    assert len(candidates) == 5
    available = [
        candidate
        for candidate in candidates
        if candidate.availability is BackendAvailability.DISPONIVEL
    ]
    unavailable = [
        candidate
        for candidate in candidates
        if candidate.availability is BackendAvailability.NAO_DISPONIVEL
    ]
    assert {candidate.family for candidate in unavailable} == {
        "LaMa",
        "PowerPaint",
        "SDXL+ControlNet",
        "Text2Earth",
    }
    assert all(not candidate.executable for candidate in unavailable)
    assert all(candidate.execution_eligible is False for candidate in unavailable)
    assert all(candidate.model_id is None for candidate in unavailable)
    assert len(available) == 1
    (qwen,) = available
    assert qwen.family == "Qwen"
    assert qwen.model_id == "Qwen/Qwen-Image-Edit-2511"
    assert qwen.capability_maturity == "EXPERIMENTAL"
    assert qwen.checkpoint_pin_status == "PENDING_CHECKPOINT_PIN"
    assert qwen.execution_eligible is False
    assert qwen.executable is False


def test_unknown_edit_type_is_refused() -> None:
    with pytest.raises(UnknownEditType, match="image.edit.v1"):
        backend_candidates_for("image.edit.v1")


def test_matrix_and_candidates_are_immutable_and_return_is_defensive() -> None:
    matrix: Any = OPERATION_BACKEND_MATRIX
    row = matrix["add"]
    returned = backend_candidates_for("add")
    candidate: Any = returned[0]

    with pytest.raises(TypeError):
        matrix["add"] = ()
    with pytest.raises(TypeError):
        row[0] = row[1]
    with pytest.raises(FrozenInstanceError):
        candidate.availability = BackendAvailability.NAO_DISPONIVEL

    returned.reverse()
    returned.pop()
    assert matrix["add"] is row
    assert backend_candidates_for("add") == list(row)
    assert row[0].availability is BackendAvailability.DISPONIVEL


@pytest.mark.parametrize("edit_type", EXPECTED_FAMILIES)
def test_candidate_order_and_states_are_deterministic(edit_type: str) -> None:
    expected = backend_candidates_for(edit_type)
    for _ in range(10):
        assert backend_candidates_for(edit_type) == expected
