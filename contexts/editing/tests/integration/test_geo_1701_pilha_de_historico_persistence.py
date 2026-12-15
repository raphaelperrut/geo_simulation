"""GEO-1701 layered edit history on real PostgreSQL under runtime_role (runs only in CI)."""

import os
from uuid import uuid4

import pytest

from contexts.editing.adapters.persistence.geo_1701_pilha_de_historico import (
    EditHistoryRepository,
    InvalidTransitionError,
    RevisionNotFoundError,
    SessionNotFoundError,
    VersionConflictError,
)
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
)
from infra.postgres.bootstrap import geo_0202_configurar_postgresql_postgis as setup

# PERSISTENCE_MIGRATION + GEO_NUMERIC_FIXTURE (layer_order and version are exact integers).
pytestmark = [
    pytest.mark.integration_database,
    pytest.mark.geo,
    pytest.mark.skipif(
        os.getenv("GEO0202_TEST_DATABASE") != "1",
        reason="NOT_EXECUTED: requires a dedicated PostGIS scaffold database",
    ),
]


@pytest.fixture(scope="module")
def transactions() -> TransactionManager:
    setup.bootstrap()
    return TransactionManager(ConnectionFactory(TenantResolver()))


@pytest.fixture
def repo(transactions: TransactionManager) -> EditHistoryRepository:
    return EditHistoryRepository(transactions, tenant_id=f"t-{uuid4().hex}")


def _edit(n: int) -> dict[str, object]:
    return {
        "model_id": "model-a",
        "params": {"strength": n / 10, "seed": n},
        "before_ref": f"s3://bucket/before-{n}",
        "after_ref": f"s3://bucket/after-{n}",
        "mask_ref": f"s3://bucket/mask-{n}",
    }


def test_append_orders_layers_and_links_parent(repo: EditHistoryRepository) -> None:
    session = repo.create_session()
    assert session.version == 1 and session.active_revision_id is None
    first = repo.append(session.session_id, expected_version=1, **_edit(1))  # type: ignore[arg-type]
    second = repo.append(session.session_id, expected_version=2, **_edit(2))  # type: ignore[arg-type]
    assert (first.layer_order, second.layer_order) == (0, 1)
    assert first.parent_revision_id is None and second.parent_revision_id == first.revision_id
    assert first.active and second.active and first.params == {"strength": 0.1, "seed": 1}
    assert [r.layer_order for r in repo.list_ordered(session.session_id)] == [0, 1]
    current = repo.get_session(session.session_id)
    assert (current.version, current.active_revision_id) == (3, second.revision_id)


def test_undo_and_redo_only_flip_active_and_never_delete(repo: EditHistoryRepository) -> None:
    session = repo.create_session()
    one = repo.append(session.session_id, expected_version=1, **_edit(1))  # type: ignore[arg-type]
    two = repo.append(session.session_id, expected_version=2, **_edit(2))  # type: ignore[arg-type]
    undone = repo.set_active(session.session_id, two.revision_id, active=False, expected_version=3)
    assert (undone.version, undone.active_revision_id) == (4, one.revision_id)
    rows = repo.list_ordered(session.session_id)
    assert [(r.layer_order, r.active) for r in rows] == [(0, True), (1, False)]
    assert rows[1].after_ref == two.after_ref and rows[1].params == two.params
    redone = repo.set_active(session.session_id, two.revision_id, active=True, expected_version=4)
    assert (redone.version, redone.active_revision_id) == (5, two.revision_id)
    assert len(repo.list_ordered(session.session_id)) == 2
    assert len(repo.list_ordered(session.session_id, active_only=True)) == 2
    with pytest.raises(InvalidTransitionError):
        repo.set_active(session.session_id, two.revision_id, active=True, expected_version=5)
    assert repo.get_session(session.session_id).version == 5  # failed transition rolled back


def test_redo_one_creates_child_in_same_layer_and_keeps_other_layers(
    repo: EditHistoryRepository,
) -> None:
    session = repo.create_session()
    one = repo.append(session.session_id, expected_version=1, **_edit(1))  # type: ignore[arg-type]
    two = repo.append(session.session_id, expected_version=2, **_edit(2))  # type: ignore[arg-type]
    three = repo.append(session.session_id, expected_version=3, **_edit(3))  # type: ignore[arg-type]
    redo = repo.redo_one(session.session_id, two.revision_id, expected_version=4, **_edit(9))  # type: ignore[arg-type]
    assert redo.parent_revision_id == two.revision_id and redo.layer_order == 1 and redo.active
    rows = {r.revision_id: r for r in repo.list_ordered(session.session_id)}
    assert len(rows) == 4
    assert rows[two.revision_id].active is False
    assert rows[one.revision_id].active and rows[three.revision_id].active
    assert rows[one.revision_id] == one and rows[three.revision_id] == three
    assert [r.layer_order for r in repo.list_ordered(session.session_id)] == [0, 1, 1, 2]
    current = repo.get_session(session.session_id)
    assert (current.version, current.active_revision_id) == (5, three.revision_id)


