"""GEO-1702: exercise runtime grants and real PostGIS, plus offline HTTP validation."""

import json
import os
from dataclasses import dataclass, replace
from uuid import UUID, uuid4

import pytest
from fastapi import HTTPException, Request
from pydantic import ValidationError

from apps.api.dependencies import Principal
from apps.api.routes.geo_1702_undo import Decision, get_commands
from contexts.editing.adapters.persistence.edit_operation_repository import (
    EditOperationRepository,
    input_hash,
)
from contexts.editing.adapters.persistence.geo_1701_pilha_de_historico import EditHistoryRepository
from contexts.editing.adapters.persistence.geo_1702_undo import EditCommands
from contexts.editing.application.geo_1604_preview_antes_de_aceitar import (
    CommandReusedError,
    DecisionAction,
    RevisionNotFoundError,
    RevisionVersionConflictError,
)
from contexts.processing.adapters.persistence.geo_1603_publicar_overlay_tiles import (
    PostgresOverlayRollback,
)
from contexts.processing.application.geo_1603_publicar_overlay_tiles import (
    PublicationScope,
    PublicationUnavailableError,
)
from infra.postgres.adapters.geo_0202_configurar_postgresql_postgis import (
    ConnectionFactory,
    TenantResolver,
    TransactionManager,
    required_setting,
)
from infra.postgres.bootstrap import geo_0202_configurar_postgresql_postgis as setup

pytestmark = [pytest.mark.integration_database, pytest.mark.geo]


def test_strict_commands_and_authenticated_scope() -> None:
    body = {"action": "accept", "command_id": str(uuid4()), "expected_version": 1}
    assert Decision.model_validate(body).action == DecisionAction.ACCEPT
    invalid: list[dict[str, object]] = [
        {"tenant_id": "local"},
        {"action": "undo"},
        {"command_id": "x"},
        {"unexpected": 0},
        {"expected_version": False},
        {"expected_version": 0},
        {"expected_version": -1},
        {"expected_version": "1"},
        {"expected_version": 1.0},
    ]
    for bad in invalid:
        with pytest.raises(ValidationError):
            Decision.model_validate(body | bad)
    tenant = uuid4()
    actor = Principal("a", str(uuid4()))
    scope = {"type": "http", "headers": [], "query_string": b""}
    commands = get_commands(Request(scope), str(tenant), actor)
    assert commands.tenant_id == tenant and commands.organization_id == UUID(actor.organization_id)
    for change in (
        {"headers": [(b"x-tenant-id", b"local")]},
        {"headers": [(b"tenant_id", b"t")]},
        {"query_string": b"tenant_id=local"},
    ):
        with pytest.raises(HTTPException) as failure:
            get_commands(Request(scope | change), str(tenant), actor)
        assert failure.value.status_code == 422
    with pytest.raises(HTTPException):
        get_commands(Request(scope), "local", actor)
    assert get_commands(
        Request(scope | {"state": {"dev_local_auth": True}}), "local", actor
    ).tenant_id


def _postgis() -> bool:
    try:
        import psycopg
    except ImportError:
        return False
    admin_password = (
        required_setting("POSTGRES_PASSWORD") if "POSTGRES_PASSWORD" in os.environ else None
    )
    try:
        with psycopg.connect(
            host="127.0.0.1",
            port=os.getenv("POSTGRES_PORT", "5432"),
            user=os.getenv("POSTGRES_USER"),
            password=admin_password,
            dbname=os.getenv("POSTGRES_DB"),
            connect_timeout=2,
        ) as db:
            return (
                db.execute("SELECT 1 FROM pg_available_extensions WHERE name='postgis'").fetchone()
                is not None
            )
    except psycopg.OperationalError:
        if os.getenv("GEO0202_TEST_DATABASE") == "1":
            raise
        return False


postgis = pytest.mark.skipif(not _postgis(), reason="PostGIS indisponível")


@dataclass
class Stack:
    db: TransactionManager
    commands: EditCommands
    history: EditHistoryRepository
    session: UUID
    project: UUID
    job: UUID

    def append(self, version: int) -> UUID:
        asset, run = uuid4(), uuid4()
        with self.db.transaction("local") as db:
            db.execute(
                "INSERT INTO run_registry(run_id,project_id,lineage) VALUES (%s,%s,'undo')",
                (run, self.project),
            )
            db.execute(
                "INSERT INTO overlay_publication(tileset_id,tenant_id,organization_id,project_id,"
                "actor_id,asset_id,tileset_key,cog_sha256,run_id,correlation_id,"
                "state,version,manifest) "
                "VALUES (%s,%s,%s,%s,'owner',%s,'xyz-rgba-v1',%s,%s,%s,'PUBLISHED',2,'{}')",
                (
                    uuid4(),
                    self.commands.tenant_id,
                    str(self.commands.organization_id),
                    self.project,
                    asset,
                    "a" * 64,
                    run,
                    uuid4(),
                ),
            )
        return self.history.append(
            self.session,
            expected_version=version,
            model_id="m",
            params={},
            before_ref="base",
            after_ref=str(asset),
        ).revision_id

    def events(self) -> list[tuple[UUID, str, str]]:
        with self.db.transaction("local") as db:
            return db.execute(
                "SELECT event_id,payload,input_hash FROM editing_outbox WHERE edit_job_id=%s",
                (self.job,),
            ).fetchall()

    def overlays(self) -> list[tuple[object, ...]]:
        with self.db.transaction("local") as db:
            return db.execute(
                "SELECT state,asset_id,tileset_key,cog_sha256,manifest,version "
                "FROM overlay_publication WHERE project_id=%s ORDER BY asset_id",
                (self.project,),
            ).fetchall()


