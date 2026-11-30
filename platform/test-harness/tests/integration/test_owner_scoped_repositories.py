"""GEO-0203: owner-scoped repositories (SQLite in-memory for logic, PostGIS when available)."""

import importlib.util
import os
import re
import sqlite3
import sys
from datetime import UTC, datetime
from pathlib import Path
from types import ModuleType
from typing import Any
from uuid import UUID, uuid4

import pytest

from contexts.catalog.adapters.persistence.data_source_repository import DataSourceRepository
from contexts.catalog.adapters.persistence.license_attestation_repository import (
    LicenseAttestationRepository,
)
from contexts.catalog.domain.data_source import (
    Affine,
    Bounds,
    DataSource,
    GeoSpec,
    NoData,
    NoDataMode,
    SourceKind,
)
from contexts.catalog.domain.data_source import Scope as CatalogScope
from contexts.catalog.domain.provider_policy import LicenseAttestation
from contexts.editing.adapters.persistence.edit_operation_repository import (
    EditOperationRepository,
    OutboxIntegrityError,
)
from contexts.editing.domain.edit_job import EditJob
from contexts.editing.domain.edit_job_state_machine import EditJobStatus
from contexts.editing.domain.edit_operation import EditOperation, EditOperationKind
from contexts.editing.domain.errors import EditJobVersionConflictError
from contexts.processing.adapters.persistence.workflow_job_repository import (
    WorkflowJob,
    WorkflowJobRepository,
)
from contexts.projects.adapters.persistence.project_repository import ProjectRepository
from contexts.projects.domain.geo_0101_modelar_project_scene_e_layer import (
    LayerKind,
    LayerReference,
    Project,
    Scene,
    Scope,
)
from contexts.raster.adapters.persistence.raster_asset_repository import (
    RasterAsset,
    RasterAssetRepository,
)

pytestmark = pytest.mark.integration_database

ROOT = Path(__file__).resolve().parents[4]


