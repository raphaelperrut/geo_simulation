"""GEO-0901 (lote 5e-2) HTTP contract: list and download the artifacts of a job."""

import json
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from apps.api.main import app
from apps.api.routes import geo_0901_artefatos
from apps.api.routes.geo_0901_artefatos import ArtifactAccess, get_artifact_access
from contexts.processing.domain.geo_0901_identidade_derivada import derive_uuid7
from contexts.storage.adapters.local_disk_object_store import LocalDiskObjectStore
from contexts.storage.adapters.s3_adapter import StorageLimits, sha256_hex
from contexts.storage.application.geo_0903_persistir_artefatos_de_job import (
    JobArtifactRecord,
    JobArtifactTombstoneRecord,
)
from tests.contract.api.test_geo_0901_configurar_redis_worker import (
    OTHER_PROJECT,
    PROJECT,
    Env,
    _post,
)
from tests.contract.api.test_geo_0901_configurar_redis_worker import client as client
from tests.contract.api.test_geo_0901_configurar_redis_worker import env as env

pytestmark = pytest.mark.contract_api

PNG = b"\x89PNG\r\n\x1a\n" + b"overlay-bytes"
TIFF = b"II*\x00" + b"output-bytes"
LIMITS = StorageLimits(
    default_max_bytes=1024, allowed_media_types=frozenset({"image/png", "image/tiff"})
)
TENANT = derive_uuid7("tenant", "tenant-a")


class Repo:
    def __init__(self) -> None:
        self.rows: list[JobArtifactRecord] = []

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
        raise AssertionError("downloads never write tombstones")

    def list_tombstoned_ids(self, tenant_id: UUID, artifact_ids: list[UUID]) -> set[UUID]:
        raise AssertionError("the current downloads do not read tombstones")

    def list_pending_tombstones(
        self,
        tenant_id: UUID,
        limit: int,
        *,
        project_id: UUID | None = None,
        created_before: datetime | None = None,
    ) -> list[JobArtifactTombstoneRecord]:
        raise AssertionError("downloads do not list pending tombstones")


class Setup:
    def __init__(self, env: Env, client: TestClient, root: Path) -> None:
        self.client, self.root, self.repo = client, root, Repo()
        self.store = LocalDiskObjectStore(root, LIMITS)
        self.job = _post(client).json()["job_id"]
        self.paths: dict[str, Path] = {}
        self.add("overlay", "COG", "image/png", PNG)
        self.add("output", "GEOTIFF", "image/tiff", TIFF)

    def add(self, role: str, kind: str, media_type: str, data: bytes) -> JobArtifactRecord:
        staged = self.store.put_staged(
            TENANT,
            data,
            declared_media_type=media_type,
            classification="RESTRICTED",
            metadata={"producer": "geo"},
        )
        uri = self.store.promote(staged, expected_sha256=staged.sha256)
        record = JobArtifactRecord(
            uuid4(), TENANT, PROJECT, UUID(self.job), role, kind,
            uri, sha256_hex(data), len(data), media_type, "RESTRICTED", datetime.now(UTC),
        )  # fmt: skip
        self.repo.insert(record)
        self.paths[role] = self.root / uri.split("//", 1)[1].split("/", 1)[1]
        return record

    def url(self, role: str = "", job: str | None = None, project: UUID = PROJECT) -> str:
        base = f"/projects/{project}/jobs/{job or self.job}/artifacts"
        return f"{base}/{role}" if role else base


@pytest.fixture
def setup(env: Env, client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Setup:
    current = Setup(env, client, tmp_path)
    access = ArtifactAccess(current.repo, current.store)
    monkeypatch.setitem(app.dependency_overrides, get_artifact_access, lambda: access)
    return current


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
    item = document["components"]["schemas"]["ArtifactItem"]
    assert set(item["properties"]) == {
        "role", "artifact_type", "media_type", "size_bytes", "sha256", "created_at"
    }  # fmt: skip


def test_requires_server_authentication(client: TestClient) -> None:
    job = uuid4()
    assert client.get(f"/projects/{PROJECT}/jobs/{job}/artifacts").status_code == 401
    assert client.get(f"/projects/{PROJECT}/jobs/{job}/artifacts/overlay").status_code == 401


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
    for suffix in ("", "/overlay"):
        response = client.get(f"/projects/{PROJECT}/jobs/{job}/artifacts{suffix}")
        assert response.status_code == 503
        assert "a/../b" not in response.text
