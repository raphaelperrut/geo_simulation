"""Catalog policy guard for edit submissions (GEO-0403)."""

from collections.abc import Sequence
from dataclasses import replace
from datetime import datetime
from enum import Enum, auto
from typing import Protocol
from uuid import UUID

from contexts.catalog.domain.data_source import DataSource, PolicyViolationError, Scope
from contexts.catalog.domain.provider_policy import LicenseAttestation
from contexts.catalog.domain.source_policy_catalog import SourcePolicyCatalog
from contexts.catalog.domain.source_usage_audit import SourceUsageAuditEvent

EDIT_CAPABILITIES = ("can_view", "can_use_for_inference", "can_create_derivative")
EDIT_OPERATION = "can_create_derivative"


class Sources(Protocol):
    def open_by_source_id(self, scope: Scope, source_id: str) -> DataSource | None: ...


class Attestations(Protocol):
    def find(self, *, tenant_id: str, source_id: str) -> list[LicenseAttestation]: ...


class UsageAudit(Protocol):
    def save(self, event: SourceUsageAuditEvent) -> None: ...


class EditGuardResult(Enum):
    SOURCE_NOT_FOUND = auto()
    FORBIDDEN = auto()
    ALLOWED = auto()


def guard_edit(
    sources: Sources,
    attestations: Attestations,
    audit: UsageAudit,
    catalog: SourcePolicyCatalog,
    *,
    scope: Scope,
    principal_id: str,
    project_id: str,
    source_id: str,
    at: datetime,
    audit_id: UUID,
    correlation_id: str,
) -> EditGuardResult:
    source = sources.open_by_source_id(scope, source_id)
    if source is None or source.scope != scope:
        return EditGuardResult.SOURCE_NOT_FOUND

    policy = catalog.resolve(source.provider_policy_id)
    decision, operation = "DENY", EDIT_OPERATION
    attestation_id = None
    policy_version = ""
    if policy is not None:
        policy = replace(policy, tenant_id=scope.tenant_id)
        policy_version = policy.policy_version
        found = attestations.find(tenant_id=scope.tenant_id, source_id=source.source_id)
        # Each candidate must cover the entire operation. Try the newest first.
        candidates: Sequence[LicenseAttestation | None] = found[::-1] if found else (None,)
        for index, candidate in enumerate(candidates):
            try:
                source.check_policy(
                    policy,
                    at,
                    candidate,
                    authenticated_principal_id=principal_id,
                    authorized_project_id=project_id,
                    operation_capabilities=EDIT_CAPABILITIES,
                )
            except PolicyViolationError as denied:
                if index == 0:
                    decision, operation = denied.decision, denied.capability
            else:
                decision, operation = "ALLOW", EDIT_OPERATION
                attestation_id = candidate.attestation_id if candidate is not None else None
                break

    # The caller commits this append before using the result. A write or commit failure
    # propagates to the HTTP boundary, where it becomes the same generic forbidden response.
    audit.save(
        SourceUsageAuditEvent(
            audit_id=audit_id,
            project_id=project_id,
            source_id=source.source_id,
            actor_id=principal_id,
            provider_policy_id=source.provider_policy_id,
            policy_version=policy_version,
            event_kind="ATTEMPT",
            operation=operation,
            decision=decision,
            occurred_at=at,
            attestation_id=attestation_id,
            correlation_id=correlation_id,
        )
    )
    return EditGuardResult.ALLOWED if decision == "ALLOW" else EditGuardResult.FORBIDDEN
