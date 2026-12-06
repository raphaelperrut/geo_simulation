"""GEO-0901 HTTP contract: create, status, cancel and retry of jobs (lote 1b-ii)."""

import json
import os
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.main import app
from apps.api.routes import geo_0901_configurar_redis_worker as routes
from apps.api.routes import geo_0904_progresso_em_tempo_real as progress_routes
from contexts.processing.application.geo_0901_job_service import (
    JobRecord,
    JobService,
    JobVersionConflictError,
    QueueUnavailableError,
)
from contexts.processing.domain.job import JobState

pytestmark = pytest.mark.contract_api

PROJECT = uuid4()
OTHER_PROJECT = uuid4()
KEY = "key-12345678"
BODY: dict[str, Any] = {"job_type": "noop_check", "payload": {"n": 1}}
REDIS_SECRET = "redis://" + "user" + ":" + "SECRETPASS" + "@broker.internal:6379/0"


class Repo:
    def __init__(self) -> None:
        self.rows: dict[UUID, JobRecord] = {}
        self.down = False

    def _check(self) -> None:
        if self.down:
            raise OSError("postgres://" + "user" + ":" + "SECRETPASS" + "@db.internal/geo")

    def insert(self, record: JobRecord) -> None:
        self._check()
        self.rows[record.job_id] = record

    def get(self, tenant_id: UUID, job_id: UUID) -> JobRecord | None:
        self._check()
        row = self.rows.get(job_id)
        return row if row is not None and row.tenant_id == tenant_id else None

    def find_by_idempotency_key(self, tenant_id: UUID, key: str) -> JobRecord | None:
        self._check()
        for row in self.rows.values():
            if row.tenant_id == tenant_id and row.job.idempotency_key == key:
                return row
        return None

    def save(self, record: JobRecord, expected_version: int) -> None:
        self._check()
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
    def __init__(self) -> None:
        self.sent: list[tuple[UUID, str]] = []
        self.down = False

    def enqueue(self, tenant_id: UUID, job_id: UUID, queue: str) -> None:
        if self.down:
            raise QueueUnavailableError("broker unavailable")
        self.sent.append((job_id, queue))

    def cancel(self, tenant_id: UUID, job_id: UUID) -> None:
        if self.down:
            raise QueueUnavailableError("broker unavailable")


class Env:
    def __init__(self) -> None:
        self.tenant = "tenant-a"
        self.repo = Repo()
        self.queue = Queue()
        self.service = JobService(self.repo, self.queue)
        self.projects: set[tuple[str, UUID]] = {
            ("tenant-a", PROJECT),
            ("tenant-a", OTHER_PROJECT),
            ("tenant-b", PROJECT),
        }

    def gate(self, tenant: str, organization: str, project_id: UUID) -> bool:
        return (tenant, project_id) in self.projects


@pytest.fixture
def env(monkeypatch: pytest.MonkeyPatch) -> Env:
    current = Env()

    async def tenant() -> str:
        return current.tenant

    async def principal() -> Principal:
        return Principal("principal", "org")

    monkeypatch.setitem(app.dependency_overrides, get_tenant, tenant)
    monkeypatch.setitem(app.dependency_overrides, get_principal, principal)
    monkeypatch.setitem(app.dependency_overrides, routes.get_job_service, lambda: current.service)
    monkeypatch.setitem(app.dependency_overrides, routes.get_project_gate, lambda: current.gate)
    return current


@pytest.fixture
def client() -> TestClient:
    return TestClient(app, raise_server_exceptions=False)


def _post(
    client: TestClient,
    body: Any = None,
    *,
    project: UUID = PROJECT,
    key: str | None = KEY,
) -> Any:
    headers = {} if key is None else {"Idempotency-Key": key}
    return client.post(
        f"/projects/{project}/jobs", json=BODY if body is None else body, headers=headers
    )


def _get(client: TestClient, job_id: str, project: UUID = PROJECT) -> Any:
    return client.get(f"/projects/{project}/jobs/{job_id}")


def _action(client: TestClient, job_id: str, action: str, project: UUID = PROJECT) -> Any:
    return client.post(f"/projects/{project}/jobs/{job_id}/{action}")


def _force(env: Env, job_id: str, state: str, **changes: Any) -> None:
    record = env.repo.rows[UUID(job_id)]
    job = replace(
        record.job,
        state=state,  # type: ignore[arg-type]
        version=record.version + 1,
    )
    env.repo.rows[record.job_id] = replace(record, job=job, **changes)


def test_requires_server_authentication(client: TestClient) -> None:
    job = uuid4()
    assert _post(client).status_code == 401
    assert _get(client, str(job)).status_code == 401
    assert _action(client, str(job), "cancel").status_code == 401
    assert _action(client, str(job), "retry").status_code == 401


