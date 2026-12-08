"""GEO-0901: job service and noop_check worker over in-memory fakes (no Redis, no Postgres)."""

import ast
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID

import pytest
from celery import Celery

from contexts.processing.application.geo_0901_job_service import (
    QUEUES,
    ExecutionPhase,
    IdempotencyConflictError,
    JobNotFoundError,
    JobRecord,
    JobService,
    JobVersionConflictError,
    QueueUnavailableError,
    RetryNotAllowedError,
    new_uuid7,
)
from contexts.processing.domain.job import JOB_STATES, PROGRESS_PHASES, JobState, lifecycle_label
from contexts.processing.domain.job_state_machine import InvalidTransitionError
from workers.main import (
    HANDLERS,
    LOST,
    NOOP_CHECKPOINTS,
    SKIPPED,
    JobContext,
    StepHook,
    execute_job,
)

pytestmark = pytest.mark.unit

T0 = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
TENANT, OTHER_TENANT, ORG = new_uuid7(), new_uuid7(), new_uuid7()
ROOT = Path(__file__).resolve().parents[3]


class FakeRepository:
    def __init__(self) -> None:
        self.rows: dict[UUID, JobRecord] = {}
        self.history: list[tuple[JobState, JobState, str, int]] = []

    def insert(self, record: JobRecord) -> None:
        self.rows[record.job_id] = record

    def get(self, tenant_id: UUID, job_id: UUID) -> JobRecord | None:
        row = self.rows.get(job_id)
        return row if row is not None and row.tenant_id == tenant_id else None

    def find_by_idempotency_key(self, tenant_id: UUID, idempotency_key: str) -> JobRecord | None:
        for row in self.rows.values():
            if row.tenant_id == tenant_id and row.job.idempotency_key == idempotency_key:
                return row
        return None

    def save(self, record: JobRecord, expected_version: int) -> None:
        current = self.rows.get(record.job_id)
        if current is None or current.version != expected_version:
            raise JobVersionConflictError("stale")
        self.rows[record.job_id] = record

    def save_transition(
        self, record: JobRecord, expected_version: int, from_state: JobState, reason: str
    ) -> None:
        self.save(record, expected_version)
        self.history.append((from_state, record.state, reason, record.version))

    def list_lease_expired(self, now: datetime) -> list[JobRecord]:
        return [
            r
            for r in self.rows.values()
            if r.state in ("RUNNING", "CANCEL_REQUESTED")
            and r.lease_expires_at is not None
            and r.lease_expires_at <= now
        ]

    def list_stalled(
        self, states: tuple[str, ...], older_than: datetime, limit: int
    ) -> list[JobRecord]:
        rows = [
            r for r in self.rows.values() if r.state in states and r.job.updated_at <= older_than
        ]
        return sorted(rows, key=lambda r: r.job.updated_at)[:limit]


@dataclass
class FakeQueue:
    sent: list[tuple[UUID, str]] = field(default_factory=list)
    revoked: list[UUID] = field(default_factory=list)
    down: bool = False

    def enqueue(self, tenant_id: UUID, job_id: UUID, queue: str) -> None:
        if self.down:
            raise QueueUnavailableError("down")
        self.sent.append((job_id, queue))

    def cancel(self, tenant_id: UUID, job_id: UUID) -> None:
        if self.down:
            raise QueueUnavailableError("down")
        self.revoked.append(job_id)


def make() -> tuple[JobService, FakeRepository, FakeQueue]:
    repo, queue = FakeRepository(), FakeQueue()
    return JobService(repo, queue), repo, queue


def create(
    service: JobService,
    key: str = "key-00000001",
    job_type: str = "noop_check",
    tenant: UUID = TENANT,
    **kwargs: int,
) -> JobRecord:
    return service.create_job(
        tenant_id=tenant,
        organization_id=ORG,
        project_id=None,
        job_type=job_type,
        queue="cpu",
        payload={"a": 1},
        idempotency_key=key,
        now=T0,
        **kwargs,
    )


