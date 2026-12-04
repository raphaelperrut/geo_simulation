"""Public contract of the AOI cache endpoints (GEO-0701, lote 4d). The client never sends a URL."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from apps.api.schemas.geo_0201_configurar_fastapi import ProblemDetails

_PROBLEM = {"application/problem+json": {"schema": ProblemDetails.model_json_schema()}}


class PreloadRequestBody(BaseModel):
    """Only source_id, bbox and zoom; the tenant always comes from the authentication context."""

    model_config = ConfigDict(extra="forbid")

    source_id: str = Field(min_length=1, max_length=128)
    bbox: tuple[float, float, float, float]
    zoom: int = Field(ge=0, le=30)


class PreloadAccepted(BaseModel):
    preload_id: str
    status: Literal["running"]


class ProvenanceOut(BaseModel):
    source_id: str
    url_template: str
    fetched_at_utc: str
    provider_policy_id: str | None
    license_text_hash: str | None
    owner_exception: bool


class PreloadStatus(BaseModel):
    preload_id: str
    status: Literal["running", "complete", "incomplete"]
    expected: int
    obtained: int
    provenance: ProvenanceOut | None = None


class CacheCleared(BaseModel):
    deleted: int


def _problem(description: str) -> dict[str, Any]:
    return {"description": description, "content": _PROBLEM}


_COMMON: dict[int | str, dict[str, Any]] = {
    401: _problem("Autenticação necessária."),
    422: _problem("Requisição inválida."),
    503: _problem("Cache da AOI não configurado ou indisponível."),
}

PRELOAD_CREATE_RESPONSES: dict[int | str, dict[str, Any]] = {
    **_COMMON,
    400: _problem("AOI inválida."),
    403: _problem("Cache não permitido para a fonte."),
    422: _problem("Requisição inválida ou AOI acima de 1024 tiles."),
    429: _problem("Já existe pré-carga ativa para o tenant."),
}
PRELOAD_STATUS_RESPONSES: dict[int | str, dict[str, Any]] = {
    **_COMMON,
    404: _problem("Pré-carga inexistente ou fora do tenant/projeto."),
}
CACHE_CLEAR_RESPONSES: dict[int | str, dict[str, Any]] = {**_COMMON}
