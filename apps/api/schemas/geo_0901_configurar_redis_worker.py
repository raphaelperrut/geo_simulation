"""Public contract of the job endpoints (GEO-0901, lote 1b-ii); no tenant in the body."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StrictInt

from apps.api.schemas.geo_0201_configurar_fastapi import ProblemDetails
from contexts.processing.domain.job import LifecycleLabel

_PROBLEM = {"application/problem+json": {"schema": ProblemDetails.model_json_schema()}}

MAX_PAYLOAD_BYTES = 16 * 1024
MAX_BODY_BYTES = MAX_PAYLOAD_BYTES + 512
JOB_TYPE_MAX_LENGTH = 64
IDEMPOTENCY_KEY_PATTERN = r"^[A-Za-z0-9._~:-]{8,128}$"

NOOP_JOB_TYPE = "noop_check"
QUICK_EDIT_JOB_TYPE = "quick_edit"
JOB_QUEUES: dict[str, str] = {NOOP_JOB_TYPE: "maintenance", QUICK_EDIT_JOB_TYPE: "gpu"}


class CreateJobRequest(BaseModel):
    """Only job_type and payload; the queue is chosen by the server from job_type."""

    model_config = ConfigDict(extra="forbid")

    job_type: str = Field(min_length=1, max_length=JOB_TYPE_MAX_LENGTH)
    payload: dict[str, Any] = Field(default_factory=dict)


class NoopPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    n: StrictInt | None = Field(default=None, ge=0, le=1000)
    note: str | None = Field(default=None, max_length=256)


class QuickEditJobPayload(BaseModel):
    """Server-only reference to an already persisted session."""

    model_config = ConfigDict(extra="forbid")

    session_id: UUID
    owner_principal_id: str = Field(min_length=1)


PAYLOAD_MODELS: dict[str, type[BaseModel]] = {
    NOOP_JOB_TYPE: NoopPayload,
    QUICK_EDIT_JOB_TYPE: QuickEditJobPayload,
}


class JobAccepted(BaseModel):
    job_id: UUID
    state: str
    progress_phase: str | None


class JobStatus(BaseModel):
    job_id: UUID
    state: str
    progress_phase: str | None
    lifecycle: LifecycleLabel
    attempts: int
    max_attempts: int
    error_code: str | None
    created_at: datetime
    updated_at: datetime


def _problem(description: str) -> dict[str, Any]:
    return {"description": description, "content": _PROBLEM}


_COMMON: dict[int | str, dict[str, Any]] = {
    401: _problem("Autenticação necessária."),
    422: _problem("Requisição inválida."),
    503: _problem("Fila de jobs ou banco não configurado ou indisponível."),
}

CREATE_JOB_RESPONSES: dict[int | str, dict[str, Any]] = {
    **_COMMON,
    404: _problem("Projeto inexistente ou fora do tenant."),
    409: _problem("Idempotency-Key reutilizada com outro corpo."),
    413: _problem("Payload acima de 16 KB."),
    415: _problem("Content-Type diferente de application/json."),
}
JOB_STATUS_RESPONSES: dict[int | str, dict[str, Any]] = {
    **_COMMON,
    404: _problem("Job inexistente ou fora do tenant/projeto."),
}
JOB_ACTION_RESPONSES: dict[int | str, dict[str, Any]] = {
    **JOB_STATUS_RESPONSES,
    409: _problem("Ação não permitida no estado atual do job."),
}
