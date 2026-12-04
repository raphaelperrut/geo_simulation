"""Immutable steps and limits for the GEO-0703 mask editor."""

from dataclasses import asdict, dataclass, field
from typing import Literal

from contexts.editing.domain.errors import EditingError
from contexts.editing.domain.geo_0701_selecao_e_mascara import (
    BrushStroke,
    PolygonSelection,
    RectangleSelection,
)

MAX_SMOOTH_RADIUS = 32
MAX_PLAN_STEPS = 256

Selection = RectangleSelection | PolygonSelection | BrushStroke


class MaskOperationError(EditingError):
    """A mask operation invariant was violated."""


class MaskGridMismatchError(MaskOperationError):
    """The masks have different dimensions."""


class InvalidSmoothRadiusError(MaskOperationError):
    """The smoothing radius is outside the allowed integer range."""


class EditPlanTooLargeError(MaskOperationError):
    """The plan exceeds the maximum number of steps."""


class InvalidMaskStepError(MaskOperationError):
    """The plan, step or operand has an unsupported type."""


def validate_smooth_radius(radius: int) -> None:
    if type(radius) is not int or not 1 <= radius <= MAX_SMOOTH_RADIUS:
        raise InvalidSmoothRadiusError(
            f"smoothing radius must be an integer in 1..{MAX_SMOOTH_RADIUS}"
        )


@dataclass(frozen=True, slots=True)
class AddSelection:
    selection: Selection
    operation: Literal["add_selection"] = field(default="add_selection", init=False)


@dataclass(frozen=True, slots=True)
class RemoveSelection:
    selection: Selection
    operation: Literal["remove_selection"] = field(default="remove_selection", init=False)


@dataclass(frozen=True, slots=True)
class Smooth:
    radius: int
    operation: Literal["smooth"] = field(default="smooth", init=False)

    def __post_init__(self) -> None:
        validate_smooth_radius(self.radius)


@dataclass(frozen=True, slots=True)
class Invert:
    operation: Literal["invert"] = field(default="invert", init=False)


@dataclass(frozen=True, slots=True)
class Clear:
    operation: Literal["clear"] = field(default="clear", init=False)


MaskStep = AddSelection | RemoveSelection | Smooth | Invert | Clear


@dataclass(frozen=True, slots=True, init=False)
class EditPlan:
    """Ordered steps, validated before taking an immutable snapshot."""

    steps: tuple[MaskStep, ...]

    def __init__(self, steps: tuple[MaskStep, ...] | list[MaskStep]) -> None:
        if type(steps) not in (tuple, list):
            raise InvalidMaskStepError("plan steps must be a list or tuple")
        if len(steps) > MAX_PLAN_STEPS:
            raise EditPlanTooLargeError(f"plan must contain at most {MAX_PLAN_STEPS} steps")
        for step in steps:
            if isinstance(step, (AddSelection, RemoveSelection)):
                if type(step) not in (AddSelection, RemoveSelection):
                    raise InvalidMaskStepError("unsupported mask step")
                if type(step.selection) not in (RectangleSelection, PolygonSelection, BrushStroke):
                    raise InvalidMaskStepError("unsupported selection type")
            elif type(step) not in (Smooth, Invert, Clear):
                raise InvalidMaskStepError("unsupported mask step")
        object.__setattr__(self, "steps", tuple(steps))

    def to_list(self) -> list[dict[str, object]]:
        """Return JSON-serializable steps in execution order.

        The selection fields identify the GEO-0701 shape: corners for a
        rectangle, vertices for a polygon, and points and radius_px for a brush.
        """
        return [asdict(step) for step in self.steps]
