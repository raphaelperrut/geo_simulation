"""GEO-0901 (lote 5e-2) HTTP contract: list and download the artifacts of a job."""

import json
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import MagicMock
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from apps.api.main import app
from apps.api.routes import geo_0901_artefatos
from apps.api.routes.geo_0901_artefatos import ArtifactAccess, get_artifact_access
from contexts.processing.domain.geo_0901_identidade_derivada import derive_uuid7
from contexts.storage.adapters.local_disk_object_store import LocalDiskObjectStore
from contexts.storage.adapters.s3_adapter import StorageLimits, sha256_hex
from contexts.storage.application.geo_0901_coleta_de_previas import PreviewCollector
from contexts.storage.application.geo_0903_persistir_artefatos_de_job import (
    JobArtifactRecord,
    JobArtifactService,
    JobArtifactTombstoneRecord,
)
from tests.contract.api.test_geo_0901_configurar_redis_worker import (
    OTHER_PROJECT,
    PROJECT,
    Env,
    _force,
    _post,
)
from tests.contract.api.test_geo_0901_configurar_redis_worker import client as client
from tests.contract.api.test_geo_0901_configurar_redis_worker import env as env
from workers import main as worker

pytestmark = pytest.mark.contract_api

PNG = b"\x89PNG\r\n\x1a\n" + b"overlay-bytes"
TIFF = b"II*\x00" + b"output-bytes"
LIMITS = StorageLimits(
    default_max_bytes=1024, allowed_media_types=frozenset({"image/png", "image/tiff"})
)
TENANT = derive_uuid7("tenant", "tenant-a")
CLEAR_URL = f"/api/v1/projects/{PROJECT}/previews/artifacts"


class Repo:
    def __init__(self) -> None:
        self.rows: list[JobArtifactRecord] = []
        self.tombstones: dict[tuple[UUID, str], JobArtifactTombstoneRecord] = {}

    def insert(self, record: JobArtifactRecord) -> None:
        self.rows.append(record)

    def list_by_job(self, tenant_id: UUID, job_id: UUID) -> list[JobArtifactRecord]:
        return [r for r in self.rows if r.tenant_id == tenant_id and r.job_id == job_id]

    def list_by_project(self, tenant_id: UUID, project_id: UUID) -> list[JobArtifactRecord]:
        return [r for r in self.rows if r.tenant_id == tenant_id and r.project_id == project_id]

    def list_created_before(
        self,
        tenant_id: UUID,
        cutoff: datetime,
        limit: int,
        *,
        exclude_tombstones: bool = False,
        after: tuple[datetime, UUID] | None = None,
    ) -> list[JobArtifactRecord]:
        raise AssertionError("downloads look up artifacts by job")

    def insert_tombstone(self, record: JobArtifactTombstoneRecord) -> JobArtifactTombstoneRecord:
        return self.tombstones.setdefault((record.artifact_id, record.state), record)

    def list_tombstoned_ids(self, tenant_id: UUID, artifact_ids: list[UUID]) -> set[UUID]:
        return {
            row.artifact_id
            for row in self.tombstones.values()
            if row.tenant_id == tenant_id
            and row.artifact_id in artifact_ids
            and row.state == "DELETED"
        }

    def list_ids_with_tombstone(self, tenant_id: UUID, artifact_ids: list[UUID]) -> set[UUID]:
        return {
            row.artifact_id
            for row in self.tombstones.values()
            if row.tenant_id == tenant_id and row.artifact_id in artifact_ids
        }

    def list_pending_tombstones(
        self,
        tenant_id: UUID,
        limit: int,
        *,
        project_id: UUID | None = None,
        created_before: datetime | None = None,
    ) -> list[JobArtifactTombstoneRecord]:
        return [
            row
            for row in self.tombstones.values()
            if row.tenant_id == tenant_id
            and (project_id is None or row.project_id == project_id)
            and (created_before is None or row.created_at < created_before)
            and row.state == "PENDING"
            and (row.artifact_id, "DELETED") not in self.tombstones
        ][:limit]