def test_create_returns_202_without_echoing_payload(env: Env, client: TestClient) -> None:
    response = _post(client)
    assert response.status_code == 202
    data = response.json()
    assert set(data) == {"job_id", "state", "progress_phase"}
    assert data["state"] == "QUEUED"
    assert data["progress_phase"] is None
    assert UUID(data["job_id"]).version == 7
    assert env.queue.sent == [(UUID(data["job_id"]), "maintenance")]


def test_tenant_comes_from_auth_and_never_from_the_body(env: Env, client: TestClient) -> None:
    response = _post(client, {**BODY, "tenant_id": str(uuid4())})
    assert response.status_code == 422
    created = _post(client)
    row = env.repo.rows[UUID(created.json()["job_id"])]
    assert row.tenant_id == routes._derive_uuid7("tenant", "tenant-a")
    assert row.queue == "maintenance"


def test_status_and_sse_omit_persisted_payload(env: Env) -> None:
    private_note = "internal-job-note"
    record = env.service.create_job(
        tenant_id=routes._derive_uuid7("tenant", env.tenant),
        organization_id=routes._derive_uuid7("organization", "org"),
        project_id=routes._derive_uuid7("project", str(PROJECT)),
        job_type="noop_check",
        queue="maintenance",
        payload={"note": private_note},
        idempotency_key=KEY,
    )
    for output in (routes._status(record).model_dump_json(), progress_routes._event(record, [])):
        assert '"payload"' not in output and private_note not in output


def test_get_shows_state_phase_and_lifecycle_separately(env: Env, client: TestClient) -> None:
    job_id = _post(client).json()["job_id"]
    response = _get(client, job_id)
    assert response.status_code == 200
    data = response.json()
    assert set(data) == {
        "job_id",
        "state",
        "progress_phase",
        "lifecycle",
        "attempts",
        "max_attempts",
        "error_code",
        "created_at",
        "updated_at",
    }
    assert (data["state"], data["progress_phase"], data["attempts"]) == ("QUEUED", None, 0)
    assert data["lifecycle"] == "pending"
    assert data["max_attempts"] == 3
    _force(env, job_id, "RUNNING", progress_phase="EXECUTING")
    running = _get(client, job_id).json()
    assert (running["state"], running["progress_phase"], running["lifecycle"]) == (
        "RUNNING",
        "EXECUTING",
        "running",
    )


def test_isolation_between_tenants_and_projects_is_a_uniform_404(
    env: Env, client: TestClient
) -> None:
    job_id = _post(client).json()["job_id"]
    env.tenant = "tenant-b"
    missing = _get(client, str(uuid4()))
    foreign = _get(client, job_id)
    assert foreign.status_code == missing.status_code == 404
    assert foreign.json().keys() == missing.json().keys()
    assert _action(client, job_id, "cancel").status_code == 404
    assert _action(client, job_id, "retry").status_code == 404
    env.tenant = "tenant-a"
    assert _get(client, job_id, OTHER_PROJECT).status_code == 404
    assert _action(client, job_id, "cancel", OTHER_PROJECT).status_code == 404
    unknown_project = uuid4()
    assert _get(client, job_id, unknown_project).status_code == 404
    assert _post(client, project=unknown_project).status_code == 404
    env.tenant = "tenant-b"
    assert _post(client, project=OTHER_PROJECT).status_code == 404
    assert _get(client, job_id).status_code == 404
    assert _get(client, job_id).status_code != 403
    assert env.repo.rows[UUID(job_id)].state == "QUEUED"


def test_idempotency_replay_and_conflict_are_scoped_to_tenant_and_project(
    env: Env, client: TestClient
) -> None:
    first = _post(client)
    replay = _post(client)
    assert replay.status_code == 202
    assert replay.json()["job_id"] == first.json()["job_id"]
    assert len(env.repo.rows) == 1
    assert _post(client, {**BODY, "payload": {"n": 2}}).status_code == 409
    other_project = _post(client, project=OTHER_PROJECT)
    assert other_project.json()["job_id"] != first.json()["job_id"]
    env.tenant = "tenant-b"
    other_tenant = _post(client)
    assert other_tenant.status_code == 202
    assert other_tenant.json()["job_id"] != first.json()["job_id"]
    assert len(env.repo.rows) == 3


@pytest.mark.parametrize("key", ["short", "has space 123", "x" * 129, "bad/key/12345"])
def test_idempotency_key_is_required_and_validated(env: Env, client: TestClient, key: str) -> None:
    assert _post(client, key=None).status_code == 422
    assert _post(client, key=key).status_code == 422
    assert env.repo.rows == {}


