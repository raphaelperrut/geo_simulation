"""GEO-0901: parse the server-built preview payload into an immutable request.

``workers/`` is the composition root and may import contexts (the one-context-imports-another
rule applies inside contexts only). Pure function, no I/O.

Identifier rule (``cache_tenant``, ``source_id``): same as the GEO-0701 AOI cache,
``[A-Za-z0-9][A-Za-z0-9._-]{0,127}`` with no ``..``, so a parsed request is always accepted by
the cache. Error messages are constant and never echo the payload.
"""

import re
from dataclasses import dataclass
from math import isfinite
from uuid import UUID

from contexts.editing.application.geo_0901_plano_de_edicao_json import (
    InvalidEditPlanPayloadError,
    parse_edit_plan,
)
from contexts.editing.domain.geo_0703_operacoes_de_mascara import EditPlan

MIN_ZOOM = 0
MAX_ZOOM = 22
_SAFE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")
_KEYS = frozenset({"cache_tenant", "project_id", "source_id", "bbox", "zoom", "edit_plan"})


@dataclass(frozen=True, slots=True)
class PreviewRequest:
    cache_tenant: str
    project_id: str
    source_id: str
    bbox: tuple[float, float, float, float]
    zoom: int
    edit_plan: EditPlan


def _bad(message: str) -> InvalidEditPlanPayloadError:
    return InvalidEditPlanPayloadError(message)


def _safe_id(value: object, message: str) -> str:
    if type(value) is not str or _SAFE_ID.fullmatch(value) is None or ".." in value:
        raise _bad(message)
    return value


def _project_id(value: object) -> str:
    if type(value) is not str:
        raise _bad("project_id must be a canonical UUID")
    try:
        canonical: str | None = str(UUID(value))
    except ValueError:
        canonical = None
    if canonical is None or canonical != value:
        raise _bad("project_id must be a canonical UUID")
    return value


def _bbox(value: object) -> tuple[float, float, float, float]:
    if type(value) is not list or len(value) != 4:
        raise _bad("bbox must be a list of 4 numbers")
    if any(type(item) not in (int, float) for item in value):
        raise _bad("bbox must be a list of 4 numbers")
    west, south, east, north = (float(item) for item in value)
    if not all(isfinite(item) for item in (west, south, east, north)):
        raise _bad("bbox values must be finite")
    if not (west < east and south < north):
        raise _bad("bbox must have west < east and south < north")
    return (west, south, east, north)


def parse_preview_payload(payload: object) -> PreviewRequest:
    """Validate the exact payload shape and build a ``PreviewRequest``."""
    if type(payload) is not dict:
        raise _bad("preview payload must be an object")
    if not all(type(key) is str for key in payload) or set(payload) != _KEYS:
        raise _bad("preview payload has missing or unexpected keys")
    zoom = payload["zoom"]
    if type(zoom) is not int or not MIN_ZOOM <= zoom <= MAX_ZOOM:
        raise _bad("zoom must be an integer in 0..22")
    return PreviewRequest(
        cache_tenant=_safe_id(payload["cache_tenant"], "cache_tenant is not a safe identifier"),
        project_id=_project_id(payload["project_id"]),
        source_id=_safe_id(payload["source_id"], "source_id is not a safe identifier"),
        bbox=_bbox(payload["bbox"]),
        zoom=zoom,
        edit_plan=parse_edit_plan(payload["edit_plan"]),
    )
