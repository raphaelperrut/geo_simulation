"""Identity-owned immutable records; project references convey no write authority."""

from dataclasses import dataclass
from datetime import datetime
from typing import Literal
from uuid import UUID

OrganizationRole = Literal["owner", "admin", "project_manager", "editor", "analyst", "viewer"]
ORGANIZATION_ROLES = frozenset({"owner", "admin", "project_manager", "editor", "analyst", "viewer"})


@dataclass(frozen=True)
class Tenant:
    tenant_id: UUID


@dataclass(frozen=True)
class Organization:
    tenant_id: UUID
    organization_id: UUID


@dataclass(frozen=True)
class Principal:
    tenant_id: UUID
    principal_id: UUID
    kind: Literal["human", "service_account"]

    def __post_init__(self) -> None:
        if self.kind not in {"human", "service_account"}:
            raise ValueError("invalid principal kind")


@dataclass(frozen=True)
class UserIdentity:
    tenant_id: UUID
    principal_id: UUID
    issuer: str
    subject: str

    def __post_init__(self) -> None:
        if not self.issuer.strip() or not self.subject.strip():
            raise ValueError("OIDC issuer and subject are required")


@dataclass(frozen=True)
class OrganizationMembership:
    tenant_id: UUID
    organization_id: UUID
    principal_id: UUID
    membership_id: UUID
    roles: tuple[OrganizationRole, ...]
    valid_from: datetime
    valid_until: datetime | None = None
    project_id: UUID | None = None

    def __post_init__(self) -> None:
        if not self.roles or not set(self.roles) <= ORGANIZATION_ROLES:
            raise ValueError(
                "organization/project roles required; platform_admin is not an org role"
            )
        if len(set(self.roles)) != len(self.roles):
            raise ValueError("duplicate roles")
        if self.valid_from.utcoffset() is None:
            raise ValueError("timezone-aware validity required")
        if self.valid_until is not None and (
            self.valid_until.utcoffset() is None or self.valid_until <= self.valid_from
        ):
            raise ValueError("invalid membership interval")

    def active_at(self, instant: datetime) -> bool:
        return self.valid_from <= instant and (
            self.valid_until is None or instant < self.valid_until
        )