@pytest.mark.parametrize(
    "body",
    [
        {"job_type": "<script>evil</script>", "payload": {}},
        {"job_type": "NOOP_CHECK", "payload": {}},
        {"job_type": "noop_check ", "payload": {}},
        {"payload": {}},
        {"job_type": "noop_check", "payload": {"unknown": 1}},
        {"job_type": "noop_check", "payload": {"n": "1"}},
        {"job_type": "noop_check", "payload": [1]},
        {"job_type": "noop_check", "queue": "gpu"},
    ],
)
def test_job_type_and_payload_outside_the_server_allowlist_are_422(
    env: Env, client: TestClient, body: dict[str, Any]
) -> None:
    response = _post(client, body)
    assert response.status_code == 422
    assert "script" not in response.text and "evil" not in response.text
    assert env.repo.rows == {}


def test_large_payload_and_non_json_are_rejected(env: Env, client: TestClient) -> None:
    large = _post(client, {"job_type": "noop_check", "payload": {"note": "x" * 17_000}})
    assert large.status_code == 413
    huge = client.post(
        f"/projects/{PROJECT}/jobs",
        content=b'{"job_type":"noop_check","payload":{"note":"' + b"x" * 200_000 + b'"}}',
        headers={"Idempotency-Key": KEY, "Content-Type": "application/json"},
    )
    assert huge.status_code == 413
    text = client.post(
        f"/projects/{PROJECT}/jobs",
        content=b"job_type: noop_check",
        headers={"Idempotency-Key": KEY, "Content-Type": "application/x-yaml"},
    )
    assert text.status_code == 415
    broken = client.post(
        f"/projects/{PROJECT}/jobs",
        content=b"{not json",
        headers={"Idempotency-Key": KEY, "Content-Type": "application/json"},
    )
    assert broken.status_code == 422
    assert env.repo.rows == {}


def test_broker_down_still_answers_202_with_the_job_stored_as_queued(
    env: Env, client: TestClient
) -> None:
    env.queue.down = True
    response = _post(client)
    assert response.status_code == 202
    assert response.json()["state"] == "QUEUED"
    job_id = UUID(response.json()["job_id"])
    assert env.repo.rows[job_id].state == "QUEUED"
    env.queue.down = False
    again = _post(client)
    assert again.json()["job_id"] == str(job_id)
    assert len(env.repo.rows) == 1
    assert env.queue.sent == []


def test_cancel_unstarted_running_and_terminal(env: Env, client: TestClient) -> None:
    queued = _post(client).json()["job_id"]
    cancelled = _action(client, queued, "cancel")
    assert cancelled.status_code == 202
    assert cancelled.json()["state"] == "CANCELLED"
    assert _action(client, queued, "cancel").status_code == 409
    running = _post(client, key="key-87654321").json()["job_id"]
    _force(
        env, running, "RUNNING", worker_id="w1", lease_expires_at=datetime(2999, 1, 1, tzinfo=UTC)
    )
    requested = _action(client, running, "cancel")
    assert requested.status_code == 202
    assert requested.json()["state"] == "CANCEL_REQUESTED"
    assert requested.json()["progress_phase"] == "CANCELLING"
    assert _action(client, running, "cancel").status_code == 202
    for index, state in enumerate(("SUCCEEDED", "FAILED", "TIMED_OUT")):
        job_id = _post(client, key=f"terminal-{index}-key").json()["job_id"]
        _force(env, job_id, state)
        assert _action(client, job_id, "cancel").status_code == 409


