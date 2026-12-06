"""Real-time job progress over SSE (GEO-0904, ADR-066).

Same authentication and ownership checks as the GEO-0901 job routes: the tenant comes from the
authentication context, a job of another tenant or project answers 404 and an unconfigured
service answers 503. The server polls the persisted state and emits an event only when the job
version changes, so the stream may lose or merge messages without corrupting anything: the state
in PostgreSQL stays authoritative and the polling endpoint is the fallback.
"""

import asyncio
import logging
import os
import threading
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import dataclass, field
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import StreamingResponse
from starlette.background import BackgroundTask
from starlette.concurrency import run_in_threadpool

from apps.api.routes.geo_0901_configurar_redis_worker import (
    Gate,
    Organization,
    Service,
    Tenant,
    _check_project,
    _derive_uuid7,
    _guarded,
    _owned,
)
from apps.api.schemas.geo_0904_progresso_em_tempo_real import (
    DEFAULT_MAX_CONNECTIONS_PER_TENANT,
    DEFAULT_MAX_DURATION_SECONDS,
    DEFAULT_POLL_INTERVAL_SECONDS,
    EVENT_NAME,
    HEARTBEAT_INTERVAL_SECONDS,
    JOB_EVENTS_RESPONSES,
    ProgressArtifact,
    ProgressEvent,
    progress_message,
)
from contexts.processing.application.geo_0901_job_service import JobRecord, JobService
from contexts.processing.domain.job import JOB_TERMINAL_STATES, lifecycle_label
from contexts.storage.adapters.persistence.geo_0903_persistir_artefatos_de_job import (
    JobArtifactRepository,
)
from contexts.storage.application.geo_0903_persistir_artefatos_de_job import (
    JobArtifactRepositoryPort,
    JobArtifactService,
)
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
)

router = APIRouter(tags=["jobs"])
_LOGGER = logging.getLogger("uvicorn.error")

ArtifactLister = Callable[[UUID, UUID], list[ProgressArtifact]]
Sleep = Callable[[float], Awaitable[None]]


@dataclass(frozen=True)
class StreamSettings:
    """Injectable timing and limits; tests replace the clock and the sleep."""

    poll_interval: float = DEFAULT_POLL_INTERVAL_SECONDS
    heartbeat_interval: float = HEARTBEAT_INTERVAL_SECONDS
    max_duration: float = DEFAULT_MAX_DURATION_SECONDS
    max_connections: int = DEFAULT_MAX_CONNECTIONS_PER_TENANT
    clock: Callable[[], float] = field(default=time.monotonic)
    sleep: Sleep = field(default=asyncio.sleep)


def _env_number(name: str, default: float) -> float:
    try:
        value = float(os.environ.get(name, ""))
    except ValueError:
        return default
    return value if value > 0 else default


def get_stream_settings() -> StreamSettings:
    return StreamSettings(
        poll_interval=_env_number("GEO_SSE_POLL_INTERVAL_SECONDS", DEFAULT_POLL_INTERVAL_SECONDS),
        max_duration=_env_number("GEO_SSE_MAX_DURATION_SECONDS", DEFAULT_MAX_DURATION_SECONDS),
        max_connections=int(
            _env_number("GEO_SSE_MAX_CONNECTIONS_PER_TENANT", DEFAULT_MAX_CONNECTIONS_PER_TENANT)
        ),
    )


def _build_lister(repository: JobArtifactRepositoryPort) -> ArtifactLister:
    def lister(tenant_id: UUID, job_id: UUID) -> list[ProgressArtifact]:
        # Listing never needs the object store: only rows of the registry are read.
        service = JobArtifactService(None, repository)  # type: ignore[arg-type]
        return [
            ProgressArtifact(role=row.role, artifact_id=row.artifact_id)
            for row in service.list_job_artifacts(tenant_id, job_id)
        ]

    return lister


def get_artifact_lister() -> ArtifactLister:
    """Binding point: artifacts that already exist for the job (roles and ids only)."""
    return _build_lister(
        JobArtifactRepository(TransactionManager(ConnectionFactory(TenantResolver())))
    )