def test_stale_expected_version_is_an_explicit_conflict(repo: EditHistoryRepository) -> None:
    session = repo.create_session()
    one = repo.append(session.session_id, expected_version=1, **_edit(1))  # type: ignore[arg-type]
    with pytest.raises(VersionConflictError) as conflict:
        repo.append(session.session_id, expected_version=1, **_edit(2))  # type: ignore[arg-type]
    assert conflict.value.expected_version == 1
    with pytest.raises(VersionConflictError):
        repo.set_active(session.session_id, one.revision_id, active=False, expected_version=1)
    with pytest.raises(VersionConflictError):
        repo.redo_one(session.session_id, one.revision_id, expected_version=1, **_edit(3))  # type: ignore[arg-type]
    assert [r.revision_id for r in repo.list_ordered(session.session_id)] == [one.revision_id]
    assert repo.get_session(session.session_id).version == 2


@pytest.mark.parametrize("bad", [None, 0, -1, True, "1"])
def test_expected_version_is_mandatory(repo: EditHistoryRepository, bad: object) -> None:
    session = repo.create_session()
    with pytest.raises(ValueError, match="expected_version"):
        repo.append(session.session_id, expected_version=bad, **_edit(1))  # type: ignore[arg-type]


def test_tenant_isolation(transactions: TransactionManager, repo: EditHistoryRepository) -> None:
    session = repo.create_session()
    one = repo.append(session.session_id, expected_version=1, **_edit(1))  # type: ignore[arg-type]
    other = EditHistoryRepository(transactions, tenant_id=f"o-{uuid4().hex}")
    assert other.list_ordered(session.session_id) == []
    with pytest.raises(SessionNotFoundError):
        other.get_session(session.session_id)
    with pytest.raises(SessionNotFoundError):
        other.append(session.session_id, expected_version=2, **_edit(2))  # type: ignore[arg-type]
    with pytest.raises(SessionNotFoundError):
        other.set_active(session.session_id, one.revision_id, active=False, expected_version=2)
    mine = EditHistoryRepository(transactions, tenant_id=repo._tenant_id)
    with pytest.raises(RevisionNotFoundError):
        mine.set_active(session.session_id, uuid4(), active=False, expected_version=2)


def test_runtime_cannot_delete_or_rewrite_immutable_columns(
    transactions: TransactionManager, repo: EditHistoryRepository
) -> None:
    from psycopg.errors import InsufficientPrivilege

    session = repo.create_session()
    one = repo.append(session.session_id, expected_version=1, **_edit(1))  # type: ignore[arg-type]
    statements = [
        "DELETE FROM edit_revision WHERE revision_id = %s",
        "DELETE FROM edit_session WHERE session_id = %s",
        "UPDATE edit_revision SET after_ref = 'x' WHERE revision_id = %s",
        "UPDATE edit_revision SET layer_order = 9 WHERE revision_id = %s",
        "UPDATE edit_revision SET params = '{}'::jsonb WHERE revision_id = %s",
    ]
    with transactions.transaction("local") as connection:
        for statement in statements:
            target = session.session_id if "FROM edit_session" in statement else one.revision_id
            with pytest.raises(InsufficientPrivilege), connection.transaction():
                connection.execute(statement, (target,))
    assert repo.list_ordered(session.session_id) == [one]


def test_checks_and_one_active_per_layer(
    transactions: TransactionManager, repo: EditHistoryRepository
) -> None:
    from psycopg.errors import CheckViolation, UniqueViolation

    session = repo.create_session()
    one = repo.append(session.session_id, expected_version=1, **_edit(1))  # type: ignore[arg-type]
    insert = (
        "INSERT INTO edit_revision (revision_id, tenant_id, session_id, layer_order, model_id, "
        "params, before_ref, after_ref) VALUES (%s, %s, %s, %s, %s, %s::jsonb, 'b', 'a')"
    )
    with transactions.transaction("local") as connection:
        for layer, model, params, error in (
            (0, "model-a", "{}", UniqueViolation),  # second active revision on layer 0
            (5, "  ", "{}", CheckViolation),
            (5, "model-a", "[]", CheckViolation),
            (-1, "model-a", "{}", CheckViolation),
        ):
            with pytest.raises(error), connection.transaction():
                connection.execute(
                    insert, (uuid4(), one.tenant_id, session.session_id, layer, model, params)
                )


def test_schema_has_no_pixel_columns(transactions: TransactionManager) -> None:
    with transactions.transaction("local") as connection:
        columns = {
            name
            for (name,) in connection.execute(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema = 'tenant_local' AND table_name = 'edit_revision'"
            ).fetchall()
        }
    assert {"before_ref", "after_ref", "mask_ref", "layer_order", "active", "params"} <= columns
    assert not any(c in columns for c in ("pixels", "image", "bytes", "data"))
