"""Public contract for job artifact reads and preview cleanup."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel

from apps.api.schemas.geo_0901_configurar_redis_worker import JOB_STATUS_RESPONSES, _problem


class ArtifactItem(BaseModel):
    """Whitelisted view: never storage_uri, tenant, project or classification."""

    role: str
    artifact_type: str
    media_type: str
    size_bytes: int
    sha256: str
    created_at: datetime


class PreviewArtifactsCleared(BaseModel):
    examined: int
    deleted: int
    already_missing: int
    held: int
    skipped_unproven: int
    failed: int


ARTIFACT_CLEAR_RESPONSES: dict[int | str, dict[str, Any]] = {
    **JOB_STATUS_RESPONSES,
    404: _problem("Projeto inexistente ou fora do tenant."),
    500: _problem("Falha interna na limpeza de prévias."),
    503: _problem("Raiz de artefatos ausente ou inválida."),
}
ARTIFACT_LIST_RESPONSES: dict[int | str, dict[str, Any]] = JOB_STATUS_RESPONSES
_BINARY: dict[str, Any] = {"schema": {"type": "string", "format": "binary"}}
ARTIFACT_DOWNLOAD_RESPONSES: dict[int | str, dict[str, Any]] = {
    **JOB_STATUS_RESPONSES,
    200: {
        "description": "Bytes do artefato (somente image/png ou image/tiff).",
        "content": {"image/png": _BINARY, "image/tiff": _BINARY},
    },
    404: _problem("Projeto, job ou artefato inexistente ou fora do tenant."),
    500: _problem("Artefato divergente do registro; nenhum conteúdo é servido."),
}
