"""GEO-0901: Celery worker entrypoint and Processing handlers.

The worker leases a QUEUED job in PostgreSQL (RUNNING + lease), runs the task, observes the
cooperative CancelToken between steps and writes SUCCEEDED/FAILED/CANCELLED back to PostgreSQL.
Redis only delivers the message; a lost or duplicated message never changes the stored state.

The ``geo.processing.maintenance_sweep`` task (queue ``maintenance``) recovers stalled
PENDING/QUEUED jobs and expires leases; Celery beat schedules it every
``maintenance.sweep_interval_seconds``. Beat is NOT started by default: pass ``--with-beat`` to
embed it in this worker process (run exactly one beat per deployment).
"""

import importlib.util
import logging
import os
import socket
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING, Any
from uuid import UUID

from celery import Celery

from contexts.processing.adapters.persistence.geo_0901_processing_job_repository import (
    ProcessingJobRepository,
)
from contexts.processing.application.geo_0901_job_service import (
    ExecutionPhase,
    JobNotFoundError,
    JobRecord,
    JobService,
    JobVersionConflictError,
)
from contexts.processing.domain.geo_0901_identidade_derivada import derive_uuid7
from contexts.processing.domain.job import JOB_TERMINAL_STATES
from contexts.processing.domain.job_state_machine import (
    CancelRequested,
    CancelToken,
    InvalidTransitionError,
)
from contexts.storage.application.geo_0901_coleta_de_previas import PreviewCollector
from contexts.storage.application.geo_0901_expiracao_de_artefatos import parse_retention_days
from contexts.storage.application.geo_0903_persistir_artefatos_de_job import JobArtifactRecord
from contexts.storage.domain.retention import ReferenceProof
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
)

if TYPE_CHECKING:
    from contexts.editing.application.geo_1203_quick_edit import QuickEditService

_REDIS_ADAPTER = Path(__file__).resolve().parents[1] / "platform" / "jobs" / "redis.py"
_LOGGER = logging.getLogger(__name__)


