"""Public contract of the real-time job progress stream (GEO-0904, ADR-066).

SSE is the primary transport and the polling of GET /projects/{project_id}/jobs/{job_id} is the
fallback; the state persisted in PostgreSQL stays authoritative. Messages are defined here, from
the lifecycle label and the error code, and never carry internal text, paths or exception detail.
"""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from apps.api.schemas.geo_0201_configurar_fastapi import ProblemDetails
from contexts.processing.domain.job import LifecycleLabel

_PROBLEM = {"application/problem+json": {"schema": ProblemDetails.model_json_schema()}}

EVENT_NAME = "progress"
DEFAULT_POLL_INTERVAL_SECONDS = 1.0
HEARTBEAT_INTERVAL_SECONDS = 15.0
DEFAULT_MAX_DURATION_SECONDS = 600.0
DEFAULT_MAX_CONNECTIONS_PER_TENANT = 5

LIFECYCLE_MESSAGES: dict[LifecycleLabel, str] = {
    "pending": "Aguardando na fila para iniciar o processamento.",
    "preparing": "Preparando os dados para o processamento.",
    "running": "Processamento em andamento.",
    "compositing": "Compondo o resultado.",
    "publishing": "Publicando o resultado.",
    "completed": "Processamento concluído com sucesso.",
    "failed": "Não foi possível concluir o processamento.",
    "cancelled": "Processamento cancelado.",
}
ERROR_MESSAGES: dict[str, str] = {
    "LEASE_EXPIRED": "O processamento demorou mais que o esperado e foi interrompido.",
    "UNSUPPORTED_JOB_TYPE": "Este tipo de processamento não é suportado.",
    "EDIT_REFUSED": "O roteador recusou esta edição.",
    "LICENSE_DENIED": "A licença da fonte não permite esta edição.",
    "INVALID_JOB": "Os dados enviados para o processamento são inválidos.",
    "UNEXPECTED_ERROR": "Ocorreu um erro inesperado durante o processamento. Tente novamente.",
}
GENERIC_FAILURE_MESSAGE = "Não foi possível concluir o processamento. Tente novamente."


def progress_message(lifecycle: LifecycleLabel, error_code: str | None) -> str:
    """Single server-side table: lifecycle (+ error code when failed) -> pt-BR sentence."""
    if lifecycle == "failed":
        return ERROR_MESSAGES.get(error_code or "", GENERIC_FAILURE_MESSAGE)
    return LIFECYCLE_MESSAGES[lifecycle]


class ProgressArtifact(BaseModel):
    """Artifact already available for the job: role and id only, never a URL or a path."""

    model_config = ConfigDict(extra="forbid")

    role: str
    artifact_id: UUID


class ProgressEvent(BaseModel):
    """Data of one `progress` event; the SSE id is the job version (Last-Event-ID)."""

    model_config = ConfigDict(extra="forbid")

    job_id: UUID
    state: str
    progress_phase: str | None
    lifecycle: LifecycleLabel
    message: str
    attempts: int
    error_code: str | None
    artifacts: list[ProgressArtifact]
    updated_at: datetime


def _problem(description: str) -> dict[str, Any]:
    return {"description": description, "content": _PROBLEM}


JOB_EVENTS_RESPONSES: dict[int | str, dict[str, Any]] = {
    200: {
        "description": (
            "Fluxo SSE: evento `progress` com `id` igual à versão do job, comentário de "
            "heartbeat a cada 15 s; fecha no estado terminal ou na duração máxima."
        ),
        "content": {
            "text/event-stream": {
                "schema": {"type": "string"},
                "example": "id: 3\nevent: progress\ndata: {...}\n\n",
            }
        },
    },
    401: _problem("Autenticação necessária."),
    404: _problem("Job inexistente ou fora do tenant/projeto."),
    422: _problem("Requisição inválida."),
    429: _problem("Limite de conexões SSE simultâneas do tenant excedido."),
    503: _problem("Fila de jobs ou banco não configurado ou indisponível."),
}
