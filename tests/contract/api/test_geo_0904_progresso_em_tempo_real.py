"""GEO-0904 HTTP contract: SSE progress of a job with injectable clock and interval."""

import json
from collections.abc import Callable
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.main import app
from apps.api.routes import geo_0901_configurar_redis_worker as jobs
from apps.api.routes import geo_0904_progresso_em_tempo_real as routes
from apps.api.schemas.geo_0904_progresso_em_tempo_real import (
    ERROR_MESSAGES,
    GENERIC_FAILURE_MESSAGE,
    LIFECYCLE_MESSAGES,
    ProgressArtifact,
    progress_message,
)
from contexts.processing.application.geo_0901_job_service import (
    JobRecord,
    JobService,
    JobVersionConflictError,
)
from contexts.processing.domain.job import JobState

pytestmark = pytest.mark.contract_api

PROJECT = uuid4()
OTHER_PROJECT = uuid4()


class Repo:
    def __init__(self) -> None:
        self.rows: dict[UUID, JobRecord] = {}

    def insert(self, record: JobRecord) -> None:
        self.rows[record.job_id] = record

    def get(self, tenant_id: UUID, job_id: UUID) -> JobRecord | None:
        row = self.rows.get(job_id)
        return row if row is not None and row.tenant_id == tenant_id else None

    def find_by_idempotency_key(self, tenant_id: UUID, key: str) -> JobRecord | None:
        return None

    def save(self, record: JobRecord, expected_version: int) -> None:
        current = self.rows.get(record.job_id)
        if current is None or current.version != expected_version:
            raise JobVersionConflictError("conflict")
        self.rows[record.job_id] = record

    def save_transition(
        self, record: JobRecord, expected_version: int, from_state: JobState, reason: str
    ) -> None:
        self.save(record, expected_version)

    def list_lease_expired(self, now: datetime) -> list[JobRecord]:
        return []

    def list_stalled(
        self, states: tuple[str, ...], older_than: datetime, limit: int
    ) -> list[JobRecord]:
        return []


class Queue:
    def enqueue(self, tenant_id: UUID, job_id: UUID, queue: str) -> None:
        return None

    def cancel(self, tenant_id: UUID, job_id: UUID) -> None:
        return None


class Env:
    """Fake clock and sleep; each sleep advances the clock and runs the next scripted step."""

    def __init__(self) -> None:
        self.tenant = "tenant-a"
        self.repo = Repo()
        self.service = JobService(self.repo, Queue())
        self.projects = {("tenant-a", PROJECT), ("tenant-a", OTHER_PROJECT), ("tenant-b", PROJECT)}
        self.now = 0.0
        self.step_seconds = 1.0
        self.steps: list[Callable[[], None]] = []
        self.sleeps = 0
        self.artifacts: list[ProgressArtifact] = []

    def gate(self, tenant: str, organization: str, project_id: UUID) -> bool:
        return (tenant, project_id) in self.projects

    def clock(self) -> float:
        return self.now

    async def sleep(self, seconds: float) -> None:
        self.sleeps += 1
        self.now += self.step_seconds
        if self.steps:
            self.steps.pop(0)()

    def lister(self, tenant_id: UUID, job_id: UUID) -> list[ProgressArtifact]:
        return list(self.artifacts)

    def settings(self, **changes: Any) -> routes.StreamSettings:
        base = routes.StreamSettings(clock=self.clock, sleep=self.sleep)
        return replace(base, **changes)

    def create(self) -> UUID:
        record = self.service.create_job(
            tenant_id=jobs._derive_uuid7("tenant", self.tenant),
            organization_id=jobs._derive_uuid7("organization", "org"),
            project_id=jobs._derive_uuid7("project", str(PROJECT)),
            job_type="noop_check",
            queue="maintenance",
            payload={},
            idempotency_key=f"{PROJECT}:key-{uuid4()}",
        )
        return record.job_id

    def force(self, job_id: UUID, state: str, **changes: Any) -> Callable[[], None]:
        def step() -> None:
            record = self.repo.rows[job_id]
            job = replace(
                record.job,
                state=state,  # type: ignore[arg-type]
                version=record.version + 1,
            )
            self.repo.rows[job_id] = replace(record, job=job, **changes)

        return step


