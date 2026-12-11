"""Ordered backend eligibility for the edit matrix vocabulary (GEO-1002)."""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType

from contexts.ai.application.geo_1001_implementar_editrouter import INITIAL_BACKEND_MODEL_ID


class BackendAvailability(StrEnum):
    DISPONIVEL = "DISPONIVEL"
    NAO_DISPONIVEL = "NAO_DISPONIVEL"


@dataclass(frozen=True, slots=True)
class BackendCandidate:
    family: str
    availability: BackendAvailability
    execution_eligible: bool
    model_id: str | None = None
    capability_maturity: str | None = None
    checkpoint_pin_status: str | None = None

    @property
    def executable(self) -> bool:
        return self.availability is BackendAvailability.DISPONIVEL and self.execution_eligible


class UnknownEditType(ValueError):
    """The edit type is outside the matrix vocabulary."""


_QWEN = BackendCandidate(
    "Qwen",
    BackendAvailability.DISPONIVEL,
    execution_eligible=False,
    model_id=INITIAL_BACKEND_MODEL_ID,
    capability_maturity="EXPERIMENTAL",
    checkpoint_pin_status="PENDING_CHECKPOINT_PIN",
)
_LAMA = BackendCandidate("LaMa", BackendAvailability.NAO_DISPONIVEL, execution_eligible=False)
_POWERPAINT = BackendCandidate(
    "PowerPaint", BackendAvailability.NAO_DISPONIVEL, execution_eligible=False
)
_SDXL_CONTROLNET = BackendCandidate(
    "SDXL+ControlNet", BackendAvailability.NAO_DISPONIVEL, execution_eligible=False
)
_TEXT2EARTH = BackendCandidate(
    "Text2Earth", BackendAvailability.NAO_DISPONIVEL, execution_eligible=False
)

OPERATION_BACKEND_MATRIX: Mapping[str, tuple[BackendCandidate, ...]] = MappingProxyType(
    {
        "remove": (_LAMA,),
        "add": (_QWEN, _POWERPAINT),
        "replace": (_QWEN, _POWERPAINT),
        "path": (_SDXL_CONTROLNET,),
        "refine": (_LAMA, _QWEN),
        "land-use": (_QWEN, _TEXT2EARTH),
    }
)


def backend_candidates_for(edit_type: str) -> list[BackendCandidate]:
    """Return a fresh list of immutable candidates in preference order."""
    try:
        return list(OPERATION_BACKEND_MATRIX[edit_type])
    except KeyError as exc:
        raise UnknownEditType(edit_type) from exc
