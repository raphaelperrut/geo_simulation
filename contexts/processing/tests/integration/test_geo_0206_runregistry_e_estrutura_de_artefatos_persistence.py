"""PostGIS coverage of the GEO-0206 repository and bootstrap grants."""

from __future__ import annotations

import os
from collections.abc import Iterator
from dataclasses import replace
from hashlib import sha256
from typing import TYPE_CHECKING
from uuid import uuid4

import pytest

from contexts.processing.adapters.persistence.geo_0206_runregistry_e_estrutura_de_artefatos import (
    RunRegistryRepository,
    RunScope,
)
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    local_connection_settings,
    required_setting,
)
from infra.postgres.bootstrap import geo_0202_configurar_postgresql_postgis as setup

if TYPE_CHECKING:
    from psycopg import Connection

pytestmark = pytest.mark.integration_database


@pytest.fixture
def database() -> Iterator[tuple[Connection, RunScope]]:
    if os.getenv("GEO0202_TEST_DATABASE") != "1":
        pytest.skip("Requires the dedicated PostgreSQL/PostGIS CI database")

    from psycopg import Connection

    setup.bootstrap()
    admin, admin_password = (
        required_setting("POSTGRES_USER"),
        required_setting("POSTGRES_PASSWORD"),
    )
    with (
        Connection.connect(
            **local_connection_settings(),  # type: ignore[arg-type]
            user=admin,
            password=admin_password,
            autocommit=True,
        ) as connection,
        connection.transaction(force_rollback=True),
    ):
        connection.execute("SET LOCAL search_path TO pg_catalog, tenant_local, postgis")
        scope = RunScope("local", f"org-{uuid4()}", uuid4())
        connection.execute(
            "INSERT INTO project (tenant_id, organization_id, project_id, name) "
            "VALUES (%s, %s, %s, 'GEO-0206')",
            scope.filters,
        )
        yield connection, scope


def test_scoped_run_and_append_only_artifact_versions(
    database: tuple[Connection, RunScope],
) -> None:
    connection, scope = database
    other_project = replace(scope, project_id=uuid4())
    connection.execute(
        "INSERT INTO project (tenant_id, organization_id, project_id, name) "
        "VALUES (%s, %s, %s, 'Other GEO-0206 project')",
        other_project.filters,
    )
    connection.execute("SET LOCAL ROLE runtime_role")
    repository = RunRegistryRepository(connection, scope)
    run = repository.create_run("example", "1.0", {"value": 1})
    assert run is not None
    assert run.status == "QUEUED"
    assert repository.get_run(run.run_id) == run
    other_run = repository.create_run("example", "1.0", {})
    assert other_run is not None

    page = repository.list_artifacts(run.run_id, limit=1, offset=0)
    assert page is not None and len(page) == 1
    metadata = page[0]
    assert metadata.artifact_type == "RUN_METADATA"
    assert repository.get_artifact(run.run_id, metadata.artifact_id) == metadata
    content = repository.get_content(run.run_id, metadata.artifact_id)
    assert content is not None
    assert set(content) == {"workflow_name", "workflow_version", "inputs_digest", "generated_at"}
    assert content["inputs_digest"] == sha256(b'{"value":1}').hexdigest()
    assert connection.execute(
        "SELECT logical_key FROM run_artifact WHERE artifact_id = %s", (metadata.artifact_id,)
    ).fetchone() == (f"local/runs/{run.run_id}/run_metadata.json",)
    assert repository.get_content(other_run.run_id, metadata.artifact_id) is None
    assert repository.get_artifact(other_run.run_id, metadata.artifact_id) is None

    for foreign_scope in (
        replace(scope, tenant_id="another-tenant"),
        replace(scope, organization_id="another-organization"),
        other_project,
    ):
        foreign = RunRegistryRepository(connection, foreign_scope)
        assert foreign.get_run(run.run_id) is None
        assert foreign.list_artifacts(run.run_id, limit=1, offset=0) is None
        assert foreign.get_artifact(run.run_id, metadata.artifact_id) is None
        assert foreign.get_content(run.run_id, metadata.artifact_id) is None
        assert foreign.insert_artifact(run.run_id, "run_metadata.json", content={}) is None
    for foreign_scope in (
        replace(scope, tenant_id="another-tenant"),
        replace(scope, organization_id="another-organization"),
    ):
        result = RunRegistryRepository(connection, foreign_scope).create_run("example", "1.0", {})
        assert result is None

    updated = repository.insert_artifact(run.run_id, "run_metadata.json", content={"version": 2})
    assert updated is not None and updated.artifact_id == metadata.artifact_id
    assert updated.sha256 == sha256(b'{"version":2}').hexdigest()
    assert updated.size_bytes == len(b'{"version":2}')
    assert repository.get_content(run.run_id, metadata.artifact_id) == {"version": 2}
    assert connection.execute(
        "SELECT content FROM run_artifact WHERE artifact_id = %s ORDER BY seq",
        (metadata.artifact_id,),
    ).fetchall() == [(content,), ({"version": 2},)]

    log = repository.insert_artifact(
        run.run_id,
        "logs/0",
        sha256=sha256(b"log").hexdigest(),
        size_bytes=3,
        media_type="text/plain",
    )
    reference = repository.insert_artifact(
        run.run_id, str(uuid4()), sha256="a" * 64, size_bytes=20, media_type="image/tiff"
    )
    assert log is not None and reference is not None
    assert repository.get_content(run.run_id, log.artifact_id) is None
    expected = ["MODEL_METADATA", "RUN_METADATA", "LOG", "REFERENCE"]
    for offset, kind in enumerate(expected):
        page = repository.list_artifacts(run.run_id, limit=1, offset=offset)
        assert page is not None and [artifact.artifact_type for artifact in page] == [kind]
    assert repository.list_artifacts(run.run_id, limit=1, offset=len(expected)) == []