Settings = Annotated[StreamSettings, Depends(get_stream_settings)]
Artifacts = Annotated[ArtifactLister, Depends(get_artifact_lister)]


class _Slots:
    """Simultaneous SSE connections per tenant (process-local)."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._open: dict[str, int] = {}

    def acquire(self, tenant: str, limit: int) -> bool:
        with self._lock:
            if self._open.get(tenant, 0) >= limit:
                return False
            self._open[tenant] = self._open.get(tenant, 0) + 1
            return True

    def release(self, tenant: str) -> None:
        with self._lock:
            remaining = self._open.get(tenant, 0) - 1
            if remaining > 0:
                self._open[tenant] = remaining
            else:
                self._open.pop(tenant, None)

    def count(self, tenant: str) -> int:
        with self._lock:
            return self._open.get(tenant, 0)


_slots = _Slots()


def _parse_last_event_id(value: str | None) -> int | None:
    if value is None or not value.strip().isdigit():
        return None
    return int(value.strip())


def _event(record: JobRecord, artifacts: list[ProgressArtifact]) -> str:
    lifecycle = lifecycle_label(record.state, record.progress_phase)
    data = ProgressEvent(
        job_id=record.job_id,
        state=record.state,
        progress_phase=record.progress_phase,
        lifecycle=lifecycle,
        message=progress_message(lifecycle, record.error_code),
        attempts=record.attempts,
        error_code=record.error_code,
        artifacts=artifacts,
        updated_at=record.job.updated_at,
    )
    return f"id: {record.version}\nevent: {EVENT_NAME}\ndata: {data.model_dump_json()}\n\n"


async def _stream(
    service: JobService,
    lister: ArtifactLister,
    settings: StreamSettings,
    tenant: str,
    project_id: UUID,
    job_id: UUID,
    last_event_id: int | None,
    release: Callable[[], None],
) -> AsyncIterator[str]:
    tenant_id = _derive_uuid7("tenant", tenant)
    started = settings.clock()
    last_beat = started
    last_sent = last_event_id
    try:
        while True:
            try:
                record = await run_in_threadpool(_owned, service, tenant, project_id, job_id)
            except Exception as error:
                _LOGGER.warning("jobs: progress stream ended (%s)", type(error).__name__)
                return
            terminal = record.state in JOB_TERMINAL_STATES
            if record.version != last_sent:
                try:
                    artifacts = await run_in_threadpool(lister, tenant_id, job_id)
                except Exception as error:
                    _LOGGER.warning("jobs: artifacts unavailable (%s)", type(error).__name__)
                    artifacts = []
                yield _event(record, artifacts)
                last_sent = record.version
                last_beat = settings.clock()
            if terminal:
                return
            now = settings.clock()
            if now - started >= settings.max_duration:
                return
            if now - last_beat >= settings.heartbeat_interval:
                yield ": heartbeat\n\n"
                last_beat = now
            await settings.sleep(settings.poll_interval)
    finally:
        release()


@router.get(
    "/projects/{project_id}/jobs/{job_id}/events",
    response_class=StreamingResponse,
    responses=JOB_EVENTS_RESPONSES,
)
def stream_job_events(
    project_id: UUID,
    job_id: UUID,
    tenant: Tenant,
    principal: Organization,
    service: Service,
    gate: Gate,
    lister: Artifacts,
    settings: Settings,
    last_event_id: Annotated[str | None, Header(alias="Last-Event-ID")] = None,
) -> StreamingResponse:
    with _guarded():
        _check_project(gate, tenant, principal.organization_id, project_id)
        _owned(service, tenant, project_id, job_id)
    if not _slots.acquire(tenant, settings.max_connections):
        raise HTTPException(status_code=429)
    released = threading.Event()

    def release() -> None:
        if not released.is_set():
            released.set()
            _slots.release(tenant)

    return StreamingResponse(
        _stream(
            service,
            lister,
            settings,
            tenant,
            project_id,
            job_id,
            _parse_last_event_id(last_event_id),
            release,
        ),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
        background=BackgroundTask(release),
    )
