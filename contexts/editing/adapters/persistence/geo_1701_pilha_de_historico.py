"""GEO-1701: PostgreSQL layered edit history (tenant_local.edit_session / edit_revision).

Revisions are immutable rows that only reference storage (no pixels). Undo and redo flip
``active`` and move the session pointer; nothing is ever deleted (the runtime role has no
DELETE). Every mutation requires ``expected_version`` (ETag): a stale value raises
``VersionConflictError`` and nothing is written, so there is no silent last-write-wins.
``tenant_id`` is the adapter's authenticated scope and filters every statement.
"""

import json
from collections.abc import Mapping, Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Protocol
from uuid import UUID, uuid4

DEFAULT_CONNECTION_TENANT = "local"
_REVISION_COLUMNS = (
    "revision_id, tenant_id, session_id, parent_revision_id, layer_order, active, model_id, "
    "params, before_ref, after_ref, mask_ref, created_at"
)


class Connection(Protocol):
    def execute(self, query: str, params: Any = ...) -> Any: ...


class Transactions(Protocol):
    def transaction(self, tenant: str) -> AbstractContextManager[Connection]: ...


class HistoryError(Exception):
    """Base error of the layered history adapter."""


class VersionConflictError(HistoryError):
    """``expected_version`` differs from the stored session version; nothing was written."""

    def __init__(self, session_id: UUID, expected: int) -> None:
        super().__init__(f"edit session {session_id} is not at version {expected}")
        self.session_id = session_id
        self.expected_version = expected


class SessionNotFoundError(HistoryError):
    """The session does not exist in this tenant scope."""


class RevisionNotFoundError(HistoryError):
    """The revision does not exist in this session and tenant scope."""


class InvalidTransitionError(HistoryError):
    """The requested transition violates the history invariants."""


@dataclass(frozen=True)
class EditRevision:
    revision_id: UUID
    tenant_id: str
    session_id: UUID
    parent_revision_id: UUID | None
    layer_order: int
    active: bool
    model_id: str
    params: Mapping[str, Any]
    before_ref: str
    after_ref: str
    mask_ref: str | None
    created_at: datetime


@dataclass(frozen=True)
class EditSession:
    session_id: UUID
    tenant_id: str
    version: int
    active_revision_id: UUID | None


def _loaded(value: Any) -> Any:
    return json.loads(value) if isinstance(value, str) else value


def _revision(row: Sequence[Any]) -> EditRevision:
    return EditRevision(
        revision_id=row[0],
        tenant_id=row[1],
        session_id=row[2],
        parent_revision_id=row[3],
        layer_order=row[4],
        active=row[5],
        model_id=row[6],
        params=_loaded(row[7]),
        before_ref=row[8],
        after_ref=row[9],
        mask_ref=row[10],
        created_at=row[11],
    )


def _expected(value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError("expected_version is required and must be a positive integer")
    return value


def _check_edit(model_id: str, params: Mapping[str, Any], before: str, after: str) -> str:
    for name, value in (("model_id", model_id), ("before_ref", before), ("after_ref", after)):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} must not be blank")
    return json.dumps(dict(params), allow_nan=False, sort_keys=True)


