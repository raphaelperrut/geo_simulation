"""GEO-0901: Celery worker entrypoint and the minimal ``noop_check`` diagnostic task.

The worker leases a QUEUED job in PostgreSQL (RUNNING + lease), runs the task, observes the
cooperative CancelToken between steps and writes SUCCEEDED/FAILED/CANCELLED back to PostgreSQL.
Redis only delivers the message; a lost or duplicated message never changes the stored state.

The ``geo.processing.maintenance_sweep`` task (queue ``maintenance``) recovers stalled
PENDING/QUEUED jobs and expires leases; Celery beat schedules it every
``maintenance.sweep_interval_seconds``. Beat is NOT started by default: pass ``--with-beat`` to
embed it in this worker process (run exactly one beat per deployment).
"""

import importlib.util
import os
import socket
import sys
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from types import ModuleType
from uuid import UUID

from celery import Celery

from contexts.processing.application.geo_0901_job_service import (
    JobNotFoundError,
    JobRecord,
    JobService,
    JobVersionConflictError,
)
from contexts.processing.domain.job_state_machine import (
    CancelRequested,
    CancelToken,
    InvalidTransitionError,
)
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
)

_REDIS_ADAPTER = Path(__file__).resolve().parents[1] / "platform" / "jobs" / "redis.py"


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


def _validate_noop(record: JobRecord) -> None:
    if record.state != "RUNNING" or record.worker_id is None:
        raise ValueError("job is not leased")
    if record.job_type != NOOP_JOB_TYPE:
        raise ValueError("unsupported job type")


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
    token = CancelToken()
    try:
        if record.job_type != NOOP_JOB_TYPE:
            return service.finish_failure(tenant_id, job_id, "UNSUPPORTED_JOB_TYPE", clock()).state
        for checkpoint in NOOP_CHECKPOINTS:
            if step_hook is not None:
                step_hook(checkpoint)
            if service.cancel_requested(tenant_id, job_id):
                token.request()
            token.check(checkpoint)
            if checkpoint == NOOP_CHECKPOINTS[0]:
                _validate_noop(service.get_status(tenant_id, job_id))
        return service.finish_success(tenant_id, job_id, clock()).state
    except CancelRequested:
        return _settle(lambda: service.confirm_cancelled(tenant_id, job_id, clock()).state)
    except (JobVersionConflictError, InvalidTransitionError):
        return LOST
    except ValueError:
        return _settle(
            lambda: service.finish_failure(tenant_id, job_id, "INVALID_JOB", clock()).state
        )
    except Exception:
        return _settle(
            lambda: service.finish_failure(tenant_id, job_id, "UNEXPECTED_ERROR", clock()).state
        )


def _settle(action: Callable[[], str]) -> str:
    try:
        return action()
    except (JobVersionConflictError, InvalidTransitionError, JobNotFoundError):
        return LOST


def build_service(app: Celery) -> JobService:
    from contexts.processing.adapters.persistence.geo_0901_processing_job_repository import (
        ProcessingJobRepository,
    )

    transactions = TransactionManager(ConnectionFactory(TenantResolver()))
    queue = load_redis_adapter().CeleryJobQueue(app)
    return JobService(ProcessingJobRepository(transactions), queue)


def build_worker_app() -> Celery:
    adapter = load_redis_adapter()
    app: Celery = adapter.build_celery_app()
    worker_id = f"{socket.gethostname()}:{os.getpid()}"

    @app.task(name=adapter.RUN_JOB_TASK, acks_late=True)
    def run_job(tenant_id: str, job_id: str) -> str:
        return execute_job(build_service(app), UUID(tenant_id), UUID(job_id), worker_id)

    @app.task(name=adapter.SWEEP_TASK, acks_late=True)
    def maintenance_sweep() -> dict[str, int]:
        settings = adapter.load_worker_config()["maintenance"]
        summary = build_service(app).recover_stalled(
            stalled_after_seconds=int(settings["stalled_after_seconds"]),
            limit=int(settings["sweep_limit"]),
        )
        return {
            "recovered": summary.recovered,
            "republished": summary.republished,
            "expired": summary.expired,
        }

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
    sys.exit(main(sys.argv[1:]))