@pytest.fixture
def env(monkeypatch: pytest.MonkeyPatch) -> Env:
    current = Env()

    async def tenant() -> str:
        return current.tenant

    async def principal() -> Principal:
        return Principal("principal", "org")

    overrides = app.dependency_overrides
    monkeypatch.setitem(overrides, get_tenant, tenant)
    monkeypatch.setitem(overrides, get_principal, principal)
    monkeypatch.setitem(overrides, jobs.get_job_service, lambda: current.service)
    monkeypatch.setitem(overrides, jobs.get_project_gate, lambda: current.gate)
    monkeypatch.setitem(overrides, routes.get_artifact_lister, lambda: current.lister)
    monkeypatch.setitem(overrides, routes.get_stream_settings, lambda: current.settings())
    return current


def _settings(monkeypatch: pytest.MonkeyPatch, env: Env, **changes: Any) -> None:
    monkeypatch.setitem(
        app.dependency_overrides, routes.get_stream_settings, lambda: env.settings(**changes)
    )


@pytest.fixture
def client() -> TestClient:
    return TestClient(app, raise_server_exceptions=False)


def _open(
    client: TestClient, job_id: Any, project: UUID = PROJECT, last_event_id: str | None = None
) -> tuple[int, str, dict[str, str]]:
    headers = {} if last_event_id is None else {"Last-Event-ID": last_event_id}
    with client.stream("GET", f"/projects/{project}/jobs/{job_id}/events", headers=headers) as r:
        body = "".join(r.iter_text())
        return r.status_code, body, dict(r.headers)


def _events(body: str) -> list[dict[str, Any]]:
    found = []
    for block in body.split("\n\n"):
        lines = dict(line.split(": ", 1) for line in block.splitlines() if ": " in line)
        if lines.get("event") == "progress":
            found.append({"id": lines["id"], **json.loads(lines["data"])})
    return found


def _succeeding(env: Env, job_id: UUID) -> None:
    env.steps = [
        env.force(job_id, "RUNNING", progress_phase="PREPARING"),
        env.force(job_id, "RUNNING", progress_phase="EXECUTING"),
        env.force(job_id, "RUNNING", progress_phase="COMPOSITING"),
        env.force(job_id, "SUCCEEDED", progress_phase=None),
    ]


def test_requires_server_authentication(client: TestClient) -> None:
    status, _, _ = _open(client, uuid4())
    assert status == 401


def test_one_event_per_version_until_succeeded(env: Env, client: TestClient) -> None:
    job_id = env.create()
    _succeeding(env, job_id)
    status, body, headers = _open(client, job_id)
    assert status == 200
    assert headers["content-type"].startswith("text/event-stream")
    assert headers["cache-control"] == "no-store"
    assert headers["x-accel-buffering"] == "no"
    events = _events(body)
    assert [e["lifecycle"] for e in events] == [
        "pending",
        "preparing",
        "running",
        "compositing",
        "completed",
    ]
    ids = [int(e["id"]) for e in events]
    assert ids == sorted(set(ids)) and len(ids) == 5
    assert ids[-1] == env.repo.rows[job_id].version
    assert set(events[0]) == {
        "id",
        "job_id",
        "state",
        "progress_phase",
        "lifecycle",
        "message",
        "attempts",
        "error_code",
        "artifacts",
        "updated_at",
    }
    assert events[-1]["state"] == "SUCCEEDED"
    assert routes._slots.count("tenant-a") == 0


def test_unchanged_version_is_not_repeated(env: Env, client: TestClient) -> None:
    job_id = env.create()
    env.steps = [lambda: None, lambda: None, env.force(job_id, "SUCCEEDED")]
    _, body, _ = _open(client, job_id)
    assert len(_events(body)) == 2
    assert env.sleeps == 3


def test_last_event_id_does_not_repeat_the_current_version(env: Env, client: TestClient) -> None:
    job_id = env.create()
    current = env.repo.rows[job_id].version
    env.steps = [env.force(job_id, "SUCCEEDED")]
    _, body, _ = _open(client, job_id, last_event_id=str(current))
    events = _events(body)
    assert [e["id"] for e in events] == [str(current + 1)]
    _, again, _ = _open(client, job_id, last_event_id=str(current + 1))
    assert _events(again) == []


def test_invalid_last_event_id_is_ignored(env: Env, client: TestClient) -> None:
    job_id = env.create()
    env.force(job_id, "SUCCEEDED")()
    _, body, _ = _open(client, job_id, last_event_id="abc")
    assert len(_events(body)) == 1