def test_queues_are_constants_per_workload() -> None:
    assert QUEUES == ("cpu", "gpu", "export", "analysis", "maintenance")


def test_create_persists_then_queues_and_replays_idempotently() -> None:
    service, repo, queue = make()
    record = create(service)
    assert record.state == "QUEUED"
    assert repo.rows[record.job_id].state == "QUEUED"
    assert queue.sent == [(record.job_id, "cpu")]
    assert create(service).job_id == record.job_id
    assert len(queue.sent) == 1
    with pytest.raises(IdempotencyConflictError):
        create(service, job_type="other_type")


def test_broker_down_keeps_authoritative_state() -> None:
    service, repo, queue = make()
    queue.down = True
    record = create(service)
    assert repo.rows[record.job_id].state == "QUEUED"
    queue.down = False
    service.republish(TENANT, record.job_id)
    assert queue.sent == [(record.job_id, "cpu")]


def test_tenant_isolation() -> None:
    service, _, _ = make()
    record = create(service)
    with pytest.raises(JobNotFoundError):
        service.get_status(OTHER_TENANT, record.job_id)
    with pytest.raises(JobNotFoundError):
        service.request_cancel(OTHER_TENANT, record.job_id)
    assert create(service, tenant=OTHER_TENANT).job_id != record.job_id


def test_cancel_before_start_cancels_and_worker_skips() -> None:
    service, _, queue = make()
    record = create(service)
    assert service.request_cancel(TENANT, record.job_id, T0).state == "CANCELLED"
    assert queue.revoked == [record.job_id]
    assert execute_job(service, TENANT, record.job_id, "w1", now=lambda: T0) == SKIPPED
    assert service.request_cancel(TENANT, record.job_id, T0).state == "CANCELLED"


def test_worker_runs_noop_check_to_succeeded() -> None:
    service, repo, _ = make()
    record = create(service)
    checkpoints: list[str] = []
    assert (
        execute_job(
            service, TENANT, record.job_id, "w1", step_hook=checkpoints.append, now=lambda: T0
        )
        == "SUCCEEDED"
    )
    assert tuple(checkpoints) == NOOP_CHECKPOINTS
    done = repo.rows[record.job_id]
    assert (done.attempts, done.worker_id, done.completion_disposition) == (1, None, "NORMAL")


def test_cancel_during_run_is_confirmed_by_the_executor() -> None:
    service, repo, _ = make()
    record = create(service)

    def hook(checkpoint: str) -> None:
        if checkpoint == "BEFORE_MODEL_LOAD":
            service.request_cancel(TENANT, record.job_id, T0)
            assert repo.rows[record.job_id].state == "CANCEL_REQUESTED"

    assert execute_job(service, TENANT, record.job_id, "w1", step_hook=hook, now=lambda: T0) == (
        "CANCELLED"
    )


def test_retry_only_after_failure_until_max_attempts() -> None:
    service, repo, queue = make()
    record = create(service, job_type="unknown_type", max_attempts=2)
    with pytest.raises(RetryNotAllowedError):
        service.retry(TENANT, record.job_id, T0)
    assert execute_job(service, TENANT, record.job_id, "w1", now=lambda: T0) == "FAILED"
    assert repo.rows[record.job_id].error_code == "UNSUPPORTED_JOB_TYPE"
    retried = service.retry(TENANT, record.job_id, T0)
    assert (retried.state, retried.attempts, retried.error_code) == ("QUEUED", 1, None)
    assert len(queue.sent) == 2
    assert repo.history[-1] == ("FAILED", "QUEUED", "retry", retried.version)
    assert execute_job(service, TENANT, record.job_id, "w1", now=lambda: T0) == "FAILED"
    assert repo.rows[record.job_id].attempts == 2
    with pytest.raises(RetryNotAllowedError):
        service.retry(TENANT, record.job_id, T0)


