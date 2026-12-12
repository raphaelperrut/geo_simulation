"""GEO-1203 server-side license gate for Quick Edit (composition root, ADR-062).

Binds the owner's license acceptance to a persisted ``LicenseAttestation`` (table
``license_attestation``, migration 0006; no new migration) and answers the Editing
``LicenseGate`` port through the existing ``guard_edit``. Without a valid attestation the edit
is denied. The original ProviderPolicy version ("v2" for Google) is the only reference used by
the attestation validation and by the lineage; the PromptBundle snapshot form is derived later,
by the AI context only.
"""

import hmac
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Protocol
from uuid import UUID

from apps.api.dependencies import new_uuid7
from contexts.catalog.application.geo_0403_bloqueio_server_side import (
    EDIT_CAPABILITIES,
    Attestations,
    EditGuardResult,
    Sources,
    UsageAudit,
    guard_edit,
)
from contexts.catalog.domain.data_source import Scope
from contexts.catalog.domain.provider_policy import LicenseAttestation
from contexts.catalog.domain.source_policy_catalog import SourcePolicyCatalog
from contexts.catalog.domain.source_usage_audit import SourceUsageAuditEvent
from contexts.editing.application.geo_1203_quick_edit import LicenseDecision, QuickEditRequest

ATTESTATION_TTL = timedelta(days=30)


class LicenseAcceptanceError(ValueError):
    """The acceptance cannot become an attestation (not the owner, unknown source/policy)."""


LICENSE_TEXT_HASH_PATTERN = r"^[0-9a-f]{64}$"


class LicenseHashMismatchError(LicenseAcceptanceError):
    """Terms changed after the client read them."""


@dataclass
class _CapturingAudit:
    inner: UsageAudit
    last: SourceUsageAuditEvent | None = None

    def save(self, event: SourceUsageAuditEvent) -> None:
        self.last = event
        self.inner.save(event)


class GuardEditLicenseGate:
    """``LicenseGate``: ALLOWED only when guard_edit passes with a persisted attestation."""

    def __init__(
        self,
        sources: Sources,
        attestations: Attestations,
        audit: UsageAudit,
        catalog: SourcePolicyCatalog,
        *,
        now: Callable[[], datetime] = lambda: datetime.now(UTC),
        new_id: Callable[[], UUID] = new_uuid7,
    ) -> None:
        self._sources, self._attestations, self._audit = sources, attestations, audit
        self._catalog, self._now, self._new_id = catalog, now, new_id

    def authorize(self, request: QuickEditRequest) -> LicenseDecision:
        capture = _CapturingAudit(self._audit)
        result = guard_edit(
            self._sources,
            self._attestations,
            capture,
            self._catalog,
            scope=Scope(request.tenant_id, request.organization_id),
            principal_id=request.principal_id,
            project_id=request.project_id,
            source_id=request.source_id,
            at=self._now(),
            audit_id=self._new_id(),
            correlation_id=request.correlation_id or request.request_id,
        )
        event = capture.last
        if result is not EditGuardResult.ALLOWED or event is None:
            return LicenseDecision(allowed=False)
        attestation = str(event.attestation_id) if event.attestation_id else None
        return LicenseDecision(True, event.policy_version, attestation)  # original "v2"


class AttestationWriter(Protocol):
    """Port satisfied by ``LicenseAttestationRepository.save``."""

    def save(self, attestation: LicenseAttestation) -> None: ...


def record_owner_license_acceptance(
    sources: Sources,
    attestations: AttestationWriter,
    catalog: SourcePolicyCatalog,
    *,
    scope: Scope,
    principal_id: str,
    project_id: str,
    source_id: str,
    accepted_text_hash: str,
    at: datetime,
    new_id: Callable[[], UUID] = new_uuid7,
) -> LicenseAttestation:
    """Persist the owner's acceptance as a LicenseAttestation bound to the source terms."""
    if not re.fullmatch(LICENSE_TEXT_HASH_PATTERN, accepted_text_hash):
        raise ValueError("invalid license text hash")
    source = sources.open_by_source_id(scope, source_id)
    if source is None or source.scope != scope or source.owner_principal_id != principal_id:
        raise LicenseAcceptanceError("only the source owner can accept its license")
    policy = catalog.resolve(source.provider_policy_id)
    if policy is None or source.license_text_hash is None:
        raise LicenseAcceptanceError("source has no resolvable policy or license text")
    if not hmac.compare_digest(accepted_text_hash.encode(), source.license_text_hash.encode()):
        raise LicenseHashMismatchError("license text changed")
    attestation = LicenseAttestation(
        attestation_id=new_id(),
        provider_policy_id=policy.provider_policy_id,
        provider_id=policy.provider_id,
        policy_version=policy.policy_version,  # original, e.g. "v2"
        attested_by=principal_id,
        attested_at=at,
        tenant_id=scope.tenant_id,
        project_id=project_id,
        source_id=source.source_id,
        text_hash=accepted_text_hash,
        valid_until=at + ATTESTATION_TTL,
        terms_id=f"{policy.provider_policy_id}.terms",
        terms_version=1,
        accepted_capabilities=frozenset(EDIT_CAPABILITIES) - {"can_view"},
    )
    attestations.save(attestation)
    return attestation
