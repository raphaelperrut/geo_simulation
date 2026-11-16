"""Identity policy specification, not an authentication/runtime integration.

Inputs are constructed server-side after OIDC validation. UI claims are ignored.
The matrix is a minimal union, with no hierarchy or implicit scope promotion.
External policy gates must all pass before an operation is authorized.
"""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from contexts.identity.domain.tenancy import OrganizationMembership, Principal


@dataclass(frozen=True)
class Capability:
    name: str


@dataclass(frozen=True)
class Role:
    name: str


@dataclass(frozen=True)
class Scope:
    name: str
    tenant_id: UUID
    organization_id: UUID
    resource_id: UUID
    project_id: UUID | None = None


# No role inherits another role. Platform privileges never imply project access.
MATRIX = (
    ("platform_admin", "platform", frozenset({"platform.manage"})),
    *(
        (role, scope, frozenset(capabilities))
        for scope in ("organization", "project")
        for role, capabilities in (
            ("owner", ("lifecycle.manage", "ownership.delegate")),
            ("admin", ("members.manage", "configuration.manage")),
            ("project_manager", ("projects.manage",)),
            ("editor", ("edits.create",)),
            ("analyst", ("analyses.run", "reviews.perform")),
            ("viewer", ("resource.read",)),
        )
    ),
)
CAPABILITIES = frozenset(c for _, _, capabilities in MATRIX for c in capabilities)
ROLES = frozenset(role for role, _, _ in MATRIX)
SCOPES = frozenset({"platform", "organization", "project"})


@dataclass(frozen=True)
class AuthorizationPolicy:
    # Time is supplied by the trusted caller, never read from a clock here.
    evaluated_at: datetime
    token_validated: bool
    # Fixed markers only: never store bearer token, subject, issuer URL or PII.
    token_provenance: str = "validated_oidc"
    issuer_provenance: str = "keycloak"
    platform_roles: tuple[Role, ...] = ()
    # ProviderPolicy/quota/export are extensions, not implemented integrations.
    # Caller supplies applicable gates; an unknown/pending gate denies.
    extension_checks: tuple[bool, ...] = ()


@dataclass(frozen=True)
class AccessDecision:
    effect: str
    reason: str
    evaluated_at: datetime | None
    token_provenance: str
    issuer_provenance: str


def evaluate(
    policy: AuthorizationPolicy,
    principal: Principal,
    membership: OrganizationMembership | None,
    capability: Capability,
    scope: Scope,
    resource: Scope,
) -> AccessDecision:
    """Pure fail-closed policy check; reasons contain fixed codes only.

    Membership is required independently of roles, even for platform scope.
    Org-wide membership cannot silently confer project-scoped grants.
    Denial precedes the union of exact role/scope grants.
    """
    instant = None
    provenance_valid = False

    def decision(effect: str, reason: str) -> AccessDecision:
        return AccessDecision(
            effect,
            reason,
            instant,
            "validated_oidc" if provenance_valid else "unavailable",
            "keycloak" if provenance_valid else "unavailable",
        )

    try:
        if type(policy) is not AuthorizationPolicy:
            return decision("deny", "invalid_input")
        if type(policy.evaluated_at) is not datetime or policy.evaluated_at.utcoffset() is None:
            return decision("deny", "invalid_provenance")
        instant = policy.evaluated_at
        if (
            policy.token_validated is not True
            or policy.token_provenance != "validated_oidc"
            or policy.issuer_provenance != "keycloak"
        ):
            return decision("deny", "invalid_provenance")
        provenance_valid = True
        if (
            type(principal) is not Principal
            or type(membership) is not OrganizationMembership
            or type(capability) is not Capability
            or type(scope) is not Scope
            or type(resource) is not Scope
        ):
            return decision("deny", "invalid_input")
        if (
            type(capability.name) is not str
            or capability.name not in CAPABILITIES
            or type(scope.name) is not str
            or scope.name not in SCOPES
        ):
            return decision("deny", "unknown_claim")
        for context in (scope, resource):
            if any(
                type(value) is not UUID
                for value in (context.tenant_id, context.organization_id, context.resource_id)
            ) or (context.project_id is not None and type(context.project_id) is not UUID):
                return decision("deny", "invalid_scope")
        if scope != resource or (scope.name == "project") != (scope.project_id is not None):
            return decision("deny", "resource_mismatch")
        if (
            principal.tenant_id != scope.tenant_id
            or membership.tenant_id != scope.tenant_id
            or membership.organization_id != scope.organization_id
            or membership.principal_id != principal.principal_id
            or membership.project_id != scope.project_id
        ):
            return decision("deny", "membership_scope_mismatch")
        if not membership.active_at(instant):
            return decision("deny", "inactive_membership")
        if (
            type(membership.roles) is not tuple
            or not membership.roles
            or any(
                type(role) is not str or role not in ROLES or role == "platform_admin"
                for role in membership.roles
            )
            or type(policy.platform_roles) is not tuple
            or any(
                type(role) is not Role or role.name != "platform_admin"
                for role in policy.platform_roles
            )
        ):
            return decision("deny", "unknown_role")
        if type(policy.extension_checks) is not tuple or any(
            check is not True for check in policy.extension_checks
        ):
            return decision("deny", "extension_denied")
        roles = (
            tuple(role.name for role in policy.platform_roles)
            if scope.name == "platform"
            else membership.roles
        )
        allowed = frozenset(
            c
            for role, level, grants in MATRIX
            if role in roles and level == scope.name
            for c in grants
        )
        if capability.name not in allowed:
            return decision("deny", "insufficient_capability")
        return decision("allow", "policy_satisfied")
    except (AttributeError, TypeError, ValueError, OverflowError):
        return decision("deny", "malformed_input")