def test_expire_leases_times_out_running_jobs() -> None:
    service, repo, _ = make()
    record = create(service, timeout_seconds=60)
    running = service.start(TENANT, record.job_id, "w1", T0)
    assert running is not None and running.lease_expires_at == T0 + timedelta(seconds=60)
    assert service.expire_leases(T0 + timedelta(seconds=59)) == []
    expired = service.expire_leases(T0 + timedelta(seconds=60))
    assert [r.state for r in expired] == ["TIMED_OUT"]
    assert repo.rows[record.job_id].worker_id is None
    retried = service.retry(TENANT, record.job_id, T0)
    assert retried.state == "QUEUED"
    assert repo.history[-1] == ("TIMED_OUT", "QUEUED", "retry", retried.version)


@pytest.mark.parametrize(
    ("worker", "elapsed", "terminal", "result"),
    [
        ("w1", 10, False, "RENEWED"),
        ("other", 10, False, "LOST"),
        ("w1", 60, False, "LOST"),
        ("w1", 10, True, "LOST"),
    ],
)
def test_renew_lease_requires_an_active_owner(
    worker: str, elapsed: int, terminal: bool, result: str
) -> None:
    service, repo, _ = make()
    record = create(service, timeout_seconds=60)
    assert service.start(TENANT, record.job_id, "w1", T0)
    if terminal:
        service.finish_success(TENANT, record.job_id, T0)
    before = repo.rows[record.job_id]
    history = list(repo.history)
    assert (
        service.renew_lease(TENANT, record.job_id, worker, T0 + timedelta(seconds=elapsed))
        == result
    )
    after = repo.rows[record.job_id]
    if result == "RENEWED":
        assert after.state == "RUNNING"
        assert after.lease_expires_at == T0 + timedelta(seconds=elapsed + 60)
        assert after.version == before.version + 1
        with pytest.raises(JobVersionConflictError):
            repo.save(before, before.version)
    else:
        assert after == before
    assert repo.history == history


def test_worker_stops_on_expired_lease() -> None:
    service, repo, _ = make()
    record = create(service, timeout_seconds=1)
    times = iter((T0, T0 + timedelta(seconds=1)))
    assert execute_job(service, TENANT, record.job_id, "w1", now=lambda: next(times)) == LOST
    assert repo.rows[record.job_id].state == "RUNNING"
    assert [target for _, target, _, _ in repo.history] == ["QUEUED", "RUNNING"]


