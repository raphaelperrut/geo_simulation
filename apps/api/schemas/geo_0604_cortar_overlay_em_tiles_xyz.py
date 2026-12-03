"""Public contract of the overlay tile endpoint (GEO-0604). Tiles are binary, not JSON DTOs."""

from typing import Any

from apps.api.schemas.geo_0201_configurar_fastapi import ProblemDetails

TILE_MEDIA_TYPE = "image/png"
# The 307 must not outlive its signed URL: never cacheable. Immutable caching belongs to the
# final storage object response; the ETag (sha256) is informational only here.
TILE_CACHE_CONTROL = "private, no-store"
TILE_URL_TTL_SECONDS = 60  # short-lived signed URL carried only by the 307 Location

_PROBLEM = {"application/problem+json": {"schema": ProblemDetails.model_json_schema()}}
_VALIDATORS = {
    "ETag": {
        "description": "sha256 of the PNG bytes, quoted (informational).",
        "schema": {"type": "string"},
    },
    "Cache-Control": {"description": "private, no-store.", "schema": {"type": "string"}},
}

TILE_RESPONSES: dict[int | str, dict[str, Any]] = {
    307: {
        "description": "Redirect to a short-lived signed URL of the stored PNG tile.",
        "headers": {
            "Location": {"description": "Signed URL.", "schema": {"type": "string"}},
            **_VALIDATORS,
        },
    },
    400: {"description": "Invalid z/x/y.", "content": _PROBLEM},
    401: {"description": "Autenticação necessária.", "content": _PROBLEM},
    404: {"description": "Tile omitted, missing or out of scope.", "content": _PROBLEM},
    422: {"description": "Requisição inválida.", "content": _PROBLEM},
    503: {
        "description": "Tile index or object store not configured or unavailable.",
        "content": _PROBLEM,
    },
}