def test_cancel_and_retry_lost_race_are_409(
    env: Env, client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    job_id = _post(client).json()["job_id"]
    other = _post(client, key="key-other-1234").json()["job_id"]
    _force(env, job_id, "FAILED", attempts=1, error_code="E")

    def lose(record: JobRecord, expected_version: int) -> None:
        raise JobVersionConflictError("conflict")

    monkeypatch.setattr(env.repo, "save", lose)
    assert _action(client, job_id, "retry").status_code == 409
    assert _action(client, other, "cancel").status_code == 409


def test_retry_only_from_failed_or_timed_out_within_max_attempts(
    env: Env, client: TestClient
) -> None:
    job_id = _post(client).json()["job_id"]
    assert _action(client, job_id, "retry").status_code == 409
    for state in ("FAILED", "TIMED_OUT"):
        _force(env, job_id, state, attempts=1, error_code="UNEXPECTED_ERROR")
        retried = _action(client, job_id, "retry")
        assert retried.status_code == 202
        assert retried.json()["state"] == "QUEUED"
        assert retried.json()["error_code"] is None
    _force(env, job_id, "FAILED", attempts=3)
    assert _action(client, job_id, "retry").status_code == 409
    _force(env, job_id, "CANCELLED")
    assert _action(client, job_id, "retry").status_code == 409


def test_retry_with_broker_down_keeps_the_job_queued(env: Env, client: TestClient) -> None:
    job_id = _post(client).json()["job_id"]
    _force(env, job_id, "FAILED", attempts=1)
    env.queue.down = True
    assert _action(client, job_id, "retry").json()["state"] == "QUEUED"


def test_unconfigured_redis_or_database_answer_503_without_internal_details(
    env: Env, client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    app.dependency_overrides.pop(routes.get_job_service)
    monkeypatch.delenv("GEO_REDIS_URL", raising=False)
    monkeypatch.setattr(routes, "_service", None)
    job = uuid4()
    for response in (
        _post(client),
        _get(client, str(job)),
        _action(client, str(job), "cancel"),
        _action(client, str(job), "retry"),
    ):
        assert response.status_code == 503
    monkeypatch.setenv("GEO_REDIS_URL", "http://not-redis")
    assert _post(client).status_code == 503
    app.dependency_overrides[routes.get_job_service] = lambda: env.service
    env.repo.down = True
    for response in (_post(client), _get(client, str(job))):
        assert response.status_code == 503
        assert "SECRETPASS" not in response.text and "db.internal" not in response.text
        assert "Traceback" not in response.text and "OSError" not in response.text


def test_service_is_built_once_from_the_redis_url(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(routes, "_service", None)
    monkeypatch.setenv("GEO_REDIS_URL", "redis://127.0.0.1:1/0")
    service = routes.get_job_service()
    assert service is routes.get_job_service()


def test_responses_never_leak_the_broker_url(env: Env, client: TestClient) -> None:
    texts = [_post(client).text, _post(client, {"job_type": REDIS_SECRET}).text]
    texts.append(_get(client, str(uuid4())).text)
    for text in texts:
        assert "SECRETPASS" not in text and "broker.internal" not in text
        assert "redis://" not in text


def test_openapi_documents_the_job_routes() -> None:
    document = app.openapi()
    published = Path(__file__).resolve().parents[3] / "openapi.json"
    assert document == json.loads(published.read_text(encoding="utf-8"))
    status = document["components"]["schemas"]["JobStatus"]
    assert "lifecycle" in status["required"]
    assert set(status["properties"]["lifecycle"]["enum"]) == {
        "pending",
        "preparing",
        "running",
        "compositing",
        "publishing",
        "completed",
        "failed",
        "cancelled",
    }
    paths = document["paths"]
    for prefix in ("", "/api/v1", "/v1"):
        create = paths[f"{prefix}/projects/{{project_id}}/jobs"]["post"]["responses"]
        assert {"202", "401", "404", "409", "413", "415", "422", "503"} <= set(create)
        assert "get" in paths[f"{prefix}/projects/{{project_id}}/jobs/{{job_id}}"]
        for action in ("cancel", "retry"):
            route = paths[f"{prefix}/projects/{{project_id}}/jobs/{{job_id}}/{action}"]["post"]
            assert {"202", "404", "409"} <= set(route["responses"])


@pytest.mark.skipif(
    not (os.getenv("GEO_TEST_REDIS_URL") and os.getenv("GEO0202_TEST_DATABASE") == "1"),
    reason="NOT_EXECUTED: requires Redis (GEO_TEST_REDIS_URL) and PostGIS database",
)
def test_integration_api_creates_worker_executes_and_get_shows_succeeded(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
        ConnectionFactory,
        TenantResolver,
        TransactionManager,
    )
    from infra.postgres.bootstrap import geo_0202_configurar_postgresql_postgis as setup
    from workers.main import execute_job

    setup.bootstrap()
    monkeypatch.setenv("GEO_REDIS_URL", os.environ["GEO_TEST_REDIS_URL"])
    monkeypatch.setattr(routes, "_service", None)
    monkeypatch.setitem(app.dependency_overrides, get_tenant, lambda: "tenant-int")
    monkeypatch.setitem(
        app.dependency_overrides, get_principal, lambda: Principal("principal", "org")
    )
    monkeypatch.setitem(app.dependency_overrides, routes.get_project_gate, lambda: lambda *_: True)
    client = TestClient(app)
    created = client.post(
        f"/projects/{PROJECT}/jobs",
        json=BODY,
        headers={"Idempotency-Key": f"int-{uuid4().hex}"},
    )
    assert created.status_code == 202
    job_id = created.json()["job_id"]
    service = routes.get_job_service()
    assert (
        execute_job(service, routes._derive_uuid7("tenant", "tenant-int"), UUID(job_id), "w-int")
        == "SUCCEEDED"
    )
    shown = client.get(f"/projects/{PROJECT}/jobs/{job_id}")
    assert shown.json()["state"] == "SUCCEEDED"
    del TransactionManager, ConnectionFactory, TenantResolver
