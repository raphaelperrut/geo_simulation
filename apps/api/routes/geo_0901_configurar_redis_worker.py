"""Job endpoints (GEO-0901, lote 1b-ii): create, status, cancel and retry.

The tenant always comes from the authentication context and the project is validated against
it before any job id is touched; a project of another tenant answers exactly like a missing one.
PostgreSQL holds the job state (ADR-002): when the broker is down the job is stored as QUEUED and
the request still answers 202. Without GEO_REDIS_URL or without the database the answer is 503.
"""

import json
import logging
import os
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from hashlib import sha256
from typing import Annotated, NoReturn
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from pydantic import ValidationError

from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.schemas.geo_0901_configurar_redis_worker import (
    CREATE_JOB_RESPONSES,
    IDEMPOTENCY_KEY_PATTERN,
    JOB_ACTION_RESPONSES,
    JOB_QUEUES,
    JOB_STATUS_RESPONSES,
    MAX_BODY_BYTES,
    MAX_PAYLOAD_BYTES,
    PAYLOAD_MODELS,
    CreateJobRequest,
    JobAccepted,
    JobStatus,
)
from contexts.processing.adapters.persistence.geo_0901_processing_job_repository import (
    ProcessingJobRepository,
)
from contexts.processing.application.geo_0901_job_service import (
    IdempotencyConflictError,
    JobNotFoundError,
    JobRecord,
    JobService,
    JobVersionConflictError,
    ListAuditSink,
    RetryNotAllowedError,
)
from contexts.processing.domain.job import JOB_TERMINAL_STATES
from contexts.processing.domain.job_state_machine import InvalidTransitionError, TransitionAudit
from contexts.projects.adapters.persistence.project_repository import ProjectRepository
from contexts.projects.domain.geo_0101_modelar_project_scene_e_layer import Scope
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
    UnitOfWork,
)
from workers.main import load_redis_adapter

router = APIRouter(tags=["jobs"])
_LOGGER = logging.getLogger("uvicorn.error")
_STORAGE_TENANT = "local"

ProjectGate = Callable[[str, str, UUID], bool]


class _DiscardAudit(ListAuditSink):
    """The durable transition log is GEO-0902; the API process keeps no in-memory history."""

    def record(self, entry: TransitionAudit) -> None:
        return None


def _unavailable() -> NoReturn:
    raise HTTPException(status_code=503)


def _derive_uuid7(kind: str, value: str) -> UUID:
    """Stable UUIDv7-shaped identifier of an authenticated string id (the domain requires v7)."""
    raw = bytearray(sha256(f"geo-0901:{kind}:{value}".encode()).digest()[:16])
    raw[6] = (raw[6] & 0x0F) | 0x70
    raw[8] = (raw[8] & 0x3F) | 0x80
    return UUID(bytes=bytes(raw))


def _project_exists(tenant: str, organization: str, project_id: UUID) -> bool:
    uow = UnitOfWork(TransactionManager(ConnectionFactory(TenantResolver())))
    with uow.begin(_STORAGE_TENANT) as connection:
        found = ProjectRepository(connection).open(Scope(tenant, organization, str(project_id)))
    return found is not None


def get_project_gate() -> ProjectGate:
    return _project_exists


_service: JobService | None = None
_service_url = ""
_service_lock = threading.Lock()


def get_job_service() -> JobService:
    """Binding point: built once from GEO_REDIS_URL; 503 when it is not configured."""
    global _service, _service_url
    url = os.environ.get("GEO_REDIS_URL", "").strip()
    if not url.startswith(("redis://", "rediss://")):
        _unavailable()
    with _service_lock:
        if _service is None or _service_url != url:
            try:
                adapter = load_redis_adapter()
                transactions = TransactionManager(ConnectionFactory(TenantResolver()))
                _service = JobService(
                    ProcessingJobRepository(transactions),
                    adapter.CeleryJobQueue(adapter.build_celery_app(url)),
                    _DiscardAudit(),
                )
                _service_url = url
            except Exception as error:
                _LOGGER.warning("jobs: service build failed (%s)", type(error).__name__)
                _unavailable()
        return _service


Service = Annotated[JobService, Depends(get_job_service)]
Gate = Annotated[ProjectGate, Depends(get_project_gate)]


def _tenant(
    tenant: Annotated[str, Depends(get_tenant)],
    _principal: Annotated[Principal, Depends(get_principal)],
) -> str:
    return tenant


Tenant = Annotated[str, Depends(_tenant)]
Organization = Annotated[Principal, Depends(get_principal)]


@contextmanager
def _guarded() -> Iterator[None]:
    try:
        yield
    except JobNotFoundError:
        raise HTTPException(status_code=404) from None
    except (
        IdempotencyConflictError,
        RetryNotAllowedError,
        JobVersionConflictError,
        InvalidTransitionError,
    ):
        raise HTTPException(status_code=409) from None
    except HTTPException:
        raise
    except Exception as error:
        _LOGGER.warning("jobs: request failed (%s)", type(error).__name__)
        _unavailable()


