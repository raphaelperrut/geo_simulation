"""GEO-0901 tombstones on real PostgreSQL under runtime_role."""

import os
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from contexts.storage.adapters.persistence.geo_0903_persistir_artefatos_de_job import (
    JobArtifactRepository,
)
from contexts.storage.application.geo_0903_persistir_artefatos_de_job import (
    JobArtifactTombstoneRecord,
    _new_id,
)
from contexts.storage.domain.retention import Provenance
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
)
from infra.postgres.bootstrap.geo_0202_configurar_postgresql_postgis import bootstrap

pytestmark = [
    pytest.mark.integration_database,
    pytest.mark.skipif(
        os.getenv("GEO0202_TEST_DATABASE") != "1",
        reason="NOT_EXECUTED: requires a dedicated PostGIS scaffold database",
    ),
]

_INSERT = """
    INSERT INTO job_artifact_tombstone (
        artifact_id, tenant_id, project_id, job_id, role, sha256, metadata_hash,
        retention_class, state, reason, audit_reference, provenance_actor,
        created_at, deleted_at, recorded_at
    ) VALUES (
        %(artifact_id)s, %(tenant_id)s, %(project_id)s, %(job_id)s, 'mask', %(sha256)s,
        %(metadata_hash)s, %(retention_class)s, %(state)s, %(reason)s, %(audit_reference)s,
        'maintenance_sweep', %(created_at)s, %(deleted_at)s, %(recorded_at)s
    )
"""


@pytest.fixture(scope="module")
def transactions() -> TransactionManager:
    bootstrap()
    return TransactionManager(ConnectionFactory(TenantResolver()))


def _pending() -> JobArtifactTombstoneRecord:
    now = datetime.now(UTC)
    artifact_id = _new_id()
    return JobArtifactTombstoneRecord(
        artifact_id,
        _new_id(),
        _new_id(),
        _new_id(),
        "mask",
        "a" * 64,
        "b" * 64,
        "ephemeral",
        "expired-15d",
        f"geo-0901:collect:{artifact_id}",
        now - timedelta(days=16),
        None,
        Provenance("maintenance_sweep", "geo-0901", now),
    )


def _values(record: JobArtifactTombstoneRecord) -> dict[str, object]:
    return {
        **vars(record),
        "state": record.state,
        "recorded_at": record.provenance.recorded_at,
    }


def test_roundtrip_status_tenant_and_project(transactions: TransactionManager) -> None:
    repo = JobArtifactRepository(transactions)
    pending = _pending()
    foreign = _pending()
    same_tenant_other_project = replace(_pending(), tenant_id=pending.tenant_id)
    for row in (pending, foreign, same_tenant_other_project):
        assert repo.insert_tombstone(row) == row
    ids = [pending.artifact_id, foreign.artifact_id, same_tenant_other_project.artifact_id]
    assert repo.list_tombstoned_ids(pending.tenant_id, ids) == set()
    visible_tombstones = {pending.artifact_id, same_tenant_other_project.artifact_id}
    assert repo.list_ids_with_tombstone(pending.tenant_id, ids) == visible_tombstones
    assert repo.list_ids_with_tombstone(foreign.tenant_id, [pending.artifact_id]) == set()
    assert repo.list_pending_tombstones(pending.tenant_id, 1) == [pending]
    assert repo.list_pending_tombstones(pending.tenant_id, 10) == [
        pending,
        same_tenant_other_project,
    ]
    assert repo.list_pending_tombstones(pending.tenant_id, 10, project_id=pending.project_id) == [
        pending
    ]
    assert repo.list_pending_tombstones(foreign.tenant_id, 10) == [foreign]

    done = replace(pending, deleted_at=pending.provenance.recorded_at)
    assert repo.insert_tombstone(done) == done
    assert repo.insert_tombstone(done) == done
    assert repo.list_tombstoned_ids(pending.tenant_id, ids) == {pending.artifact_id}
    assert repo.list_tombstoned_ids(foreign.tenant_id, ids) == set()
    assert repo.list_ids_with_tombstone(pending.tenant_id, ids) == visible_tombstones
    assert repo.list_pending_tombstones(pending.tenant_id, 10) == [same_tenant_other_project]
    with transactions.transaction("local") as connection:
        assert connection.execute(
            "SELECT state FROM job_artifact_tombstone WHERE tenant_id = %s AND artifact_id = %s "
            "ORDER BY state",
            (pending.tenant_id, pending.artifact_id),
        ).fetchall() == [("DELETED",), ("PENDING",)]


@pytest.mark.parametrize("state", ["PENDING", "DELETED"])
def test_unique_by_artifact_and_state(transactions: TransactionManager, state: str) -> None:
    from psycopg import errors

    row = _pending()
    if state == "DELETED":
        row = replace(row, deleted_at=row.provenance.recorded_at)
    values = _values(row)
    with transactions.transaction("local") as connection:
        connection.execute(_INSERT, values)
        with pytest.raises(errors.UniqueViolation), connection.transaction():
            connection.execute(_INSERT, values)


@pytest.mark.parametrize("operation", ["UPDATE", "DELETE"])
def test_runtime_cannot_mutate_rows(transactions: TransactionManager, operation: str) -> None:
    from psycopg import errors

    row = _pending()
    query = (
        "UPDATE job_artifact_tombstone SET reason = 'changed' WHERE artifact_id = %s"
        if operation == "UPDATE"
        else "DELETE FROM job_artifact_tombstone WHERE artifact_id = %s"
    )
    with transactions.transaction("local") as connection:
        assert connection.execute(
            "SELECT has_table_privilege('job_artifact_tombstone', 'UPDATE'),"
            " has_table_privilege('job_artifact_tombstone', 'DELETE')"
        ).fetchone() == (False, False)
        connection.execute(_INSERT, _values(row))
        with pytest.raises(errors.InsufficientPrivilege), connection.transaction():
            connection.execute(query, (row.artifact_id,))


@pytest.mark.parametrize(
    "changes",
    [
        {"reason": "ab"},
        {"reason": "x" * 501},
        {"state": "DELETED"},
        {"deleted_at": datetime(2026, 1, 1, tzinfo=UTC)},
        {"sha256": "g" * 64},
        {"metadata_hash": "a" * 63},
        {"audit_reference": "bad/uri"},
        {"retention_class": "audit"},
    ],
)
def test_database_rejects_invalid_tombstones(
    transactions: TransactionManager, changes: dict[str, object]
) -> None:
    from psycopg import errors

    values = _values(_pending())
    values.update(changes)
    with (
        transactions.transaction("local") as connection,
        pytest.raises(errors.CheckViolation),
        connection.transaction(),
    ):
        connection.execute(_INSERT, values)
