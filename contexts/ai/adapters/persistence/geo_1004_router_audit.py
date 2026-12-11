"""GEO-1004: append-only PostgreSQL repository of EditRouter audit (tenant_local.router_audit).

The runtime role only holds SELECT and INSERT: this adapter issues no UPDATE, DELETE or DDL.
``tenant_id`` is the adapter's authenticated scope: a record of another tenant is rejected and
every read is filtered by it. ``created_at`` is assigned by the database, never by the client.
``connection_tenant`` is the key resolved by the existing ``TenantResolver`` (``local`` or
``dev-local``) through the injected transaction manager.
"""

import json
from collections.abc import Sequence
from contextlib import AbstractContextManager
from typing import Any, Protocol

from contexts.ai.application.geo_1004_router_audit import RouterAuditRecord, StoredRouterAudit
from contexts.ai.domain.routing import RejectedCandidate

DEFAULT_CONNECTION_TENANT = "local"
_COLUMNS = (
    "id, tenant_id, project_id, correlation_id, operation, schema_version, decision_hash, "
    "outcome, selected_candidate, effective_backend_id, effective_model_manifest_id, "
    "model_version, candidate_order, rejected_candidates, allow_fallback, maximum_fallbacks, "
    "fallback_history, fallback_reason_codes, refusal_reason_codes, parameters, created_at"
)


class Connection(Protocol):
    def execute(self, query: str, params: Any = ...) -> Any: ...


class Transactions(Protocol):
    def transaction(self, tenant: str) -> AbstractContextManager[Connection]: ...


def _json(value: object) -> str:
    return json.dumps(value, allow_nan=False, sort_keys=True)


def _loaded(value: Any) -> Any:
    return json.loads(value) if isinstance(value, str) else value


def _from_row(row: Sequence[Any]) -> StoredRouterAudit:
    rejected = tuple(
        RejectedCandidate(item["candidate_id"], tuple(item["reason_codes"]))
        for item in _loaded(row[13])
    )
    record = RouterAuditRecord(
        id=row[0],
        tenant_id=row[1],
        project_id=row[2],
        correlation_id=row[3],
        operation=row[4],
        schema_version=row[5],
        decision_hash=row[6],
        outcome=row[7],
        selected_candidate=row[8],
        effective_backend_id=row[9],
        effective_model_manifest_id=row[10],
        model_version=row[11],
        candidate_order=tuple(row[12]),
        rejected_candidates=rejected,
        allow_fallback=row[14],
        maximum_fallbacks=row[15],
        fallback_history=tuple(row[16]),
        fallback_reason_codes=tuple(row[17]),
        refusal_reason_codes=tuple(row[18]),
        parameters=_loaded(row[19]),
    )
    return StoredRouterAudit(record, row[20])


class RouterAuditRepository:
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

    def append(self, record: RouterAuditRecord) -> None:
        if record.tenant_id != self._tenant_id:
            raise ValueError("record tenant_id differs from the repository tenant scope")
        with self._transactions.transaction(self._connection_tenant) as connection:
            connection.execute(
                "INSERT INTO router_audit (id, tenant_id, project_id, correlation_id, operation, "
                "schema_version, decision_hash, outcome, selected_candidate, "
                "effective_backend_id, effective_model_manifest_id, model_version, "
                "candidate_order, rejected_candidates, allow_fallback, maximum_fallbacks, "
                "fallback_history, fallback_reason_codes, refusal_reason_codes, parameters) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s::text[], "
                "%s::jsonb, %s, %s, %s::text[], %s::text[], %s::text[], %s::jsonb)",
                (
                    record.id,
                    self._tenant_id,
                    record.project_id,
                    record.correlation_id,
                    record.operation,
                    record.schema_version,
                    record.decision_hash,
                    record.outcome,
                    record.selected_candidate,
                    record.effective_backend_id,
                    record.effective_model_manifest_id,
                    record.model_version,
                    list(record.candidate_order),
                    _json(
                        [
                            {"candidate_id": r.candidate_id, "reason_codes": list(r.reason_codes)}
                            for r in record.rejected_candidates
                        ]
                    ),
                    record.allow_fallback,
                    record.maximum_fallbacks,
                    list(record.fallback_history),
                    list(record.fallback_reason_codes),
                    list(record.refusal_reason_codes),
                    _json(dict(record.parameters)),
                ),
            )

    def list_by_project(self, project_id: str) -> list[StoredRouterAudit]:
        with self._transactions.transaction(self._connection_tenant) as connection:
            rows = connection.execute(
                f"SELECT {_COLUMNS} FROM router_audit WHERE tenant_id = %s AND project_id = %s "
                "ORDER BY created_at, id",
                (self._tenant_id, project_id),
            ).fetchall()
        return [_from_row(row) for row in rows]