def _stack(actor: str = "owner") -> Stack:
    setup.bootstrap()
    db = TransactionManager(ConnectionFactory(TenantResolver()))
    tenant, org, project, job = uuid4(), uuid4(), uuid4(), uuid4()
    history = EditHistoryRepository(db, tenant_id=str(tenant))
    session = history.create_session().session_id
    with db.transaction("local") as conn:
        conn.execute("INSERT INTO project(project_id,name) VALUES (%s,'undo')", (project,))
        conn.execute(
            "INSERT INTO edit_job(edit_job_id,edit_session_id,tenant_id,organization_id,project_id,"
            "operation_kind,status,version) VALUES (%s,%s,%s,%s,%s,'ADD','APPLIED',1)",
            (job, str(session), tenant, org, project),
        )
    commands = EditCommands(
        db,
        tenant,
        org,
        actor,
        lambda conn, p: PostgresOverlayRollback(conn, PublicationScope(tenant, str(org), p, actor)),
    )
    return Stack(db, commands, history, session, project, job)


@postgis
def test_undo_only_top_and_claim_once() -> None:
    stack = _stack()
    first, top = stack.append(1), stack.append(2)
    before = stack.overlays()
    rows = stack.history.list_ordered(stack.session)
    command = uuid4()
    result = stack.commands.undo(stack.session, command, 3)
    assert result["revision_id"] == str(top) and result["active_revision_id"] == str(first)
    assert stack.history.list_ordered(stack.session) == [rows[0], replace(rows[1], active=False)]
    after = stack.overlays()
    assert len(after) == len(before) == 2
    assert [r[1:] for r in before] == [r[1:] for r in after]
    assert {str(r[1]): r[0] for r in after} == {
        rows[0].after_ref: "PUBLISHED",
        rows[1].after_ref: "WITHDRAWN",
    }
    [(event, payload, digest)] = stack.events()
    data = json.loads(payload)
    assert data["action"] == "undo" and data["tenant_id"] == str(stack.commands.tenant_id)
    assert data["before_ref"] == "base" and data["after_ref"] == rows[1].after_ref
    assert digest == input_hash(json.dumps(data, sort_keys=True, separators=(",", ":")))
    with stack.db.transaction("local") as db:
        repo = EditOperationRepository(db)
        assert repo.mark_processed(event)
        assert not repo.mark_processed(event)
        stack.commands.rollback(db, stack.project).unpublish(rows[1].after_ref)
        checks = db.execute(
            "SELECT pg_get_constraintdef(oid) FROM pg_constraint "
            "WHERE conrelid='overlay_publication'::regclass AND contype='c' AND convalidated"
        ).fetchall()
        assert sum("WITHDRAWN" in r[0] for r in checks) == 2
    assert stack.commands.undo(stack.session, command, 3) == result
    assert stack.history.get_session(stack.session).version == 4 and len(stack.events()) == 1


@postgis
def test_discard_and_empty_undo() -> None:
    stack = _stack()
    rev = stack.append(1)
    args = rev, DecisionAction.DISCARD, uuid4(), 2
    result = stack.commands.decide(*args)
    assert stack.commands.decide(*args) == result
    [row] = stack.history.list_ordered(stack.session)
    assert not row.active and stack.overlays()[0][0] == "WITHDRAWN"
    assert stack.commands.undo(stack.session, uuid4(), 3)["revision_id"] is None
    assert len(stack.events()) == 1 and stack.history.get_session(stack.session).version == 3


@postgis
def test_variation_then_accept_and_replay() -> None:
    stack = _stack()
    rev = stack.append(1)
    args = rev, DecisionAction.GENERATE_VARIATION, uuid4(), 2
    result = stack.commands.decide(*args)
    child = UUID(result["created_revision_id"])
    assert result["variation_count"] == 1
    accept = child, DecisionAction.ACCEPT, uuid4(), 3
    accepted = stack.commands.decide(*accept)
    assert stack.commands.decide(*accept) == accepted
    assert stack.commands.decide(*args) == result
    old, new = stack.history.list_ordered(stack.session)
    assert old.layer_order == new.layer_order and new.parent_revision_id == rev
    assert not old.active and new.active and new.revision_id == child
    assert len(stack.events()) == 2 and stack.history.get_session(stack.session).version == 4


@postgis
def test_tenant_reuse_and_conflict() -> None:
    a, b = _stack(), _stack()
    rev, other = a.append(1), b.append(1)
    command = uuid4()
    with pytest.raises(RevisionNotFoundError):
        b.commands.decide(rev, DecisionAction.ACCEPT, command, 2)
    with pytest.raises(RevisionVersionConflictError):
        a.commands.undo(a.session, command, 1)
    a.commands.decide(rev, DecisionAction.ACCEPT, command, 2)
    b.commands.decide(other, DecisionAction.ACCEPT, command, 2)
    with pytest.raises(CommandReusedError):
        a.commands.decide(rev, DecisionAction.DISCARD, command, 3)
    assert len(a.events()) == len(b.events()) == 1
    undone = a.commands.undo(a.session, uuid4(), 3)
    assert undone["revision_id"] == str(rev)
    empty = a.commands.undo(a.session, uuid4(), 4)
    assert empty["revision_id"] is None and empty["version"] == 4
    assert len(a.events()) == 2


@postgis
def test_wrong_actor_rolls_back_mutation_and_event() -> None:
    stack = _stack("other")
    rev = stack.append(1)
    with pytest.raises(PublicationUnavailableError):
        stack.commands.decide(rev, DecisionAction.DISCARD, uuid4(), 2)
    assert stack.history.get_session(stack.session).version == 2
    assert stack.history.list_ordered(stack.session)[0].active
    assert stack.overlays()[0][0] == "PUBLISHED" and not stack.events()
