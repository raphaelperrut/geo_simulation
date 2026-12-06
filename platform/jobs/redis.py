"""GEO-0901: Celery app and JobQueue over Redis (transport only; PostgreSQL owns job state).

The broker URL comes from the environment (GEO_REDIS_URL); no credential lives in code or in
config/worker.yaml. Queues are separated by workload, tasks are acknowledged late and each
worker prefetches one message. This module is an adapter: the Processing domain/application
never import celery or redis.
"""

import os
from pathlib import Path
from typing import Any
from uuid import UUID

import yaml  # type: ignore[import-untyped]
from celery import Celery
from celery.schedules import schedule
from kombu import Queue
from kombu.exceptions import KombuError
from redis.exceptions import RedisError

from contexts.processing.application.geo_0901_job_service import (
    QUEUES,
    QueueUnavailableError,
)

BROKER_URL_ENV = "GEO_REDIS_URL"
RUN_JOB_TASK = "geo.processing.run_job"
SWEEP_TASK = "geo.processing.maintenance_sweep"
WORKER_CONFIG = Path(__file__).resolve().parents[2] / "config" / "worker.yaml"


def load_worker_config(path: Path = WORKER_CONFIG) -> dict[str, Any]:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or list(loaded["queues"]) != list(QUEUES):
        raise ValueError("worker.yaml queues must match the Processing queue constants")
    return loaded


def broker_url(environ: dict[str, str] | None = None) -> str:
    url = (environ if environ is not None else os.environ).get(BROKER_URL_ENV, "").strip()
    if not url.startswith(("redis://", "rediss://")):
        raise RuntimeError(f"{BROKER_URL_ENV} must be set to a redis:// or rediss:// URL")
    return url


def build_celery_app(url: str | None = None, *, config: dict[str, Any] | None = None) -> Celery:
    settings = config if config is not None else load_worker_config()
    worker = settings["worker"]
    app = Celery("geo_processing", broker=url or broker_url())
    app.conf.update(
        task_acks_late=bool(worker["acks_late"]),
        task_reject_on_worker_lost=True,
        worker_prefetch_multiplier=int(worker["prefetch_multiplier"]),
        worker_concurrency=int(worker["concurrency"]),
        task_default_queue="cpu",
        task_queues=[Queue(name) for name in settings["queues"]],
        task_ignore_result=True,
        broker_connection_retry_on_startup=True,
        broker_transport_options={"socket_connect_timeout": 2, "socket_timeout": 2},
        task_serializer="json",
        accept_content=["json"],
    )
    maintenance = settings.get("maintenance")
    if maintenance is not None:
        app.conf.beat_schedule = {
            "geo-maintenance-sweep": {
                "task": SWEEP_TASK,
                "schedule": schedule(run_every=float(maintenance["sweep_interval_seconds"])),
                "options": {"queue": "maintenance"},
            }
        }
    return app


class CeleryJobQueue:
    """JobQueue port implementation; the Celery task id is the job id (revocable)."""

    def __init__(self, app: Celery) -> None:
        self._app = app

    def enqueue(self, tenant_id: UUID, job_id: UUID, queue: str) -> None:
        if queue not in QUEUES:
            raise ValueError("unknown queue")
        try:
            self._app.send_task(
                RUN_JOB_TASK,
                args=[str(tenant_id), str(job_id)],
                queue=queue,
                task_id=str(job_id),
                retry=True,
                retry_policy={"max_retries": 1, "interval_start": 0, "interval_max": 0.2},
            )
        except (KombuError, RedisError, OSError) as error:
            raise QueueUnavailableError("broker unavailable") from error

    def cancel(self, tenant_id: UUID, job_id: UUID) -> None:
        try:
            self._app.control.revoke(str(job_id))
        except (KombuError, RedisError, OSError) as error:
            raise QueueUnavailableError("broker unavailable") from error