def test_runtime_cannot_update_or_delete_artifacts(database: tuple[Connection, RunScope]) -> None:
    from psycopg import errors

    connection, _ = database
    connection.execute("SET LOCAL ROLE runtime_role")
    assert connection.execute(
        """
        SELECT has_table_privilege('tenant_local.run_artifact', 'SELECT'),
               has_table_privilege('tenant_local.run_artifact', 'INSERT'),
               has_table_privilege('tenant_local.run_artifact', 'UPDATE'),
               has_table_privilege('tenant_local.run_artifact', 'DELETE')
        """
    ).fetchone() == (True, True, False, False)
    for sql in ("UPDATE run_artifact SET media_type = 'test'", "DELETE FROM run_artifact"):
        with pytest.raises(errors.InsufficientPrivilege), connection.transaction():
            connection.execute(sql)


def test_other_run_types_are_excluded(database: tuple[Connection, RunScope]) -> None:
    connection, scope = database
    # Simulate a future discriminator in an isolated transaction that always rolls back.
    connection.execute("ALTER TABLE run_registry DROP CONSTRAINT run_registry_run_type_check")
    run_id, artifact_id = uuid4(), uuid4()
    connection.execute(
        "INSERT INTO run_registry (run_id, project_id, lineage, run_type) "
        "VALUES (%s, %s, '{}', 'OTHER')",
        (run_id, scope.project_id),
    )
    connection.execute(
        "INSERT INTO run_artifact "
        "(artifact_id, run_id, logical_key, artifact_type, sha256, size_bytes, "
        "media_type, content) "
        "VALUES (%s, %s, %s, 'RUN_METADATA', %s, 2, 'application/json', '{}')",
        (artifact_id, run_id, f"local/runs/{run_id}/run_metadata.json", sha256(b"{}").hexdigest()),
    )
    connection.execute("SET LOCAL ROLE runtime_role")
    repository = RunRegistryRepository(connection, scope)
    assert repository.get_run(run_id) is None
    assert repository.list_artifacts(run_id, limit=10, offset=0) is None
    assert repository.get_artifact(run_id, artifact_id) is None
    assert repository.get_content(run_id, artifact_id) is None
    assert repository.insert_artifact(run_id, "run_metadata.json", content={}) is None
    created = repository.create_run("example", "1", {})
    assert created is not None
    assert connection.execute(
        "SELECT run_type FROM run_registry WHERE run_id = %s", (created.run_id,)
    ).fetchone() == ("WORKFLOW_JOB",)