def load_audit_module() -> ModuleType:
    """`platform/` is not an importable package (it would shadow the stdlib): load by path."""
    path = ROOT / "platform/observability/adapters/persistence/audit_record_repository.py"
    spec = importlib.util.spec_from_file_location("audit_record_repository", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses resolve annotations through sys.modules
    spec.loader.exec_module(module)
    return module


MIGRATION = ROOT / "migrations/bootstrap/0003_geo_0203_implementar_repositorios.sql"
REPOSITORY_FILES = [
    "contexts/projects/adapters/persistence/project_repository.py",
    "contexts/catalog/adapters/persistence/data_source_repository.py",
    "contexts/catalog/adapters/persistence/license_attestation_repository.py",
    "contexts/editing/adapters/persistence/edit_operation_repository.py",
    "contexts/processing/adapters/persistence/workflow_job_repository.py",
    "contexts/raster/adapters/persistence/raster_asset_repository.py",
    "platform/observability/adapters/persistence/audit_record_repository.py",
]

SCHEMA = """
CREATE TABLE project (project_id TEXT PRIMARY KEY, name TEXT NOT NULL, tenant_id TEXT,
    organization_id TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP, archived_at TIMESTAMP);
CREATE TABLE asset (asset_id TEXT PRIMARY KEY, project_id TEXT NOT NULL, name TEXT NOT NULL,
    asset_type TEXT NOT NULL DEFAULT 'RASTER', epsg INTEGER, nodata REAL, content_sha256 TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE run_registry (run_id TEXT PRIMARY KEY, project_id TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'QUEUED', lineage TEXT NOT NULL,
    run_type TEXT NOT NULL DEFAULT 'WORKFLOW_JOB', created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE scene (scene_id TEXT PRIMARY KEY, project_id TEXT NOT NULL, name TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE layer (layer_id TEXT PRIMARY KEY, scene_id TEXT NOT NULL, project_id TEXT NOT NULL,
    kind TEXT NOT NULL, asset_id TEXT NOT NULL, z_index INTEGER NOT NULL, opacity REAL NOT NULL,
    active INTEGER NOT NULL DEFAULT 1, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE UNIQUE INDEX one_base ON layer (scene_id) WHERE kind = 'BASE' AND active;
CREATE TABLE data_source (data_source_id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL,
    organization_id TEXT NOT NULL, source_id TEXT NOT NULL, owner_principal_id TEXT NOT NULL,
    kind TEXT NOT NULL, location TEXT NOT NULL, provider_policy_id TEXT NOT NULL,
    provider_id TEXT NOT NULL, license_text_hash TEXT, geo_spec TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE (tenant_id, source_id));
CREATE TABLE license_attestation (attestation_id TEXT PRIMARY KEY, provider_policy_id TEXT,
    provider_id TEXT, policy_version TEXT, attested_by TEXT, attested_at TEXT, tenant_id TEXT,
    project_id TEXT, source_id TEXT, text_hash TEXT, valid_until TEXT, terms_id TEXT,
    terms_version INTEGER, accepted_capabilities TEXT, bbox TEXT);
CREATE TABLE edit_job (edit_job_id TEXT PRIMARY KEY, edit_session_id TEXT NOT NULL,
    tenant_id TEXT NOT NULL, organization_id TEXT NOT NULL, project_id TEXT NOT NULL,
    operation_kind TEXT NOT NULL, status TEXT NOT NULL, version INTEGER NOT NULL,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE editing_outbox (event_id TEXT PRIMARY KEY, edit_job_id TEXT NOT NULL,
    event_type TEXT NOT NULL, payload TEXT NOT NULL, input_hash TEXT NOT NULL,
    processed_at TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE (edit_job_id, input_hash));
CREATE TABLE audit_record (seq INTEGER PRIMARY KEY AUTOINCREMENT, audit_id TEXT NOT NULL UNIQUE,
    actor_id TEXT, action TEXT, resource_type TEXT, resource_id TEXT, correlation_id TEXT,
    occurred_at TEXT, payload TEXT, prev_hash TEXT NOT NULL UNIQUE, record_hash TEXT);
"""


class PercentConnection:
    """Test double of the psycopg connection API (``%s`` binds) over a SQLite tenant database."""

    def __init__(self) -> None:
        self.raw = sqlite3.connect(":memory:")
        self.raw.create_function("ST_AsEWKT", 1, lambda value: value)  # PostGIS function double
        self.raw.executescript(SCHEMA)
        self.statements: list[str] = []

    def execute(self, query: str, params: Any = ()) -> sqlite3.Cursor:
        self.statements.append(query)
        return self.raw.execute(query.replace("%s", "?"), tuple(params))


def uuid7() -> UUID:
    raw = bytearray(uuid4().bytes)
    raw[6] = (raw[6] & 0x0F) | 0x70
    raw[8] = (raw[8] & 0x3F) | 0x80
    return UUID(bytes=bytes(raw))


@pytest.fixture
def tenant_a() -> PercentConnection:
    return PercentConnection()


@pytest.fixture
def tenant_b() -> PercentConnection:
    return PercentConnection()


def _project() -> Project:
    scope = Scope("tenant-a", "org-1", str(uuid4()))
    base = LayerReference(scope, str(uuid4()), LayerKind.BASE, "asset-1")
    over = LayerReference(scope, str(uuid4()), LayerKind.OVERLAY, "asset-2", 1, 0.5)
    return Project(scope, "Demo", (Scene(scope, str(uuid4()), "S1", base, (over,)),))


def test_project_aggregate_roundtrip_and_overlay_removal_never_deletes(
    tenant_a: PercentConnection,
) -> None:
    repo = ProjectRepository(tenant_a)
    project = _project()
    repo.save(project)
    assert repo.by_id(project.scope.project_id) == project
    assert repo.find(name="Demo") == [project]
    scene = project.scenes[0]
    trimmed = project.replace_scene(scene.remove_overlay(scene.overlays[0].layer_id))
    repo.save(trimmed)
    assert repo.by_id(project.scope.project_id) == trimmed
    assert tenant_a.raw.execute("SELECT count(*) FROM layer").fetchone() == (2,)
    assert not any("DELETE" in s.upper() for s in tenant_a.statements)


def test_project_save_is_by_id_scoped_to_the_tenant_schema(
    tenant_a: PercentConnection, tenant_b: PercentConnection
) -> None:
    project = _project()
    ProjectRepository(tenant_a).save(project)
    assert ProjectRepository(tenant_b).by_id(project.scope.project_id) is None
    assert ProjectRepository(tenant_b).find() == []
    with pytest.raises(ValueError, match="UUID"):
        ProjectRepository(tenant_a).by_id("1' OR '1'='1")


def _source() -> DataSource:
    spec = GeoSpec(
        4326, Affine(0.1, 0, 0.0, 0, -0.1, 1.0), Bounds(0.0, 0.0, 1.0, 1.0), NoData(NoDataMode.NAN)
    )
    return DataSource(
        scope=CatalogScope("tenant-a", "org-1"),
        source_id="src-1",
        owner_principal_id="user-1",
        kind=SourceKind.GEOTIFF,
        location="s3://bucket/a.tif",
        provider_policy_id="policy-1",
        spec=spec,
        data_source_id=uuid7(),
        provider_id="provider-1",
    )


def test_catalog_repositories_roundtrip_and_tenant_isolation(
    tenant_a: PercentConnection, tenant_b: PercentConnection
) -> None:
    source = _source()
    DataSourceRepository(tenant_a).save(source)
    assert DataSourceRepository(tenant_a).by_id(source.data_source_id) == source
    assert DataSourceRepository(tenant_a).find(tenant_id="tenant-a") == [source]
    assert DataSourceRepository(tenant_b).by_id(source.data_source_id) is None

    att = LicenseAttestation(
        attestation_id=uuid7(),
        provider_policy_id="policy-1",
        provider_id="provider-1",
        policy_version="1",
        attested_by="user-1",
        attested_at=datetime(2026, 1, 1, tzinfo=UTC),
        tenant_id="tenant-a",
        project_id="p",
        source_id="src-1",
        text_hash="a" * 64,
    )
    repo = LicenseAttestationRepository(tenant_a)
    repo.save(att)
    repo.save(att)  # immutable: second save is ignored
    assert repo.by_id(att.attestation_id) == att
    assert repo.find(tenant_id="tenant-a", source_id="src-1") == [att]
    assert LicenseAttestationRepository(tenant_b).by_id(att.attestation_id) is None


def _job() -> EditJob:
    return EditJob(
        uuid7(), "session-1", uuid7(), uuid7(), uuid7(), EditOperation(EditOperationKind.ADD)
    )


def test_edit_job_roundtrip_optimistic_lock_and_outbox(
    tenant_a: PercentConnection, tenant_b: PercentConnection
) -> None:
    repo = EditOperationRepository(tenant_a)
    job = _job()
    repo.save(job)
    updated, event = job.transition(EditJobStatus.READY, expected_version=1)
    repo.save(updated, event)
    assert repo.by_id(job.edit_job_id) == updated
    assert repo.find(project_id=job.project_id, status=EditJobStatus.READY) == [updated]
    assert EditOperationRepository(tenant_b).by_id(job.edit_job_id) is None
    with pytest.raises(EditJobVersionConflictError):
        repo.save(updated)  # stale insert of an existing id
    stale, _ = job.transition(EditJobStatus.REJECTED, expected_version=1)
    with pytest.raises(EditJobVersionConflictError):
        repo.save(stale)  # version 2 already stored

    ((event_id, _payload, _digest),) = repo.pending_events()
    assert repo.mark_processed(event_id) is True
    assert repo.mark_processed(event_id) is False  # replay is a no-op
    assert repo.pending_events() == []


def test_outbox_tampering_is_detected(tenant_a: PercentConnection) -> None:
    repo = EditOperationRepository(tenant_a)
    job = _job()
    repo.save(job)
    updated, event = job.transition(EditJobStatus.READY, expected_version=1)
    repo.save(updated, event)
    tenant_a.raw.execute("UPDATE editing_outbox SET payload = payload || ' '")
    ((event_id, _p, _h),) = repo.pending_events()
    with pytest.raises(OutboxIntegrityError):
        repo.mark_processed(event_id)


def test_workflow_job_and_raster_asset_use_discriminators(
    tenant_a: PercentConnection, tenant_b: PercentConnection
) -> None:
    project_id = uuid4()
    job = WorkflowJob(uuid4(), project_id, "QUEUED", "GEO-0203@1.2")
    jobs = WorkflowJobRepository(tenant_a)
    jobs.save(job)
    jobs.save(WorkflowJob(job.run_id, project_id, "RUNNING", "GEO-0203@1.2"))
    assert jobs.by_id(job.run_id) == WorkflowJob(job.run_id, project_id, "RUNNING", "GEO-0203@1.2")
    assert jobs.find(project_id=project_id, status="RUNNING")
    assert WorkflowJobRepository(tenant_b).by_id(job.run_id) is None
    foreign = uuid4()
    tenant_a.raw.execute(
        "INSERT INTO run_registry (run_id, project_id, lineage, run_type) "
        "VALUES (?, ?, 'x', 'OTHER')",
        (str(foreign), str(project_id)),
    )
    assert jobs.by_id(foreign) is None

    asset = RasterAsset(uuid4(), project_id, "dem", 4326, -9999.0, "b" * 64)
    assets = RasterAssetRepository(tenant_a)
    assets.save(asset)
    assert assets.by_id(asset.asset_id) == asset
    assert assets.find(project_id=project_id) == [asset]
    assert RasterAssetRepository(tenant_b).by_id(asset.asset_id) is None
    other = uuid4()
    tenant_a.raw.execute(
        "INSERT INTO asset (asset_id, project_id, name, asset_type) VALUES (?, ?, 'v', 'VECTOR')",
        (str(other), str(project_id)),
    )
    assert assets.by_id(other) is None
    assert [a.asset_id for a in assets.find(project_id=project_id)] == [asset.asset_id]


def test_audit_chain_is_append_only_and_tamper_evident(
    tenant_a: PercentConnection, tenant_b: PercentConnection
) -> None:
    audit = load_audit_module()
    repo = audit.AuditRecordRepository(tenant_a)

    def record(action: str) -> Any:
        return audit.AuditRecord(
            uuid7(), "user-1", action, "project", "p-1", "corr-1", datetime.now(UTC), {"n": 1}
        )

    first, second = repo.save(record("CREATE")), repo.save(record("UPDATE"))
    assert first.prev_hash == audit.GENESIS_HASH and second.prev_hash == first.record_hash
    assert repo.by_id(first.audit_id) == first
    assert [r.action for r in repo.find(resource_type="project", resource_id="p-1")] == [
        "CREATE",
        "UPDATE",
    ]
    assert repo.verify_chain() == 2
    assert audit.AuditRecordRepository(tenant_b).by_id(first.audit_id) is None
    assert not any(s.lstrip().upper().startswith(("UPDATE", "DELETE")) for s in tenant_a.statements)
    with pytest.raises(ValueError, match="credentials"):
        audit.AuditRecord(
            uuid7(), "u", "a", "t", "r", "c", datetime.now(UTC), {"nested": {"api_token": "x"}}
        )
    tenant_a.raw.execute(
        "UPDATE audit_record SET action = 'FORGED' WHERE audit_id = ?", (str(first.audit_id),)
    )
    with pytest.raises(audit.AuditIntegrityError):
        repo.verify_chain()


@pytest.mark.parametrize("relative", REPOSITORY_FILES)
def test_repositories_emit_no_ddl_delete_role_switch_or_import_across_contexts(
    relative: str,
) -> None:
    text = (ROOT / relative).read_text(encoding="utf-8")
    assert not re.search(
        r"\b(DELETE\s+FROM|DROP|TRUNCATE|CREATE\s+TABLE|ALTER\s+(TABLE|ROLE))", text
    )
    assert not re.search(r"SET\s+(LOCAL\s+)?ROLE|migration_role|psycopg\.connect", text, re.I)
    own = relative.split("/")[1] if relative.startswith("contexts/") else "platform"
    for imported in re.findall(r"^from (contexts\.\w+)", text, re.M):
        assert imported == f"contexts.{own}"


def test_migration_0003_follows_the_0002_pattern() -> None:
    text = "\n".join(
        line
        for line in MIGRATION.read_text(encoding="utf-8").splitlines()
        if not line.lstrip().startswith("--")
    )
    assert not re.search(
        r"CREATE TABLE (IF NOT EXISTS )?tenant_local\.(asset|run_registry)\b", text
    )
    assert "ADD COLUMN IF NOT EXISTS" in text
    assert text.count("OWNER TO migration_role") == 7
    assert "FROM PUBLIC" in text and "TO PUBLIC" not in text
    assert not re.search(r"GRANT\s+ALL|GRANT[^;]*\bDELETE|SUPERUSER", text, re.I)
    # Append-only evidence never receives UPDATE.
    assert re.search(
        r"GRANT SELECT, INSERT ON TABLE\s+tenant_local\.license_attestation, "
        r"tenant_local\.audit_record TO runtime_role",
        text,
    )


@pytest.fixture
def runtime_database() -> Any:
    if os.getenv("GEO0202_TEST_DATABASE") != "1":
        pytest.skip("requires a dedicated local PostGIS scaffold database")
    from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
        ConnectionFactory,
        TenantResolver,
        TransactionManager,
    )
    from infra.postgres.bootstrap import geo_0202_configurar_postgresql_postgis as setup

    setup.bootstrap()
    return TransactionManager(ConnectionFactory(TenantResolver()))


