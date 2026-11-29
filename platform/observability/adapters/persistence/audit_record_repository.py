"""GEO-0203: append-only, hash-chained Audit repository (INSERT/SELECT only for runtime_role).

Each record stores ``prev_hash`` (the previous record_hash, or 64 zeros for the first) and
``record_hash`` over a canonical JSON body, so tampering is detectable by ``verify_chain``.
``UNIQUE (prev_hash)`` makes concurrent appends to the same head fail instead of forking.
Payloads that carry credential-like keys are rejected: audit never stores secrets.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any, Protocol
from uuid import UUID

GENESIS_HASH = "0" * 64
_FORBIDDEN_KEYS = ("password", "passwd", "secret", "token", "authorization", "credential", "dsn")
_COLUMNS = (
    "audit_id, actor_id, action, resource_type, resource_id, correlation_id, occurred_at, "
    "payload, prev_hash, record_hash"
)


class Connection(Protocol):
    def execute(self, query: str, params: Any = ...) -> Any: ...


class AuditIntegrityError(RuntimeError):
    pass


@dataclass(frozen=True, slots=True)
class AuditRecord:
    audit_id: UUID
    actor_id: str
    action: str
    resource_type: str
    resource_id: str
    correlation_id: str
    occurred_at: datetime
    payload: dict[str, Any]
    prev_hash: str = GENESIS_HASH
    record_hash: str = ""

    def __post_init__(self) -> None:
        for name in ("actor_id", "action", "resource_type", "resource_id", "correlation_id"):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} must not be blank")
        if self.occurred_at.tzinfo is None:
            raise ValueError("occurred_at must be timezone-aware")
        _reject_secrets(self.payload)

    def canonical_body(self) -> str:
        return json.dumps(
            {
                "action": self.action,
                "actor_id": self.actor_id,
                "audit_id": str(self.audit_id),
                "correlation_id": self.correlation_id,
                "occurred_at": self.occurred_at.isoformat(),
                "payload": self.payload,
                "prev_hash": self.prev_hash,
                "resource_id": self.resource_id,
                "resource_type": self.resource_type,
            },
            sort_keys=True,
            separators=(",", ":"),
        )

    def computed_hash(self) -> str:
        return hashlib.sha256(self.canonical_body().encode("utf-8")).hexdigest()


def _reject_secrets(value: Any) -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            if any(word in str(key).lower() for word in _FORBIDDEN_KEYS):
                raise ValueError("audit payload must not carry credentials")
            _reject_secrets(item)
    elif isinstance(value, list):
        for item in value:
            _reject_secrets(item)


class AuditRecordRepository:
    def __init__(self, connection: Connection) -> None:
        self._connection = connection
        self._pending: list[tuple[str, tuple[Any, ...]]] = []

    def flush(self) -> None:
        pending, self._pending = self._pending, []
        for query, params in pending:
            self._connection.execute(query, params)

    def head_hash(self) -> str:
        self.flush()
        row = self._connection.execute(
            "SELECT record_hash FROM audit_record ORDER BY seq DESC LIMIT 1"
        ).fetchone()
        return GENESIS_HASH if row is None else str(row[0])

    def save(self, record: AuditRecord) -> AuditRecord:
        """Append ``record`` at the chain head and return it with its hashes filled in."""
        chained = replace(record, prev_hash=self.head_hash())
        sealed = replace(chained, record_hash=chained.computed_hash())
        self._pending.append(
            (
                f"INSERT INTO audit_record ({_COLUMNS}) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (
                    str(sealed.audit_id),
                    sealed.actor_id,
                    sealed.action,
                    sealed.resource_type,
                    sealed.resource_id,
                    sealed.correlation_id,
                    sealed.occurred_at.isoformat(),
                    json.dumps(sealed.payload, sort_keys=True, separators=(",", ":")),
                    sealed.prev_hash,
                    sealed.record_hash,
                ),
            )
        )
        self.flush()
        return sealed

    @staticmethod
    def _load(row: Any) -> AuditRecord:
        when = row[6] if isinstance(row[6], datetime) else datetime.fromisoformat(str(row[6]))
        return AuditRecord(
            UUID(str(row[0])), row[1], row[2], row[3], row[4], row[5], when,
            json.loads(row[7]), row[8], row[9],
        )  # fmt: skip

    def by_id(self, audit_id: UUID) -> AuditRecord | None:
        self.flush()
        row = self._connection.execute(
            f"SELECT {_COLUMNS} FROM audit_record WHERE audit_id = %s", (str(audit_id),)
        ).fetchone()
        return self._load(row) if row else None

    get = by_id

    def find(self, *, resource_type: str, resource_id: str) -> list[AuditRecord]:
        self.flush()
        rows = self._connection.execute(
            f"SELECT {_COLUMNS} FROM audit_record WHERE resource_type = %s AND resource_id = %s "
            "ORDER BY seq",
            (resource_type, resource_id),
        ).fetchall()
        return [self._load(r) for r in rows]

    def verify_chain(self) -> int:
        """Recompute every hash in order; raise AuditIntegrityError on the first mismatch."""
        self.flush()
        previous = GENESIS_HASH
        count = 0
        for row in self._connection.execute(
            f"SELECT {_COLUMNS} FROM audit_record ORDER BY seq"
        ).fetchall():
            record = self._load(row)
            if record.prev_hash != previous or record.computed_hash() != record.record_hash:
                raise AuditIntegrityError(f"audit chain broken at {record.audit_id}")
            previous = record.record_hash
            count += 1
        return count
