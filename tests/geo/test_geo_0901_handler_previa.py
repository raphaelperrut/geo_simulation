"""Offline tests of the worker registry, preview policy and publication checkpoints."""

import json
import warnings
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from pathlib import Path
from typing import Any
from uuid import UUID

import numpy as np
import pytest
from rasterio.errors import NotGeoreferencedWarning  # type: ignore[import-untyped]
from rasterio.io import MemoryFile  # type: ignore[import-untyped]

from apps.api.routes.geo_0701_cache_aoi import _load_sources
from apps.api.routes.geo_0901_configurar_redis_worker import _status
from contexts.catalog.domain.source_policy_catalog import SourcePolicyCatalog
from contexts.editing.domain.geo_0701_selecao_e_mascara import (
    EmptySelectionError,
    InvalidPatchGridError,
    InvalidSelectionCoordinateError,
    InvalidSelectionGeometryError,
    MaskTooLargeError,
    SelectionCrsTransformError,
    SelectionError,
    SelectionOutsidePatchError,
)
from contexts.editing.domain.geo_0704_export_errors import ExportWriteError
from contexts.processing.application.geo_0901_job_service import JobRecord, JobService, new_uuid7
from contexts.processing.domain.geo_0901_identidade_derivada import derive_uuid7
from contexts.processing.domain.job import JobState
from contexts.processing.tests.test_geo_0901_job_service import FakeQueue, FakeRepository
from contexts.raster.adapters.geo_0701_cache_aoi_store import DiskTileCacheStore
from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import TileAddress
from contexts.raster.domain.geo_0701_cache_aoi import make_cache_key
from contexts.raster.domain.geospatial_reference import (
    InvalidTileError,
    MosaicTooLargeError,
    MosaicWriteError,
)
from contexts.storage.adapters.local_disk_object_store import LocalDiskObjectStore
from contexts.storage.adapters.s3_adapter import StorageLimits
from contexts.storage.application.geo_0903_persistir_artefatos_de_job import (
    JobArtifactRecord,
    JobArtifactService,
)
from contexts.storage.application.ports import ObjectStoreError
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import DatabaseError
from workers.main import HANDLERS, build_worker_app, execute_job, load_redis_adapter
from workers.pipeline import geo_0901_handler_previa as preview_handler
from workers.pipeline.geo_0901_config_previa import PreviewNotConfiguredError, load_preview_config
from workers.pipeline.geo_0901_handler_previa import (
    PREPARE_PREVIEW_JOB_TYPE,
    SystemClock,
    build_prepare_preview_handler,
)
from workers.pipeline.geo_0901_preparar_previa import EmptyPreviewMaskError

pytestmark = [pytest.mark.unit, pytest.mark.geo]
CACHE_TENANT = "tenant-a"
TENANT, PROJECT = derive_uuid7("tenant", CACHE_TENANT), new_uuid7()
NOW = datetime(2026, 12, 6, tzinfo=UTC)
TEMPLATE = "https://tiles.invalid/{z}/{x}/{y}.png"
SOURCE = "source"
ALLOWED_POLICY = "provider-policy.local-mosaic"
GOOGLE_POLICY = "provider-policy.google-satellite"
PRIVATE = "payload-must-stay-private"
EXPECTED = {
    "patch": ("GEOTIFF", "image/tiff"),
    "mask": ("MASK", "image/png"),
    "output": ("GEOTIFF", "image/tiff"),
    "overlay": ("COG", "image/png"),
}


def payload(cache_tenant: str, project: UUID) -> dict[str, Any]:
    return {
        "cache_tenant": cache_tenant,
        "project_id": str(project),
        "source_id": SOURCE,
        "bbox": [1, 1, 2, 2],
        "zoom": 2,
        "edit_plan": {
            "steps": [
                {
                    "operation": "add_selection",
                    "selection": {
                        "tipo": "retangulo",
                        "vertices": [[1.25, 1.25], [1.75, 1.75]],
                    },
                }
            ]
        },
    }