def test_postgres_runtime_role_roundtrip_and_no_delete(runtime_database: Any) -> None:
    import psycopg

    project = _project()
    with runtime_database.transaction("local") as connection:
        repo = ProjectRepository(connection)
        repo.save(project)
        assert repo.by_id(project.scope.project_id) == project
        source = _source()
        DataSourceRepository(connection).save(source)  # exercises the jsonb geo_spec cast
        assert DataSourceRepository(connection).by_id(source.data_source_id) == source
        # audit_record.seq is GENERATED ALWAYS AS IDENTITY: INSERT on the table suffices,
        # no USAGE on the sequence is granted (proved here as the runtime role).
        audit = load_audit_module()
        audit_repo = audit.AuditRecordRepository(connection)
        sealed = audit_repo.save(
            audit.AuditRecord(
                uuid7(), "user-1", "CREATE", "project", "p-1", "corr-1", datetime.now(UTC), {"n": 1}
            )
        )
        assert audit_repo.by_id(sealed.audit_id) == sealed
        with pytest.raises(psycopg.errors.InsufficientPrivilege), connection.transaction():
            connection.execute("DELETE FROM layer")
        with pytest.raises(psycopg.errors.InsufficientPrivilege), connection.transaction():
            connection.execute("CREATE TABLE tenant_local.rogue (id int)")
        with pytest.raises(psycopg.errors.InsufficientPrivilege), connection.transaction():
            connection.execute("UPDATE audit_record SET action = 'x'")