def test_heartbeat_comment_between_events(
    env: Env, client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    job_id = env.create()
    env.step_seconds = 10.0
    _settings(monkeypatch, env, heartbeat_interval=15.0, max_duration=100.0)
    env.steps = [lambda: None] * 3 + [env.force(job_id, "SUCCEEDED")]
    _, body, _ = _open(client, job_id)
    assert ": heartbeat\n\n" in body
    assert body.index(": heartbeat") > body.index("event: progress")
    assert _events(body)[-1]["lifecycle"] == "completed"


def test_closes_at_max_duration(
    env: Env, client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    job_id = env.create()
    _settings(monkeypatch, env, max_duration=5.0)
    status, body, _ = _open(client, job_id)
    assert status == 200
    assert len(_events(body)) == 1
    assert env.sleeps == 5
    assert routes._slots.count("tenant-a") == 0


def test_closes_right_after_the_terminal_event(env: Env, client: TestClient) -> None:
    job_id = env.create()
    env.steps = [env.force(job_id, "FAILED", error_code="UNEXPECTED_ERROR")]
    _, body, _ = _open(client, job_id)
    events = _events(body)
    assert events[-1]["lifecycle"] == "failed"
    assert env.sleeps == 1


def test_other_tenant_project_or_unknown_job_is_404(env: Env, client: TestClient) -> None:
    job_id = env.create()
    assert _open(client, job_id, project=OTHER_PROJECT)[0] == 404
    assert _open(client, job_id, project=uuid4())[0] == 404
    assert _open(client, uuid4())[0] == 404
    env.tenant = "tenant-b"
    assert _open(client, job_id)[0] == 404


def test_503_without_configuration(
    env: Env, client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delitem(app.dependency_overrides, jobs.get_job_service)
    monkeypatch.delenv("GEO_REDIS_URL", raising=False)
    assert _open(client, uuid4())[0] == 503


def test_429_above_the_tenant_limit(env: Env, client: TestClient) -> None:
    job_id = env.create()
    env.force(job_id, "SUCCEEDED")()
    held = [routes._slots.acquire("tenant-a", 5) for _ in range(5)]
    try:
        assert all(held)
        assert _open(client, job_id)[0] == 429
        env.tenant = "tenant-b"
        assert routes._slots.count("tenant-b") == 0
    finally:
        for _ in held:
            routes._slots.release("tenant-a")
    assert routes._slots.count("tenant-a") == 0
    env.tenant = "tenant-a"
    assert _open(client, job_id)[0] == 200


def test_messages_never_expose_internal_detail(env: Env, client: TestClient) -> None:
    leak = "/srv/secret/path Traceback ValueError"
    job_id = env.create()
    env.force(job_id, "FAILED", error_code=leak)()
    _, body, _ = _open(client, job_id)
    event = _events(body)[-1]
    assert event["message"] == GENERIC_FAILURE_MESSAGE
    assert leak not in event["message"]
    for text in [*LIFECYCLE_MESSAGES.values(), *ERROR_MESSAGES.values()]:
        assert "/" not in text and "Traceback" not in text and "Error" not in text
    assert progress_message("failed", "INVALID_JOB") == ERROR_MESSAGES["INVALID_JOB"]
    assert progress_message("completed", "INVALID_JOB") == LIFECYCLE_MESSAGES["completed"]


def test_available_artifacts_are_listed_without_urls(env: Env, client: TestClient) -> None:
    job_id = env.create()
    artifact = ProgressArtifact(role="output", artifact_id=uuid4())
    env.artifacts = [artifact]
    env.force(job_id, "SUCCEEDED")()
    _, body, _ = _open(client, job_id)
    event = _events(body)[-1]
    assert event["artifacts"] == [{"role": "output", "artifact_id": str(artifact.artifact_id)}]
    assert "uri" not in body.lower() and "url" not in body.lower()


def test_artifact_listing_failure_does_not_break_the_stream(
    env: Env, client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    job_id = env.create()
    env.force(job_id, "SUCCEEDED")()

    def broken(tenant_id: UUID, job: UUID) -> list[ProgressArtifact]:
        raise OSError("postgres://user:pw@db.internal/geo")

    monkeypatch.setitem(app.dependency_overrides, routes.get_artifact_lister, lambda: broken)
    _, body, _ = _open(client, job_id)
    assert _events(body)[-1]["artifacts"] == []
    assert "db.internal" not in body


def test_openapi_documents_the_events_route() -> None:
    document = app.openapi()
    published = Path(__file__).resolve().parents[3] / "openapi.json"
    assert document == json.loads(published.read_text(encoding="utf-8"))
    for prefix in ("", "/api/v1", "/v1"):
        operation = document["paths"][f"{prefix}/projects/{{project_id}}/jobs/{{job_id}}/events"]
        responses = operation["get"]["responses"]
        assert "text/event-stream" in responses["200"]["content"]
        assert {"401", "404", "429", "503"} <= set(responses)