def settings(
    cache: Path, artifacts: Path, policy: str = ALLOWED_POLICY, *, owner: bool = False
) -> dict[str, str]:
    return {
        "GEO_MOSAIC_ROOT": str(cache),
        "GEO_JOB_ARTIFACT_ROOT": str(artifacts),
        "GEO_AOI_CACHE_SOURCES": json.dumps(
            {SOURCE: {"url_template": TEMPLATE, "provider_policy_id": policy}}
        ),
        "GEO_AOI_CACHE_OWNER_EXCEPTION_SOURCES": json.dumps([SOURCE] if owner else []),
    }


def populate_cache(root: Path, cache_tenant: str, project: UUID) -> None:
    cache = DiskTileCacheStore(root, SystemClock())
    with MemoryFile() as memory, warnings.catch_warnings():
        warnings.simplefilter("ignore", NotGeoreferencedWarning)
        with memory.open(driver="PNG", width=256, height=256, count=3, dtype="uint8") as tile:
            tile.write(np.full((3, 256, 256), 90, dtype=np.uint8))
        key = make_cache_key(cache_tenant, str(project), SOURCE, 2, TileAddress(2, 2, 1), TEMPLATE)
        cache.put_tile(key, memory.read())


class FixedClock:
    def now(self) -> datetime:
        return NOW


class FakeCache:
    tile: bytes | None = b"synthetic tile"
    error: Exception | None = None
    reads = 0

    def get_tile(self, key: str, *, require_integrity: bool) -> bytes | None:
        assert require_integrity
        self.reads += 1
        if self.error is not None:
            raise self.error
        return self.tile


class FakeDecoder:
    def decode(self, content: bytes) -> bytes:
        assert content == b"synthetic tile"
        return bytes([30, 80, 120]) * (256 * 256)


class FakeArtifactRepository:
    def __init__(self) -> None:
        self.rows: list[JobArtifactRecord] = []
        self.fail_role: str | None = None
        self.list_error: DatabaseError | None = None

    def insert(self, record: JobArtifactRecord) -> None:
        if record.role == self.fail_role:
            raise DatabaseError(PRIVATE)
        self.rows.append(record)

    def list_by_job(self, tenant_id: UUID, job_id: UUID) -> list[JobArtifactRecord]:
        if self.list_error is not None:
            raise self.list_error
        return [
            record
            for record in self.rows
            if (record.tenant_id, record.job_id) == (tenant_id, job_id)
        ]

    def list_by_project(self, tenant_id: UUID, project_id: UUID) -> list[JobArtifactRecord]:
        return [
            record
            for record in self.rows
            if (record.tenant_id, record.project_id) == (tenant_id, project_id)
        ]

    def list_created_before(
        self, tenant_id: UUID, cutoff: datetime, limit: int
    ) -> list[JobArtifactRecord]:
        raise AssertionError("the preview handler does not list artifacts by age")


class PreviewJobRepository(FakeRepository):
    def __init__(self) -> None:
        super().__init__()
        self.phases: list[str] = []

    def save_transition(
        self, record: JobRecord, expected_version: int, from_state: JobState, reason: str
    ) -> None:
        super().save_transition(record, expected_version, from_state, reason)
        if record.state == "RUNNING" and record.progress_phase is not None:
            self.phases.append(record.progress_phase)