class EditHistoryRepository:
    def __init__(
        self,
        transactions: Transactions,
        *,
        tenant_id: str,
        connection_tenant: str = DEFAULT_CONNECTION_TENANT,
    ) -> None:
        if not isinstance(tenant_id, str) or not tenant_id.strip():
            raise ValueError("tenant_id must not be blank")
        self._transactions = transactions
        self._tenant_id = tenant_id
        self._connection_tenant = connection_tenant

    def create_session(self) -> EditSession:
        session_id = uuid4()
        with self._transactions.transaction(self._connection_tenant) as connection:
            connection.execute(
                "INSERT INTO edit_session (session_id, tenant_id) VALUES (%s, %s)",
                (session_id, self._tenant_id),
            )
        return EditSession(session_id, self._tenant_id, 1, None)

    def get_session(self, session_id: UUID) -> EditSession:
        with self._transactions.transaction(self._connection_tenant) as connection:
            row = connection.execute(
                "SELECT session_id, tenant_id, version, active_revision_id FROM edit_session "
                "WHERE tenant_id = %s AND session_id = %s",
                (self._tenant_id, session_id),
            ).fetchone()
        if row is None:
            raise SessionNotFoundError(f"edit session {session_id} not found")
        return EditSession(row[0], row[1], row[2], row[3])

    def _bump(self, connection: Connection, session_id: UUID, expected_version: int) -> None:
        """Compare-and-set the version; the row lock also serializes concurrent writers."""
        row = connection.execute(
            "UPDATE edit_session SET version = version + 1, updated_at = now() "
            "WHERE tenant_id = %s AND session_id = %s AND version = %s RETURNING version",
            (self._tenant_id, session_id, expected_version),
        ).fetchone()
        if row is not None:
            return
        exists = connection.execute(
            "SELECT 1 FROM edit_session WHERE tenant_id = %s AND session_id = %s",
            (self._tenant_id, session_id),
        ).fetchone()
        if exists is None:
            raise SessionNotFoundError(f"edit session {session_id} not found")
        raise VersionConflictError(session_id, expected_version)

    def _point(self, connection: Connection, session_id: UUID) -> None:
        """Point the session at the active revision with the highest layer_order (or NULL)."""
        connection.execute(
            "UPDATE edit_session SET active_revision_id = ("
            "SELECT revision_id FROM edit_revision WHERE tenant_id = %s AND session_id = %s "
            "AND active ORDER BY layer_order DESC LIMIT 1) "
            "WHERE tenant_id = %s AND session_id = %s",
            (self._tenant_id, session_id, self._tenant_id, session_id),
        )

    def _insert(
        self,
        connection: Connection,
        session_id: UUID,
        *,
        parent: UUID | None,
        layer_order: int,
        model_id: str,
        params_json: str,
        before_ref: str,
        after_ref: str,
        mask_ref: str | None,
        revision_id: UUID | None = None,
    ) -> UUID:
        revision_id = revision_id or uuid4()
        connection.execute(
            "INSERT INTO edit_revision (revision_id, tenant_id, session_id, parent_revision_id, "
            "layer_order, active, model_id, params, before_ref, after_ref, mask_ref) "
            "VALUES (%s, %s, %s, %s, %s, true, %s, %s::jsonb, %s, %s, %s)",
            (
                revision_id,
                self._tenant_id,
                session_id,
                parent,
                layer_order,
                model_id,
                params_json,
                before_ref,
                after_ref,
                mask_ref,
            ),
        )
        return revision_id

    def append(
        self,
        session_id: UUID,
        *,
        expected_version: int,
        model_id: str,
        params: Mapping[str, Any],
        before_ref: str,
        after_ref: str,
        mask_ref: str | None = None,
    ) -> EditRevision:
        """Add a new top layer whose parent is the session's current active revision."""
        expected = _expected(expected_version)
        params_json = _check_edit(model_id, params, before_ref, after_ref)
        with self._transactions.transaction(self._connection_tenant) as connection:
            self._bump(connection, session_id, expected)
            parent = connection.execute(
                "SELECT active_revision_id FROM edit_session "
                "WHERE tenant_id = %s AND session_id = %s",
                (self._tenant_id, session_id),
            ).fetchone()[0]
            layer_order = connection.execute(
                "SELECT COALESCE(MAX(layer_order) + 1, 0) FROM edit_revision "
                "WHERE tenant_id = %s AND session_id = %s",
                (self._tenant_id, session_id),
            ).fetchone()[0]
            revision_id = self._insert(
                connection,
                session_id,
                parent=parent,
                layer_order=layer_order,
                model_id=model_id,
                params_json=params_json,
                before_ref=before_ref,
                after_ref=after_ref,
                mask_ref=mask_ref,
            )
            self._point(connection, session_id)
            row = self._fetch(connection, session_id, revision_id)
        return _revision(row)

    def _fetch(self, connection: Connection, session_id: UUID, revision_id: UUID) -> Sequence[Any]:
        row = connection.execute(
            f"SELECT {_REVISION_COLUMNS} FROM edit_revision "
            "WHERE tenant_id = %s AND session_id = %s AND revision_id = %s",
            (self._tenant_id, session_id, revision_id),
        ).fetchone()
        if row is None:
            raise RevisionNotFoundError(f"edit revision {revision_id} not found")
        return row  # type: ignore[no-any-return]

    def advance_version(self, session_id: UUID, expected_version: int) -> None:
        """Commit a decision that leaves the active stack unchanged."""
        with self._transactions.transaction(self._connection_tenant) as connection:
            self._bump(connection, session_id, _expected(expected_version))

    def get_revision(self, session_id: UUID, revision_id: UUID) -> EditRevision:
        with self._transactions.transaction(self._connection_tenant) as connection:
            return _revision(self._fetch(connection, session_id, revision_id))

    def set_active(
        self, session_id: UUID, revision_id: UUID, *, active: bool, expected_version: int
    ) -> EditSession:
        """Undo (``active=False``) or redo-by-reactivation; only the flag and pointer change."""
        expected = _expected(expected_version)
        with self._transactions.transaction(self._connection_tenant) as connection:
            self._bump(connection, session_id, expected)
            current = _revision(self._fetch(connection, session_id, revision_id))
            if current.active == active:
                raise InvalidTransitionError(f"revision {revision_id} is already active={active}")
            if active:
                clash = connection.execute(
                    "SELECT 1 FROM edit_revision WHERE tenant_id = %s AND session_id = %s "
                    "AND layer_order = %s AND active",
                    (self._tenant_id, session_id, current.layer_order),
                ).fetchone()
                if clash is not None:
                    raise InvalidTransitionError(
                        f"layer {current.layer_order} already has an active revision"
                    )
            connection.execute(
                "UPDATE edit_revision SET active = %s "
                "WHERE tenant_id = %s AND session_id = %s AND revision_id = %s",
                (active, self._tenant_id, session_id, revision_id),
            )
            self._point(connection, session_id)
        return self.get_session(session_id)

    def redo_one(
        self,
        session_id: UUID,
        revision_id: UUID,
        *,
        expected_version: int,
        model_id: str,
        params: Mapping[str, Any],
        before_ref: str,
        after_ref: str,
        mask_ref: str | None = None,
        new_revision_id: UUID | None = None,
    ) -> EditRevision:
        """Redo a single edit: new revision (parent = redone one, same layer), old deactivated.

        Other layers are not touched.
        """
        expected = _expected(expected_version)
        params_json = _check_edit(model_id, params, before_ref, after_ref)
        with self._transactions.transaction(self._connection_tenant) as connection:
            self._bump(connection, session_id, expected)
            redone = _revision(self._fetch(connection, session_id, revision_id))
            connection.execute(
                "UPDATE edit_revision SET active = false "
                "WHERE tenant_id = %s AND session_id = %s AND layer_order = %s AND active",
                (self._tenant_id, session_id, redone.layer_order),
            )
            new_id = self._insert(
                connection,
                session_id,
                parent=revision_id,
                revision_id=new_revision_id,
                layer_order=redone.layer_order,
                model_id=model_id,
                params_json=params_json,
                before_ref=before_ref,
                after_ref=after_ref,
                mask_ref=mask_ref,
            )
            self._point(connection, session_id)
            row = self._fetch(connection, session_id, new_id)
        return _revision(row)

    def list_ordered(self, session_id: UUID, *, active_only: bool = False) -> list[EditRevision]:
        """Revisions by layer_order, then creation order; includes inactive ones by default."""
        where = " AND active" if active_only else ""
        with self._transactions.transaction(self._connection_tenant) as connection:
            rows = connection.execute(
                f"SELECT {_REVISION_COLUMNS} FROM edit_revision "
                f"WHERE tenant_id = %s AND session_id = %s{where} "
                "ORDER BY layer_order, created_at, revision_id",
                (self._tenant_id, session_id),
            ).fetchall()
        return [_revision(row) for row in rows]