async def _read_body(request: Request, _tenant_id: Tenant) -> CreateJobRequest:
    media_type = request.headers.get("content-type", "").split(";")[0].strip().lower()
    if media_type != "application/json":
        raise HTTPException(status_code=415)
    declared = request.headers.get("content-length", "")
    if declared.isdigit() and int(declared) > MAX_BODY_BYTES:
        raise HTTPException(status_code=413)
    chunks: list[bytes] = []
    size = 0
    async for chunk in request.stream():
        size += len(chunk)
        if size > MAX_BODY_BYTES:
            raise HTTPException(status_code=413)
        chunks.append(chunk)
    try:
        body = CreateJobRequest.model_validate(json.loads(b"".join(chunks)))
    except (ValueError, ValidationError, RecursionError):
        raise HTTPException(status_code=422) from None
    if len(json.dumps(body.payload, separators=(",", ":")).encode()) > MAX_PAYLOAD_BYTES:
        raise HTTPException(status_code=413)
    model = PAYLOAD_MODELS.get(body.job_type)
    if model is None:
        raise HTTPException(status_code=422)
    try:
        model.model_validate(body.payload)
    except ValidationError:
        raise HTTPException(status_code=422) from None
    return body


def _status(record: JobRecord) -> JobStatus:
    return JobStatus(
        job_id=record.job_id,
        state=record.state,
        progress_phase=record.progress_phase,
        attempts=record.attempts,
        max_attempts=record.max_attempts,
        error_code=record.error_code,
        created_at=record.job.created_at,
        updated_at=record.job.updated_at,
    )


def _check_project(gate: ProjectGate, tenant: str, organization: str, project_id: UUID) -> None:
    if not gate(tenant, organization, project_id):
        raise HTTPException(status_code=404)


def _owned(service: JobService, tenant: str, project_id: UUID, job_id: UUID) -> JobRecord:
    record = service.get_status(_derive_uuid7("tenant", tenant), job_id)
    if record.job.project_id != _derive_uuid7("project", str(project_id)):
        raise JobNotFoundError("job not found")
    return record


@router.post(
    "/projects/{project_id}/jobs",
    status_code=202,
    response_model=JobAccepted,
    responses=CREATE_JOB_RESPONSES,
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                "application/json": {"schema": CreateJobRequest.model_json_schema()},
            },
        }
    },
)
def create_job(
    project_id: UUID,
    tenant: Tenant,
    principal: Organization,
    idempotency_key: Annotated[
        str, Header(alias="Idempotency-Key", pattern=IDEMPOTENCY_KEY_PATTERN)
    ],
    body: Annotated[CreateJobRequest, Depends(_read_body)],
    service: Service,
    gate: Gate,
) -> JobAccepted:
    with _guarded():
        _check_project(gate, tenant, principal.organization_id, project_id)
        record = service.create_job(
            tenant_id=_derive_uuid7("tenant", tenant),
            organization_id=_derive_uuid7("organization", principal.organization_id),
            project_id=_derive_uuid7("project", str(project_id)),
            job_type=body.job_type,
            queue=JOB_QUEUES[body.job_type],
            payload=body.payload,
            idempotency_key=f"{project_id}:{idempotency_key}",
        )
    return JobAccepted(
        job_id=record.job_id, state=record.state, progress_phase=record.progress_phase
    )


@router.get(
    "/projects/{project_id}/jobs/{job_id}",
    response_model=JobStatus,
    responses=JOB_STATUS_RESPONSES,
)
def get_job(
    project_id: UUID,
    job_id: UUID,
    tenant: Tenant,
    principal: Organization,
    service: Service,
    gate: Gate,
) -> JobStatus:
    with _guarded():
        _check_project(gate, tenant, principal.organization_id, project_id)
        return _status(_owned(service, tenant, project_id, job_id))


@router.post(
    "/projects/{project_id}/jobs/{job_id}/cancel",
    status_code=202,
    response_model=JobStatus,
    responses=JOB_ACTION_RESPONSES,
)
def cancel_job(
    project_id: UUID,
    job_id: UUID,
    tenant: Tenant,
    principal: Organization,
    service: Service,
    gate: Gate,
) -> JobStatus:
    with _guarded():
        _check_project(gate, tenant, principal.organization_id, project_id)
        current = _owned(service, tenant, project_id, job_id)
        if current.state in JOB_TERMINAL_STATES:
            raise HTTPException(status_code=409)
        return _status(service.request_cancel(_derive_uuid7("tenant", tenant), job_id))


@router.post(
    "/projects/{project_id}/jobs/{job_id}/retry",
    status_code=202,
    response_model=JobStatus,
    responses=JOB_ACTION_RESPONSES,
)
def retry_job(
    project_id: UUID,
    job_id: UUID,
    tenant: Tenant,
    principal: Organization,
    service: Service,
    gate: Gate,
) -> JobStatus:
    with _guarded():
        _check_project(gate, tenant, principal.organization_id, project_id)
        _owned(service, tenant, project_id, job_id)
        return _status(service.retry(_derive_uuid7("tenant", tenant), job_id))