class Setup:
    def __init__(self, env: Env, client: TestClient, root: Path) -> None:
        self.client, self.root, self.repo = client, root, Repo()
        self.store = LocalDiskObjectStore(root, LIMITS)
        self.job = _post(client).json()["job_id"]
        writer = JobArtifactService(self.store, self.repo)
        self.paths: dict[str, Path] = {}
        artifacts = (("overlay", "image/png", PNG), ("output", "image/tiff", TIFF))
        for role, media_type, data in artifacts:
            record = writer.persist_job_artifact(
                TENANT, PROJECT, UUID(self.job), role, data, media_type, "RESTRICTED"
            )
            self.paths[role] = self.root / self.store.head(TENANT, record.storage_uri).key

    def url(self, role: str = "", job: str | None = None, project: UUID = PROJECT) -> str:
        base = f"/projects/{project}/jobs/{job or self.job}/artifacts"
        return f"{base}/{role}" if role else base


@pytest.fixture
def setup(env: Env, client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Setup:
    current = Setup(env, client, tmp_path)
    access = ArtifactAccess(current.repo, current.store)
    monkeypatch.setitem(app.dependency_overrides, get_artifact_access, lambda: access)
    return current


@pytest.fixture
def cleanup(setup: Setup, env: Env, monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    _force(env, setup.job, "SUCCEEDED", job_type="prepare_preview")
    transactions = MagicMock()
    connection = transactions.transaction.return_value.__enter__.return_value
    connection.execute.return_value.fetchone.return_value = (False, False)
    monkeypatch.setattr(worker, "ProcessingJobRepository", lambda _: env.repo)
    collector = PreviewCollector(
        setup.repo, setup.store, worker.PreviewReferenceVerifier(transactions), TENANT
    )
    build = MagicMock(return_value=collector)
    monkeypatch.setattr(geo_0901_artefatos, "build_preview_collector", build)
    monkeypatch.setenv("GEO_JOB_ARTIFACT_ROOT", str(setup.root))
    return build


def _problem(response: object) -> tuple[int, dict[str, str], dict[str, object]]:
    body = response.json()  # type: ignore[attr-defined]
    del body["correlation_id"]
    headers = {
        k: v
        for k, v in response.headers.items()  # type: ignore[attr-defined]
        if k in {"content-type"}
    }
    return response.status_code, headers, body  # type: ignore[attr-defined]


def test_openapi_documents_the_artifact_routes() -> None:
    document = app.openapi()
    assert document == json.loads(Path("openapi.json").read_text(encoding="utf-8"))
    for prefix in ("", "/api/v1", "/v1"):
        base = f"{prefix}/projects/{{project_id}}/jobs/{{job_id}}/artifacts"
        assert set(document["paths"][base]) == {"get"}
        download = document["paths"][f"{base}/{{role}}"]["get"]["responses"]
        assert {"200", "401", "404", "500", "503"} <= set(download)
        assert set(download["200"]["content"]) == {"image/png", "image/tiff"}
        cleanup = document["paths"][f"{prefix}/projects/{{project_id}}/previews/artifacts"]
        assert set(cleanup) == {"delete"}
        assert {"200", "401", "404", "500", "503"} <= set(cleanup["delete"]["responses"])
    item = document["components"]["schemas"]["ArtifactItem"]
    assert set(item["properties"]) == {
        "role", "artifact_type", "media_type", "size_bytes", "sha256", "created_at"
    }  # fmt: skip


def test_requires_server_authentication(client: TestClient) -> None:
    job = uuid4()
    assert client.get(f"/projects/{PROJECT}/jobs/{job}/artifacts").status_code == 401
    assert client.get(f"/projects/{PROJECT}/jobs/{job}/artifacts/overlay").status_code == 401
    assert client.delete(CLEAR_URL).status_code == 401


def test_cleanup_scope_has_uniform_404(setup: Setup, env: Env, cleanup: MagicMock) -> None:
    missing = setup.client.delete(f"/api/v1/projects/{uuid4()}/previews/artifacts")
    env.projects.remove(("tenant-b", PROJECT))
    env.tenant = "tenant-b"
    foreign = setup.client.delete(CLEAR_URL)
    env.tenant = "tenant-a"
    assert _problem(missing) == _problem(foreign) == _problem(setup.client.get(setup.url("mask")))
    assert missing.status_code == 404
    cleanup.assert_not_called()


def _cleanup_counts(
    *, examined: int = 0, deleted: int = 0, skipped_unproven: int = 0, failed: int = 0
) -> dict[str, int]:
    return {
        "examined": examined, "deleted": deleted, "already_missing": 0, "held": 0,
        "skipped_unproven": skipped_unproven, "failed": failed,
    }  # fmt: skip


def test_cleanup_is_idempotent_and_hides_deleted_artifacts(
    setup: Setup, cleanup: MagicMock, monkeypatch: pytest.MonkeyPatch
) -> None:
    rows = setup.repo.rows.copy()
    missing = setup.client.get(setup.url("mask"))
    clear_project = MagicMock(wraps=cleanup.return_value.clear_project)
    monkeypatch.setattr(cleanup.return_value, "clear_project", clear_project)
    response = setup.client.delete(CLEAR_URL)
    assert response.status_code == 200
    assert response.json() == _cleanup_counts(examined=2, deleted=2)
    assert all(type(value) is int for value in response.json().values())
    cleanup.assert_called_once_with(str(setup.root))
    clear_project.assert_called_once_with(TENANT, PROJECT, limit=500)
    assert setup.repo.rows == rows
    assert not any(path.exists() for path in setup.paths.values())
    assert _problem(setup.client.get(setup.url("overlay"))) == _problem(missing)
    listing = setup.client.get(setup.url())
    assert listing.status_code == 200 and listing.json() == []
    repeat = setup.client.delete(CLEAR_URL)
    assert repeat.status_code == 200 and repeat.json() == _cleanup_counts()


def test_pending_tombstone_hides_existing_bytes_and_running_job_is_skipped(
    setup: Setup, env: Env, cleanup: MagicMock, monkeypatch: pytest.MonkeyPatch
) -> None:
    delete = MagicMock(side_effect=OSError("private path"))
    monkeypatch.setattr(setup.store, "delete", delete)
    initial = setup.client.delete(CLEAR_URL)
    assert initial.status_code == 200 and initial.json() == _cleanup_counts(examined=2, failed=2)
    assert {row.state for row in setup.repo.tombstones.values()} == {"PENDING"}
    _force(env, setup.job, "RUNNING")
    read = MagicMock(side_effect=AssertionError("tombstoned bytes must not be read"))
    monkeypatch.setattr(setup.store, "read_object", read)
    assert _problem(setup.client.get(setup.url("overlay"))) == _problem(
        setup.client.get(setup.url("mask"))
    )
    listing = setup.client.get(setup.url())
    assert listing.status_code == 200 and listing.json() == []
    read.assert_not_called()
    delete.reset_mock()
    retry = setup.client.delete(CLEAR_URL)
    assert retry.status_code == 200
    assert retry.json() == _cleanup_counts(examined=2, skipped_unproven=2)
    delete.assert_not_called()
    assert setup.paths["overlay"].read_bytes() == PNG


def test_cleanup_tombstone_race_is_a_counted_failure(
    setup: Setup, cleanup: MagicMock, monkeypatch: pytest.MonkeyPatch
) -> None:
    pytest.importorskip("psycopg", exc_type=ImportError)
    from psycopg.errors import UniqueViolation

    original = setup.repo.insert_tombstone
    race_detail = f"duplicate key for {setup.repo.rows[0].storage_uri} in {setup.root}"

    def insert(record: JobArtifactTombstoneRecord) -> JobArtifactTombstoneRecord:
        if record.role == "overlay":
            raise UniqueViolation(race_detail)
        return original(record)

    monkeypatch.setattr(setup.repo, "insert_tombstone", insert)
    response = setup.client.delete(CLEAR_URL)
    assert response.status_code == 200
    assert response.json() == _cleanup_counts(examined=2, deleted=1, failed=1)
    assert setup.paths["overlay"].read_bytes() == PNG
    assert not setup.paths["output"].exists()


def test_unexpected_cleanup_failure_is_generic_500(setup: Setup, cleanup: MagicMock) -> None:
    uri = setup.repo.rows[0].storage_uri
    cleanup.side_effect = RuntimeError(f"{setup.root} {uri} private-key")
    response = setup.client.delete(CLEAR_URL)
    assert response.status_code == 500
    assert all(secret not in response.text for secret in (str(setup.root), uri, "private-key"))


def test_list_exposes_only_the_whitelist(setup: Setup) -> None:
    response = setup.client.get(setup.url())
    assert response.status_code == 200
    rows = response.json()
    assert {row["role"] for row in rows} == {"overlay", "output"}
    for row in rows:
        assert set(row) == {
            "role", "artifact_type", "media_type", "size_bytes", "sha256", "created_at"
        }  # fmt: skip
    for secret in ("artifact://", "RESTRICTED", str(TENANT), str(setup.root)):
        assert secret not in response.text
    assert "tenant-a" not in response.text


def test_download_headers_and_bytes(setup: Setup) -> None:
    response = setup.client.get(setup.url("overlay"))
    assert response.status_code == 200 and response.content == PNG
    headers = response.headers
    assert headers["content-type"] == "image/png"
    assert headers["content-length"] == str(len(PNG))
    assert headers["cache-control"] == "private, no-store"
    assert headers["x-content-type-options"] == "nosniff"
    assert headers["content-disposition"] == 'inline; filename="overlay.png"'
    assert headers["etag"] == f'"{sha256_hex(PNG)}"'
    tiff = setup.client.get(setup.url("output"))
    assert tiff.headers["content-type"] == "image/tiff" and tiff.content == TIFF
    assert tiff.headers["content-disposition"] == 'inline; filename="output.tif"'


def test_all_not_found_cases_are_identical(setup: Setup, env: Env) -> None:
    cases = [
        setup.client.get(setup.url(job=str(uuid4()))),  # unknown job
        setup.client.get(setup.url("overlay", job=str(uuid4()))),
        setup.client.get(setup.url("overlay", project=OTHER_PROJECT)),  # job of another project
        setup.client.get(setup.url("../etc")),  # unknown role
        setup.client.get(setup.url("secret")),
        setup.client.get(setup.url("mask")),  # known role without artifact
        setup.client.get(setup.url("log")),
    ]
    assert {_problem(response)[0] for response in cases} == {404}
    assert len({json.dumps(_problem(r)[1:], sort_keys=True) for r in cases}) == 1
    listing = setup.client.get(setup.url(job=str(uuid4())))
    assert _problem(listing)[1:] == _problem(cases[0])[1:]
    env.tenant = "tenant-b"  # job of another tenant
    foreign = [setup.client.get(setup.url()), setup.client.get(setup.url("overlay"))]
    for response in foreign:
        assert _problem(response) == _problem(cases[0])
        assert response.content != PNG


def test_tampered_file_is_a_generic_500_without_content(setup: Setup) -> None:
    setup.paths["overlay"].write_bytes(PNG[:-1] + b"X")
    response = setup.client.get(setup.url("overlay"))
    assert response.status_code == 500
    assert b"overlay-byte" not in response.content and str(setup.root) not in response.text


@pytest.mark.parametrize("is_preview", [True, False])
def test_default_retention_applies_only_to_preview_downloads(
    setup: Setup, env: Env, is_preview: bool
) -> None:
    job_id = UUID(setup.job)
    if is_preview:
        env.repo.rows[job_id] = replace(env.repo.rows[job_id], job_type="prepare_preview")
    setup.repo.rows[0] = replace(
        setup.repo.rows[0], created_at=datetime.now(UTC) - timedelta(days=16)
    )
    response = setup.client.get(setup.url("overlay"))
    if is_preview:
        assert _problem(response) == _problem(setup.client.get(setup.url("mask")))
    else:
        assert response.status_code == 200 and response.content == PNG
    assert setup.paths["overlay"].read_bytes() == PNG
    assert {row["role"] for row in setup.client.get(setup.url()).json()} == {"overlay", "output"}


def test_configured_expiration_matches_missing_file(
    setup: Setup, env: Env, monkeypatch: pytest.MonkeyPatch
) -> None:
    job_id = UUID(setup.job)
    env.repo.rows[job_id] = replace(env.repo.rows[job_id], job_type="prepare_preview")
    setup.repo.rows[0] = replace(
        setup.repo.rows[0], created_at=datetime.now(UTC) - timedelta(days=2)
    )
    monkeypatch.setenv("GEO_JOB_ARTIFACT_RETENTION_DAYS", "1")
    monkeypatch.setenv("GEO_JOB_ARTIFACT_ROOT", str(setup.root))
    monkeypatch.delitem(app.dependency_overrides, get_artifact_access)
    monkeypatch.setattr(geo_0901_artefatos, "JobArtifactRepository", lambda _: setup.repo)
    setup.paths["output"].unlink()
    with setup.client:
        expired = setup.client.get(setup.url("overlay"))
        missing = setup.client.get(setup.url("output"))
        assert expired.status_code == 404
        assert _problem(expired) == _problem(missing)
    assert setup.paths["overlay"].read_bytes() == PNG


def test_invalid_retention_fails_api_startup(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GEO_JOB_ARTIFACT_RETENTION_DAYS", "")
    with pytest.raises(RuntimeError, match="GEO_JOB_ARTIFACT_RETENTION_DAYS.*1 a 365"), client:
        pytest.fail("invalid artifact retention reached API startup")


def test_registry_digest_mismatch_is_a_generic_500(setup: Setup) -> None:
    rows = setup.repo.rows
    rows[0] = JobArtifactRecord(**{**rows[0].__dict__, "sha256": "0" * 64})
    response = setup.client.get(setup.url("overlay"))
    assert response.status_code == 500 and response.content != PNG


def test_replaced_symlink_is_refused(
    setup: Setup, tmp_path_factory: pytest.TempPathFactory
) -> None:
    outside = tmp_path_factory.mktemp("outside") / "copy.bin"
    outside.write_bytes(PNG)
    setup.paths["overlay"].unlink()
    setup.paths["overlay"].symlink_to(outside)
    response = setup.client.get(setup.url("overlay"))
    assert response.status_code == 500 and response.content != PNG


@pytest.mark.parametrize("value", [None, "", "  ", "a/../b"])
def test_missing_or_invalid_root_is_503_without_echo(
    env: Env, client: TestClient, monkeypatch: pytest.MonkeyPatch, value: str | None
) -> None:
    if value is None:
        monkeypatch.delenv("GEO_JOB_ARTIFACT_ROOT", raising=False)
    else:
        monkeypatch.setenv("GEO_JOB_ARTIFACT_ROOT", value)
    job = _post(client).json()["job_id"]
    build = MagicMock()
    monkeypatch.setattr(geo_0901_artefatos, "build_preview_collector", build)
    clear = client.delete(CLEAR_URL)
    assert clear.status_code == 503
    assert "a/../b" not in clear.text
    build.assert_not_called()
    for suffix in ("", "/overlay"):
        response = client.get(f"/projects/{PROJECT}/jobs/{job}/artifacts{suffix}")
        assert response.status_code == 503
        assert "a/../b" not in response.text