class Harness:
    def __init__(self, root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self.root = root
        self.monkeypatch = monkeypatch
        self.jobs = PreviewJobRepository()
        self.queue = FakeQueue()
        self.service = JobService(self.jobs, self.queue)
        self.artifacts = FakeArtifactRepository()
        self.cache = FakeCache()
        self.store = LocalDiskObjectStore(
            self.root,
            StorageLimits(
                default_max_bytes=1_000_000,
                allowed_media_types=frozenset({"image/png", "image/tiff"}),
            ),
        )
        self.register()

    def register(self, policy: str = ALLOWED_POLICY, *, owner: bool = False) -> None:
        config = load_preview_config(settings(self.root, self.root, policy, owner=owner))
        artifacts = JobArtifactService(self.store, self.artifacts)
        handler = build_prepare_preview_handler(
            config, artifacts, clock=FixedClock(), cache_store=self.cache, decoder=FakeDecoder()
        )
        self.monkeypatch.setitem(HANDLERS, PREPARE_PREVIEW_JOB_TYPE, handler)

    def create(
        self, fields: dict[str, object] | None = None, *, job_type: str = PREPARE_PREVIEW_JOB_TYPE
    ) -> JobRecord:
        return self.service.create_job(
            tenant_id=TENANT,
            organization_id=new_uuid7(),
            project_id=PROJECT,
            job_type=job_type,
            queue="cpu",
            payload=payload(CACHE_TENANT, PROJECT) | (fields or {}),
            idempotency_key=str(new_uuid7()),
            now=NOW,
        )

    def assert_objects_match_rows(self, job_id: UUID) -> None:
        expected_paths = set()
        for record in self.artifacts.list_by_job(TENANT, job_id):
            info = self.store.head(TENANT, record.storage_uri)
            path = self.root / info.key
            content = path.read_bytes()
            assert record.size_bytes == info.size_bytes == len(content)
            assert record.sha256 == info.sha256 == sha256(content).hexdigest()
            expected_paths.add(path)
        actual_paths = {path for path in self.root.rglob("*") if path.is_file()}
        assert actual_paths == expected_paths | {
            path.with_name(f"{path.name}.meta") for path in expected_paths
        }


@pytest.fixture
def harness(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Harness:
    return Harness(tmp_path / "artifacts", monkeypatch)


def test_config_matches_cache_route(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    environ = settings(tmp_path / "cache", tmp_path / "artifacts", owner=True)
    sources = json.loads(environ["GEO_AOI_CACHE_SOURCES"])
    sources["other"] = {"url_template": TEMPLATE}
    environ["GEO_AOI_CACHE_SOURCES"] = json.dumps(sources)
    for name, value in environ.items():
        monkeypatch.setenv(name, value)
    config = load_preview_config(environ)
    assert config.mosaic_root == tmp_path / "cache"
    assert config.artifact_root == tmp_path / "artifacts"
    assert config.owner_exception_source_ids == frozenset({SOURCE})
    assert {
        key: (source.url_template, source.provider_policy_id)
        for key, source in config.sources.items()
    } == {
        key: (source.url_template, source.provider_policy_id)
        for key, source in _load_sources().items()
    }
    del environ["GEO_AOI_CACHE_OWNER_EXCEPTION_SOURCES"]
    assert not load_preview_config(environ).owner_exception_source_ids


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("GEO_JOB_ARTIFACT_ROOT", None),
        ("GEO_JOB_ARTIFACT_ROOT", ""),
        ("GEO_MOSAIC_ROOT", None),
        ("GEO_AOI_CACHE_SOURCES", None),
        ("GEO_AOI_CACHE_SOURCES", PRIVATE),
        ("GEO_AOI_CACHE_SOURCES", "{}"),
        ("GEO_AOI_CACHE_SOURCES", '{"source":{"url_template":1}}'),
        ("GEO_AOI_CACHE_SOURCES", '{"source":{"url_template":"http://tiles.invalid"}}'),
        ("GEO_AOI_CACHE_OWNER_EXCEPTION_SOURCES", "[1]"),
    ],
)
def test_invalid_config_is_typed_and_redacted(name: str, value: str | None, tmp_path: Path) -> None:
    environ = settings(tmp_path, tmp_path)
    if value is None:
        environ.pop(name)
    else:
        environ[name] = value
    with pytest.raises(PreviewNotConfiguredError, match="^preview worker is not configured$"):
        load_preview_config(environ)


@pytest.mark.parametrize(("policy", "owner"), [(ALLOWED_POLICY, False), (GOOGLE_POLICY, True)])
def test_authorized_preview_publishes_all_roles(harness: Harness, policy: str, owner: bool) -> None:
    harness.register(policy, owner=owner)
    job = harness.create()
    assert (
        execute_job(harness.service, TENANT, job.job_id, "worker", now=FixedClock().now)
        == "SUCCEEDED"
    )
    assert harness.cache.reads == 1
    rows = harness.artifacts.list_by_job(TENANT, job.job_id)
    assert [(row.role, row.artifact_type, row.media_type) for row in rows] == [
        (role, *types) for role, types in EXPECTED.items()
    ]
    assert all(
        (r.tenant_id, r.project_id, r.job_id, r.classification)
        == (TENANT, PROJECT, job.job_id, "RESTRICTED")
        for r in rows
    )
    assert harness.jobs.phases == ["PREPARING", "EXECUTING", "COMPOSITING", "PUBLISHING"]
    harness.assert_objects_match_rows(job.job_id)


def test_preview_reads_disk_tiles_under_text_tenant(harness: Harness, tmp_path: Path) -> None:
    cache_root = tmp_path / "cache"
    cache_root.mkdir()
    populate_cache(cache_root, CACHE_TENANT, PROJECT)
    config = load_preview_config(settings(cache_root, harness.root))
    handler = build_prepare_preview_handler(
        config, JobArtifactService(harness.store, harness.artifacts)
    )
    harness.monkeypatch.setitem(HANDLERS, PREPARE_PREVIEW_JOB_TYPE, handler)
    job = harness.create()
    assert execute_job(harness.service, TENANT, job.job_id, "worker") == "SUCCEEDED"
    assert {row.role for row in harness.artifacts.list_by_job(TENANT, job.job_id)} == set(EXPECTED)
    harness.assert_objects_match_rows(job.job_id)


@pytest.mark.parametrize("decision", ["denied", "lookup-error", "mosaic-denied"])
def test_policy_failure_is_fail_closed(
    harness: Harness, monkeypatch: pytest.MonkeyPatch, decision: str
) -> None:
    if decision == "denied":
        harness.register(GOOGLE_POLICY)
    else:

        def decide(
            _catalog: SourcePolicyCatalog, policy: str | None, capability: str, at: datetime
        ) -> str:
            assert policy == ALLOWED_POLICY and at == NOW
            if decision == "lookup-error":
                assert capability == "can_persist_source_pixels"
                raise RuntimeError(PRIVATE)
            return "ALLOW" if capability == "can_persist_source_pixels" else "DENY"

        monkeypatch.setattr(SourcePolicyCatalog, "decide", decide)

    job = harness.create()
    assert (
        execute_job(harness.service, TENANT, job.job_id, "worker", now=FixedClock().now) == "FAILED"
    )
    assert harness.service.get_status(TENANT, job.job_id).error_code == "SOURCE_POLICY_DENIED"
    assert harness.cache.reads == 0
    assert not harness.artifacts.rows
    assert not harness.root.exists()


@pytest.mark.parametrize(
    ("fields", "error"),
    [
        ({"extra": PRIVATE}, "INVALID_JOB"),
        ({"source_id": "unconfigured"}, "INVALID_JOB"),
        ({"cache_tenant": "other-tenant"}, "INVALID_JOB"),
        ({"bbox": [181, 1, 182, 2]}, "INVALID_JOB"),
        ({"bbox": [1, 1, 2, 2], "zoom": 22}, "AOI_TOO_LARGE"),
        ({"edit_plan": {"steps": [{"operation": "clear"}]}}, "EMPTY_SELECTION_MASK"),
    ],
)
def test_payload_and_window_errors(harness: Harness, fields: dict[str, object], error: str) -> None:
    job = harness.create(fields)
    assert (
        execute_job(harness.service, TENANT, job.job_id, "worker", now=FixedClock().now) == "FAILED"
    )
    final = harness.service.get_status(TENANT, job.job_id)
    assert final.error_code == error
    assert "payload" not in _status(final).model_dump()
    assert PRIVATE not in repr((final, harness.jobs.history, harness.queue.sent))
    assert not harness.artifacts.rows
    assert not harness.root.exists()


@pytest.mark.parametrize(
    ("error", "code"),
    [
        (None, "AOI_CACHE_INCOMPLETE"),
        (InvalidTileError(PRIVATE), "CACHE_UNREADABLE"),
        (OSError(PRIVATE), "CACHE_UNREADABLE"),
    ],
)
def test_cache_errors(harness: Harness, error: Exception | None, code: str) -> None:
    harness.cache.tile = None
    harness.cache.error = error
    job = harness.create()
    assert (
        execute_job(harness.service, TENANT, job.job_id, "worker", now=FixedClock().now) == "FAILED"
    )
    assert harness.service.get_status(TENANT, job.job_id).error_code == code
    assert not harness.artifacts.rows
    assert not harness.root.exists()


@pytest.mark.parametrize(
    ("error", "code"),
    [
        (MosaicTooLargeError(PRIVATE), "AOI_TOO_LARGE"),
        (MaskTooLargeError(PRIVATE), "AOI_TOO_LARGE"),
        (SelectionError(PRIVATE), "EMPTY_SELECTION_MASK"),
        (EmptySelectionError(PRIVATE), "EMPTY_SELECTION_MASK"),
        (SelectionOutsidePatchError(PRIVATE), "EMPTY_SELECTION_MASK"),
        (InvalidSelectionCoordinateError(PRIVATE), "EMPTY_SELECTION_MASK"),
        (InvalidSelectionGeometryError(PRIVATE), "EMPTY_SELECTION_MASK"),
        (InvalidPatchGridError(PRIVATE), "EMPTY_SELECTION_MASK"),
        (SelectionCrsTransformError(PRIVATE), "EMPTY_SELECTION_MASK"),
        (EmptyPreviewMaskError(PRIVATE), "EMPTY_SELECTION_MASK"),
        (MosaicWriteError(PRIVATE), "UNEXPECTED_ERROR"),
        (ExportWriteError(PRIVATE), "UNEXPECTED_ERROR"),
    ],
)
def test_pipeline_error_mapping(
    harness: Harness, monkeypatch: pytest.MonkeyPatch, error: Exception, code: str
) -> None:
    def fail(*args: object, **kwargs: object) -> None:
        raise error

    monkeypatch.setattr(preview_handler, "prepare_preview", fail)
    job = harness.create()
    assert (
        execute_job(harness.service, TENANT, job.job_id, "worker", now=FixedClock().now) == "FAILED"
    )
    assert harness.service.get_status(TENANT, job.job_id).error_code == code
    assert not harness.artifacts.rows


@pytest.mark.parametrize(
    ("stop", "roles", "reads"),
    [("BEFORE_DOWNLOAD", [], 0), ("BETWEEN_TILES", [], 1), ("BEFORE_PUBLICATION", ["patch"], 1)],
)
def test_cancel_at_checkpoint(harness: Harness, stop: str, roles: list[str], reads: int) -> None:
    job = harness.create()

    def cancel(name: str) -> None:
        if name == stop and [row.role for row in harness.artifacts.rows] == roles:
            harness.service.request_cancel(TENANT, job.job_id, now=NOW)

    assert (
        execute_job(
            harness.service, TENANT, job.job_id, "worker", step_hook=cancel, now=FixedClock().now
        )
        == "CANCELLED"
    )
    assert harness.cache.reads == reads
    assert [row.role for row in harness.artifacts.rows] == roles
    harness.assert_objects_match_rows(job.job_id)


def test_lost_lease_stops_before_next_write(harness: Harness) -> None:
    job = harness.create()
    moment = NOW

    def expire(name: str) -> None:
        nonlocal moment
        if name == "BEFORE_PUBLICATION" and harness.artifacts.rows:
            moment += timedelta(seconds=job.timeout_seconds + 1)
            harness.service.expire_leases(moment)

    assert (
        execute_job(
            harness.service, TENANT, job.job_id, "worker", step_hook=expire, now=lambda: moment
        )
        == "LOST"
    )
    assert harness.service.get_status(TENANT, job.job_id).state == "TIMED_OUT"
    assert [row.role for row in harness.artifacts.rows] == ["patch"]
    harness.assert_objects_match_rows(job.job_id)


def test_partial_storage_failure_is_compensated_and_retry_skips_existing(harness: Harness) -> None:
    job = harness.create()
    harness.artifacts.fail_role = "mask"
    assert (
        execute_job(harness.service, TENANT, job.job_id, "worker", now=FixedClock().now) == "FAILED"
    )
    assert harness.service.get_status(TENANT, job.job_id).error_code == "ARTIFACT_STORAGE_FAILED"
    (patch,) = harness.artifacts.rows
    assert patch.role == "patch"
    harness.assert_objects_match_rows(job.job_id)
    harness.artifacts.fail_role = None
    harness.service.retry(TENANT, job.job_id, now=NOW)
    assert (
        execute_job(harness.service, TENANT, job.job_id, "worker", now=FixedClock().now)
        == "SUCCEEDED"
    )
    assert harness.artifacts.rows[0] == patch
    assert [row.role for row in harness.artifacts.rows] == list(EXPECTED)
    harness.assert_objects_match_rows(job.job_id)


@pytest.mark.parametrize("failure", ["list", "object-store"])
def test_other_storage_errors(
    harness: Harness, monkeypatch: pytest.MonkeyPatch, failure: str
) -> None:
    if failure == "list":
        harness.artifacts.list_error = DatabaseError(PRIVATE)
    else:

        def fail(*args: object, **kwargs: object) -> None:
            raise ObjectStoreError(PRIVATE)

        monkeypatch.setattr(harness.store, "put_staged", fail)
    job = harness.create()
    assert (
        execute_job(harness.service, TENANT, job.job_id, "worker", now=FixedClock().now) == "FAILED"
    )
    assert harness.service.get_status(TENANT, job.job_id).error_code == "ARTIFACT_STORAGE_FAILED"
    assert not harness.root.exists()


@pytest.mark.parametrize("cache_configured", [False, True])
def test_worker_starts_when_preview_is_unconfigured(
    harness: Harness, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, cache_configured: bool
) -> None:
    environ = settings(tmp_path / "missing-cache-directory", tmp_path / "artifacts")
    for name, value in environ.items():
        monkeypatch.setenv(name, value)
    if not cache_configured:
        monkeypatch.delenv("GEO_JOB_ARTIFACT_ROOT")
    monkeypatch.setenv("GEO_REDIS_URL", "redis://127.0.0.1:1/0")
    build_worker_app()
    preview = harness.create()
    noop = harness.create(job_type="noop_check")
    assert (
        execute_job(harness.service, TENANT, preview.job_id, "worker", now=FixedClock().now)
        == "FAILED"
    )
    assert harness.service.get_status(TENANT, preview.job_id).error_code == "PREVIEW_NOT_CONFIGURED"
    assert (
        execute_job(harness.service, TENANT, noop.job_id, "worker", now=FixedClock().now)
        == "SUCCEEDED"
    )


def test_preview_message_contains_only_job_and_tenant_ids(
    harness: Harness, monkeypatch: pytest.MonkeyPatch
) -> None:
    adapter = load_redis_adapter()
    app = adapter.build_celery_app("memory://")
    messages: list[tuple[str, dict[str, object]]] = []

    def send_task(name: str, **kwargs: object) -> None:
        messages.append((name, kwargs))

    monkeypatch.setattr(app, "send_task", send_task)
    harness.service = JobService(harness.jobs, adapter.CeleryJobQueue(app))
    job = harness.create({"extra": PRIVATE})
    assert len(messages) == 1
    name, message = messages[0]
    assert name == adapter.RUN_JOB_TASK
    assert message["args"] == [str(TENANT), str(job.job_id)]
    assert PRIVATE not in repr(message)