def test_handler_gets_payload_and_records_phases_without_leaking_it(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    service, repo, _ = make()
    secret = "internal-job-note"
    payload = {"nested": {"note": secret}}
    record = service.create_job(
        tenant_id=TENANT,
        organization_id=ORG,
        project_id=None,
        job_type="test_handler",
        queue="cpu",
        payload=payload,
        idempotency_key="key-00000001",
        now=T0,
    )
    payload["nested"]["note"] = "changed after submission"
    assert "payload=" not in repr(record) and secret not in repr(record)

    phases: list[ExecutionPhase] = ["PREPARING", "EXECUTING", "COMPOSITING", "PUBLISHING"]
    seen: list[str | None] = []

    def handler(ctx: JobContext, checkpoint: StepHook) -> None:
        assert (ctx.tenant_id, ctx.job_id, ctx.worker_id) == (TENANT, record.job_id, "w1")
        assert ctx.payload == {"nested": {"note": secret}}
        assert "payload=" not in repr(ctx) and secret not in repr(ctx)
        checkpoint("BEFORE_DOWNLOAD")
        for phase in phases:
            ctx.set_phase(phase)
            seen.append(repo.rows[ctx.job_id].progress_phase)
        raise RuntimeError(secret)

    monkeypatch.setitem(HANDLERS, "test_handler", handler)
    assert execute_job(service, TENANT, record.job_id, "w1", now=lambda: T0) == "FAILED"
    assert seen == phases
    assert [entry[:2] for entry in repo.history] == [
        ("PENDING", "QUEUED"),
        ("QUEUED", "RUNNING"),
        ("RUNNING", "RUNNING"),
        ("RUNNING", "RUNNING"),
        ("RUNNING", "RUNNING"),
        ("RUNNING", "FAILED"),
    ]
    assert repo.rows[record.job_id].error_code == "UNEXPECTED_ERROR"
    assert secret not in repr(repo.history)
    assert secret not in caplog.text


def test_late_worker_cannot_overwrite_timed_out_job() -> None:
    service, repo, _ = make()
    record = create(service, timeout_seconds=1)
    service.start(TENANT, record.job_id, "w1", T0)
    service.expire_leases(T0 + timedelta(seconds=5))
    with pytest.raises(InvalidTransitionError):
        service.finish_success(TENANT, record.job_id, T0)
    assert repo.rows[record.job_id].state == "TIMED_OUT"
    assert [target for _, target, _, _ in repo.history] == ["QUEUED", "RUNNING", "TIMED_OUT"]


def test_stale_version_is_a_clear_conflict() -> None:
    service, repo, _ = make()
    record = create(service)
    with pytest.raises(JobVersionConflictError):
        repo.save(record, record.version - 1)


@pytest.mark.parametrize("layer", ["domain", "application"])
def test_domain_and_application_do_not_import_celery_or_redis(layer: str) -> None:
    for path in (ROOT / "contexts/processing" / layer).glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            names = (
                [a.name for a in node.names]
                if isinstance(node, ast.Import)
                else [node.module or ""]
                if isinstance(node, ast.ImportFrom)
                else []
            )
            assert not any(n.split(".")[0] in {"celery", "redis", "kombu"} for n in names), path


def test_celery_app_declares_workload_queues_as_kombu_queues() -> None:
    from kombu import Queue

    from workers.main import load_redis_adapter

    app = load_redis_adapter().build_celery_app("redis://127.0.0.1:6379/0")
    declared = app.conf.task_queues
    assert all(isinstance(queue, Queue) for queue in declared)
    assert [queue.name for queue in declared] == list(QUEUES)
    assert set(app.amqp.queues) == set(QUEUES)  # Celery builds its queue map without a broker


def _pending(repo: FakeRepository, service: JobService) -> JobRecord:
    queued = create(service)
    pending = replace(queued, job=replace(queued.job, state="PENDING", version=queued.version + 1))
    repo.rows[queued.job_id] = pending
    return pending


def test_recover_stalled_moves_pending_to_queued_and_republishes() -> None:
    service, repo, queue = make()
    pending = _pending(repo, service)
    queue.sent.clear()
    summary = service.recover_stalled(T0 + timedelta(seconds=61))
    assert (summary.recovered, summary.republished, summary.expired) == (1, 0, 0)
    assert repo.rows[pending.job_id].state == "QUEUED"
    assert repo.rows[pending.job_id].version == pending.version + 1
    assert queue.sent == [(pending.job_id, "cpu")]


def test_recover_stalled_republishes_stalled_queued() -> None:
    service, repo, queue = make()
    record = create(service)
    queue.sent.clear()
    summary = service.recover_stalled(T0 + timedelta(seconds=60))
    assert (summary.recovered, summary.republished) == (0, 1)
    assert repo.rows[record.job_id].version == record.version
    assert queue.sent == [(record.job_id, "cpu")]


def test_recover_stalled_ignores_recent_jobs() -> None:
    service, repo, queue = make()
    _pending(repo, service)
    create(service, key="key-00000002")
    queue.sent.clear()
    summary = service.recover_stalled(T0 + timedelta(seconds=59))
    assert (summary.recovered, summary.republished, summary.expired) == (0, 0, 0)
    assert queue.sent == []


def test_recover_stalled_skips_version_conflict() -> None:
    service, repo, queue = make()
    pending = _pending(repo, service)
    queue.sent.clear()
    original_save = repo.save
    history_before = repo.history.copy()

    def racing_save(record: JobRecord, expected_version: int) -> None:
        repo.rows[pending.job_id] = replace(
            pending, job=replace(pending.job, version=pending.version + 5)
        )
        original_save(record, expected_version)

    repo.save = racing_save  # type: ignore[method-assign]
    summary = service.recover_stalled(T0 + timedelta(seconds=120))
    assert summary.recovered == 0
    assert queue.sent == []
    assert repo.history == history_before


def test_recover_stalled_respects_limit_and_expires_leases() -> None:
    service, repo, queue = make()
    create(service, key="key-00000001")
    create(service, key="key-00000002")
    leased = create(service, key="key-00000003", timeout_seconds=1)
    service.start(TENANT, leased.job_id, "w1", T0)
    queue.sent.clear()
    summary = service.recover_stalled(T0 + timedelta(seconds=120), limit=1)
    assert (summary.republished, summary.expired) == (1, 1)
    assert repo.rows[leased.job_id].state == "TIMED_OUT"


def test_beat_schedule_uses_celery_objects_without_broker() -> None:
    from celery.schedules import schedule

    from workers.main import build_worker_app

    app = build_worker_app_for_test(build_worker_app)
    entry = app.conf.beat_schedule["geo-maintenance-sweep"]
    assert entry["task"] == "geo.processing.maintenance_sweep"
    assert isinstance(entry["schedule"], schedule)
    assert entry["schedule"].run_every.total_seconds() == 60  # type: ignore[attr-defined]
    assert entry["options"] == {"queue": "maintenance"}
    assert "geo.processing.maintenance_sweep" in app.tasks


def build_worker_app_for_test(factory: Callable[[], Celery]) -> Celery:
    import os

    previous = os.environ.get("GEO_REDIS_URL")
    os.environ["GEO_REDIS_URL"] = "redis://127.0.0.1:6379/0"
    try:
        return factory()
    finally:
        if previous is None:
            del os.environ["GEO_REDIS_URL"]
        else:
            os.environ["GEO_REDIS_URL"] = previous


# Columns: absent phase, PREPARING, EXECUTING, COMPOSITING, PUBLISHING, CANCELLING.
_LABEL_PHASES = (None, "PREPARING", "EXECUTING", "COMPOSITING", "PUBLISHING", "CANCELLING")
_LABEL_CASES: dict[JobState, tuple[str, ...]] = {
    "PENDING": ("pending",) * 6,
    "QUEUED": ("pending",) * 6,
    "BLOCKED": ("pending",) * 6,
    "RUNNING": ("running", "preparing", "running", "compositing", "publishing", "running"),
    "CANCEL_REQUESTED": ("running",) * 6,
    "SUCCEEDED": ("completed",) * 6,
    "FAILED": ("failed",) * 6,
    "TIMED_OUT": ("failed",) * 6,
    "CANCELLED": ("cancelled",) * 6,
}


@pytest.mark.parametrize("state", _LABEL_CASES)
def test_lifecycle_label_table(state: JobState) -> None:
    assert set(_LABEL_CASES) == JOB_STATES
    assert set(_LABEL_PHASES) == {None, *PROGRESS_PHASES}
    assert tuple(lifecycle_label(state, phase) for phase in _LABEL_PHASES) == _LABEL_CASES[state]


@pytest.mark.parametrize("mode", ["no-root", "collect", "fail"])
def test_maintenance_collection_preserves_job_recovery(
    mode: str, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    from unittest.mock import ANY, MagicMock

    from contexts.processing.application.geo_0901_job_service import SweepSummary
    from workers import main as worker

    service = MagicMock()
    service.recover_stalled.return_value = SweepSummary(recovered=1, republished=2, expired=3)
    collector = MagicMock()
    collector.collect_expired.return_value = {
        "examined": 10,
        "deleted": 3,
        "already_missing": 1,
        "held": 2,
        "skipped_unproven": 3,
        "failed": 1,
    }
    factory = MagicMock(return_value=collector)
    monkeypatch.setattr(worker, "build_service", lambda app: service)
    monkeypatch.setattr(worker, "build_preview_collector", factory)
    monkeypatch.delenv("GEO_MOSAIC_ROOT", raising=False)
    monkeypatch.setenv("GEO_JOB_ARTIFACT_RETENTION_DAYS", "17")
    if mode == "no-root":
        monkeypatch.delenv("GEO_JOB_ARTIFACT_ROOT", raising=False)
    else:
        monkeypatch.setenv("GEO_JOB_ARTIFACT_ROOT", "/opaque-artifact-root")
    if mode == "fail":
        collector.collect_expired.side_effect = RuntimeError("/opaque-artifact-root/private")

    app = build_worker_app_for_test(worker.build_worker_app)
    sweep = app.tasks["geo.processing.maintenance_sweep"]
    result = sweep.run()
    settings = worker.load_redis_adapter().load_worker_config()["maintenance"]
    limit = int(settings["sweep_limit"])
    service.recover_stalled.assert_called_once_with(
        stalled_after_seconds=int(settings["stalled_after_seconds"]), limit=limit
    )
    assert {key: result[key] for key in ("recovered", "republished", "expired")} == {
        "recovered": 1,
        "republished": 2,
        "expired": 3,
    }
    if mode == "no-root":
        factory.assert_not_called()
        assert result["artifacts_skipped"] == 1 and result["artifacts_failed"] == 0
    else:
        factory.assert_called_once_with("/opaque-artifact-root")
        collector.collect_expired.assert_called_once_with(ANY, 17, limit=limit)
    if mode == "collect":
        assert {key: result[key] for key in result if key.startswith("artifacts_")} == {
            "artifacts_deleted": 3,
            "artifacts_held": 2,
            "artifacts_failed": 1,
            "artifacts_skipped": 4,
        }
    if mode == "fail":
        assert result["artifacts_failed"] == 1 and result["artifacts_deleted"] == 0
        assert "RuntimeError" in caplog.text and "/opaque-artifact-root" not in caplog.text


@pytest.mark.parametrize(
    ("job_type", "same_project", "state", "refs", "unreferenced"),
    [
        ("noop_check", True, "SUCCEEDED", (False, False), None),
        ("prepare_preview", False, "SUCCEEDED", (False, False), None),
        ("prepare_preview", True, "SUCCEEDED", (False, False), True),
        ("prepare_preview", True, "FAILED", (True, False), False),
        ("prepare_preview", True, "TIMED_OUT", (False, True), False),
        ("prepare_preview", True, "CANCELLED", None, None),
        ("prepare_preview", True, "RUNNING", (False, False), None),
    ],
)
def test_preview_reference_verifier(
    job_type: str,
    same_project: bool,
    state: str,
    refs: tuple[bool, bool] | None,
    unreferenced: bool | None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from unittest.mock import MagicMock

    from contexts.storage.application.geo_0903_persistir_artefatos_de_job import JobArtifactRecord
    from workers import main as worker

    project, job_id = new_uuid7(), new_uuid7()
    artifact = JobArtifactRecord(
        new_uuid7(),
        TENANT,
        project,
        job_id,
        "mask",
        "MASK",
        "artifact://opaque/object",
        "a" * 64,
        5,
        "image/png",
        "RESTRICTED",
        T0,
    )
    job = MagicMock(job_type=job_type, state=state)
    job.job.project_id = project if same_project else new_uuid7()
    jobs = MagicMock()
    jobs.get.return_value = job
    monkeypatch.setattr(worker, "ProcessingJobRepository", lambda transactions: jobs)
    transactions = MagicMock()
    connection = transactions.transaction.return_value.__enter__.return_value
    connection.execute.return_value.fetchone.return_value = refs

    proof = worker.PreviewReferenceVerifier(transactions).verify(artifact)
    jobs.get.assert_called_once_with(TENANT, job_id)
    assert (None if proof is None else proof.unreferenced) is unreferenced
    if job_type == "prepare_preview" and same_project and state != "RUNNING":
        transactions.transaction.assert_called_once_with("local")
        query, params = connection.execute.call_args.args
        assert all(
            name in query
            for name in ("job_artifact", "processing_job", "run_artifact", "run_registry")
        )
        assert params == {
            "tenant": TENANT,
            "job_id": job_id,
            "artifact_id": artifact.artifact_id,
            "uri": artifact.storage_uri,
        }
    else:
        transactions.transaction.assert_not_called()