def load_redis_adapter() -> ModuleType:
    """Loads platform/jobs/redis.py by path: ``platform`` is shadowed by the stdlib module."""
    name = "geo_platform_jobs_redis"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, _REDIS_ADAPTER)
    if spec is None or spec.loader is None:
        raise ImportError("cannot load platform/jobs/redis.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


NOOP_JOB_TYPE = "noop_check"
NOOP_CHECKPOINTS = ("BEFORE_DOWNLOAD", "BEFORE_MODEL_LOAD", "BEFORE_PUBLICATION")
SKIPPED = "SKIPPED"
LOST = "LOST"

StepHook = Callable[[str], None]


@dataclass(frozen=True)
class JobContext:
    tenant_id: UUID
    job_id: UUID
    payload: dict[str, Any] = field(repr=False)
    worker_id: str
    organization_id: UUID
    project_id: UUID | None
    _set_phase: Callable[[ExecutionPhase], None] = field(repr=False)

    def set_phase(self, phase: ExecutionPhase) -> None:
        self._set_phase(phase)


Handler = Callable[[JobContext, StepHook], None]


class JobFailure(Exception):
    """A handler failure with a stable public error code."""

    def __init__(self, error_code: str) -> None:
        super().__init__(error_code)
        self.error_code = error_code


def _noop_check(_ctx: JobContext, checkpoint: StepHook) -> None:
    for name in NOOP_CHECKPOINTS:
        checkpoint(name)


HANDLERS: dict[str, Handler] = {NOOP_JOB_TYPE: _noop_check}


def register_handler(job_type: str, handler: Handler) -> None:
    HANDLERS[job_type] = handler


def execute_job(
    service: JobService,
    tenant_id: UUID,
    job_id: UUID,
    worker_id: str,
    *,
    step_hook: StepHook | None = None,
    now: Callable[[], datetime] | None = None,
) -> str:
    """Runs one job; returns the final state, SKIPPED (not runnable) or LOST (lease/CAS lost)."""
    clock = now or (lambda: datetime.now(tz=UTC))
    try:
        record = service.start(tenant_id, job_id, worker_id, clock())
    except JobNotFoundError:
        return SKIPPED
    if record is None:
        return SKIPPED
    lease_owner = (worker_id, record.attempts)
    token = CancelToken()

    def checkpoint(name: str) -> None:
        if step_hook is not None:
            step_hook(name)
        if service.cancel_requested(tenant_id, job_id):
            token.request()
        token.check(name)
        if (
            service.renew_lease(tenant_id, job_id, worker_id, clock(), attempt=record.attempts)
            == LOST
        ):
            # Cancellation may have won the CAS after the checkpoint's first read.
            if service.cancel_requested(tenant_id, job_id):
                token.request()
                token.check(name)
            raise JobVersionConflictError("job lease lost")

    def set_phase(phase: ExecutionPhase) -> None:
        service.set_phase(tenant_id, job_id, phase, clock(), lease_owner=lease_owner)

    def fail(error_code: str) -> str:
        return _settle(
            lambda: service.finish_failure(
                tenant_id, job_id, error_code, clock(), lease_owner=lease_owner
            )
        )

    try:
        handler = HANDLERS.get(record.job_type)
        if handler is None:
            return fail("UNSUPPORTED_JOB_TYPE")
        handler(
            JobContext(
                tenant_id,
                job_id,
                record.payload,
                worker_id,
                record.job.organization_id,
                record.job.project_id,
                set_phase,
            ),
            checkpoint,
        )
        return service.finish_success(tenant_id, job_id, clock(), lease_owner=lease_owner).state
    except CancelRequested:
        return _settle(
            lambda: service.confirm_cancelled(tenant_id, job_id, clock(), lease_owner=lease_owner)
        )
    except (JobVersionConflictError, InvalidTransitionError, JobNotFoundError):
        return LOST
    except JobFailure as error:
        return fail(error.error_code)
    except ValueError:
        return fail("INVALID_JOB")
    except Exception:
        return fail("UNEXPECTED_ERROR")


def _settle(action: Callable[[], JobRecord]) -> str:
    try:
        return action().state
    except (JobVersionConflictError, InvalidTransitionError, JobNotFoundError):
        return LOST


def build_service(app: Celery) -> JobService:
    transactions = TransactionManager(ConnectionFactory(TenantResolver()))
    queue = load_redis_adapter().CeleryJobQueue(app)
    return JobService(ProcessingJobRepository(transactions), queue)


class PreviewReferenceVerifier:
    """Read the job, job dependencies and run lineage in the local PostgreSQL scaffold."""

    def __init__(self, transactions: TransactionManager) -> None:
        self._transactions = transactions
        self._jobs = ProcessingJobRepository(transactions)

    def verify(self, artifact: JobArtifactRecord) -> ReferenceProof | None:
        from workers.pipeline.geo_0901_handler_previa import PREPARE_PREVIEW_JOB_TYPE

        job = self._jobs.get(artifact.tenant_id, artifact.job_id)
        if (
            job is None
            or job.job_type != PREPARE_PREVIEW_JOB_TYPE
            or job.state not in JOB_TERMINAL_STATES
            # API jobs store the derived project identity. Direct jobs may store the raw UUID.
            or job.job.project_id
            not in (artifact.project_id, derive_uuid7("project", str(artifact.project_id)))
        ):
            return None

        with self._transactions.transaction("local") as connection:
            references = connection.execute(
                """
                SELECT EXISTS (
                    SELECT 1 FROM job_artifact
                    WHERE tenant_id = %(tenant)s AND artifact_id <> %(artifact_id)s
                      AND storage_uri = %(uri)s
                    UNION ALL
                    SELECT 1 FROM processing_job
                    WHERE tenant_id = %(tenant)s AND job_id <> %(job_id)s
                      AND (strpos(lower(payload::text), %(artifact_id)s::uuid::text) > 0
                           OR strpos(lower(payload::text), %(job_id)s::uuid::text) > 0
                           OR strpos(payload::text, %(uri)s) > 0)
                ), EXISTS (
                    SELECT 1 FROM run_artifact
                    WHERE artifact_id = %(artifact_id)s
                       OR strpos(lower(content::text), %(artifact_id)s::uuid::text) > 0
                       OR strpos(content::text, %(uri)s) > 0
                    UNION ALL
                    SELECT 1 FROM run_registry
                    WHERE strpos(lower(lineage), %(artifact_id)s::uuid::text) > 0
                       OR strpos(lineage, %(uri)s) > 0
                )
                """,
                {
                    "tenant": artifact.tenant_id,
                    "job_id": artifact.job_id,
                    "artifact_id": artifact.artifact_id,
                    "uri": artifact.storage_uri,
                },
            ).fetchone()
        if references is None:
            return None
        # This scaffold has no separate backup-reference registry.
        return ReferenceProof(int(references[0]), int(references[1]), 0, datetime.now(UTC))


@lru_cache(maxsize=1)
def build_preview_collector(root: str) -> PreviewCollector:
    from contexts.storage.adapters.local_disk_object_store import LocalDiskObjectStore
    from contexts.storage.adapters.persistence.geo_0903_persistir_artefatos_de_job import (
        JobArtifactRepository,
    )
    from contexts.storage.adapters.s3_adapter import StorageLimits
    from workers.pipeline.geo_0901_config_previa import _root

    transactions = TransactionManager(ConnectionFactory(TenantResolver()))
    return PreviewCollector(
        JobArtifactRepository(transactions),
        LocalDiskObjectStore(_root(root), StorageLimits()),
        PreviewReferenceVerifier(transactions),
        derive_uuid7("tenant", "local"),
    )


def build_quick_edit_handler(service: "QuickEditService | None") -> Handler:
    from apps.api.schemas.geo_0901_configurar_redis_worker import QuickEditJobPayload
    from contexts.editing.application.geo_1203_quick_edit import ALLOWED_TENANTS, QuickEditError

    tenants = {derive_uuid7("tenant", tenant): tenant for tenant in ALLOWED_TENANTS}

    def handle(ctx: JobContext, checkpoint: StepHook) -> None:
        if service is None:
            raise JobFailure("QUICK_EDIT_NOT_CONFIGURED")
        payload = QuickEditJobPayload.model_validate(ctx.payload)
        tenant = tenants.get(ctx.tenant_id)
        if tenant is None:
            raise JobFailure("INVALID_JOB")

        def scope_matches(organization: str, project: str) -> bool:
            return (
                derive_uuid7("organization", organization) == ctx.organization_id
                and derive_uuid7("project", project) == ctx.project_id
            )

        def before_edit() -> None:
            checkpoint("BEFORE_INFERENCE")
            ctx.set_phase("EXECUTING")

        def before_publish() -> None:
            checkpoint("BEFORE_PUBLICATION")
            ctx.set_phase("PUBLISHING")

        checkpoint("BEFORE_MODEL_LOAD")
        try:
            service.run_prepared(
                str(payload.session_id),
                tenant,
                payload.owner_principal_id,
                scope_matches,
                before_edit,
                before_publish,
            )
        except QuickEditError as error:
            raise JobFailure(error.code) from error

    return handle


def build_worker_app() -> Celery:
    from apps.api.geo_1203_quick_edit_wiring import QuickEditState, configure_quick_edit
    from apps.api.schemas.geo_0901_configurar_redis_worker import QUICK_EDIT_JOB_TYPE
    from contexts.editing.domain.geo_0701_selecao_e_mascara import MAX_MASK_SIDE
    from contexts.storage.adapters.local_disk_object_store import LocalDiskObjectStore
    from contexts.storage.adapters.persistence.geo_0903_persistir_artefatos_de_job import (
        JobArtifactRepository,
    )
    from contexts.storage.adapters.s3_adapter import StorageLimits
    from contexts.storage.application.geo_0903_persistir_artefatos_de_job import JobArtifactService
    from workers.pipeline.geo_0901_config_previa import (
        PreviewNotConfiguredError,
        load_preview_config,
    )
    from workers.pipeline.geo_0901_handler_previa import (
        PREPARE_PREVIEW_JOB_TYPE,
        build_prepare_preview_handler,
    )

    adapter = load_redis_adapter()
    app: Celery = adapter.build_celery_app()
    worker_id = f"{socket.gethostname()}:{os.getpid()}"
    state = QuickEditState()
    configure_quick_edit(state, os.environ)
    app.state = state  # type: ignore[attr-defined]  # Celery permits application-local state.
    register_handler(QUICK_EDIT_JOB_TYPE, build_quick_edit_handler(state.quick_edit_service))

    def preview_not_configured(_ctx: JobContext, _checkpoint: StepHook) -> None:
        raise JobFailure("PREVIEW_NOT_CONFIGURED")

    try:
        config = load_preview_config(os.environ)
        transactions = TransactionManager(ConnectionFactory(TenantResolver()))
        # Budget for RGB pixels with headroom for PNG and GeoTIFF encoding overhead.
        limits = StorageLimits(
            default_max_bytes=4 * (MAX_MASK_SIDE + 1) ** 2,
            allowed_media_types=frozenset({"image/png", "image/tiff"}),
        )
        artifacts = JobArtifactService(
            LocalDiskObjectStore(config.artifact_root, limits), JobArtifactRepository(transactions)
        )
        preview_handler = build_prepare_preview_handler(config, artifacts)
    except PreviewNotConfiguredError:
        preview_handler = preview_not_configured
    register_handler(PREPARE_PREVIEW_JOB_TYPE, preview_handler)

    @app.task(name=adapter.RUN_JOB_TASK, acks_late=True)
    def run_job(tenant_id: str, job_id: str) -> str:
        return execute_job(build_service(app), UUID(tenant_id), UUID(job_id), worker_id)

    @app.task(name=adapter.SWEEP_TASK, acks_late=True)
    def maintenance_sweep() -> dict[str, int]:
        settings = adapter.load_worker_config()["maintenance"]
        limit = int(settings["sweep_limit"])
        summary = build_service(app).recover_stalled(
            stalled_after_seconds=int(settings["stalled_after_seconds"]),
            limit=limit,
        )
        result = {
            "recovered": summary.recovered,
            "republished": summary.republished,
            "expired": summary.expired,
            "artifacts_deleted": 0,
            "artifacts_held": 0,
            "artifacts_failed": 0,
            "artifacts_skipped": 0,
        }
        root = os.environ.get("GEO_JOB_ARTIFACT_ROOT")
        if not root:
            result["artifacts_skipped"] = 1
            return result
        try:
            days = parse_retention_days(os.environ.get("GEO_JOB_ARTIFACT_RETENTION_DAYS"))
            collection = build_preview_collector(root).collect_expired(
                datetime.now(UTC), days, limit=limit
            )
            result.update(
                artifacts_deleted=collection["deleted"],
                artifacts_held=collection["held"],
                artifacts_failed=collection["failed"],
                artifacts_skipped=collection["already_missing"] + collection["skipped_unproven"],
            )
        except Exception as error:
            _LOGGER.warning("Preview collection failed (%s)", type(error).__name__)
            result["artifacts_failed"] = 1
        return result

    return app


def main(argv: list[str] | None = None) -> int:
    adapter = load_redis_adapter()
    config = adapter.load_worker_config()
    app = build_worker_app()
    queues = ",".join(config["queues"])
    args = list(argv or [])
    with_beat = "--with-beat" in args
    args = [arg for arg in args if arg != "--with-beat"]
    if with_beat:
        args.append("--beat")
    app.worker_main(["worker", "-Q", queues, "--loglevel=INFO", *args])
    return 0


if __name__ == "__main__":
    # The lazy handler import must share this entrypoint's registry and exception type.
    sys.modules.setdefault("workers.main", sys.modules[__name__])
    sys.exit(main(sys.argv[1:]))
