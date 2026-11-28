"""FOUND-0016 policy and public contract oracles."""

import json
from dataclasses import FrozenInstanceError, asdict, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from contexts.identity.domain.authorization import (
    MATRIX,
    AuthorizationPolicy,
    Capability,
    Role,
    Scope,
    evaluate,
)
from contexts.identity.domain.tenancy import OrganizationMembership, Principal

NOW = datetime(2026, 11, 16, tzinfo=UTC)
ID = UUID(int=1)
PRINCIPAL = Principal(ID, ID, "human")
SCOPE = Scope("project", ID, ID, ID, ID)
MEMBER = OrganizationMembership(ID, ID, ID, ID, ("viewer",), NOW, project_id=ID)
POLICY = AuthorizationPolicy(NOW, True)
READ = Capability("resource.read")


def check(
    policy=POLICY,
    principal=PRINCIPAL,
    member=MEMBER,
    capability=READ,
    scope=SCOPE,
    resource=SCOPE,
):
    return evaluate(policy, principal, member, capability, scope, resource)


def test_allow_and_immutability():
    assert check().effect == "allow"
    with pytest.raises(FrozenInstanceError):
        POLICY.token_validated = False  # type: ignore[misc]
    assert all(isinstance(grants, frozenset) for _, _, grants in MATRIX)


@pytest.mark.parametrize(
    "changes",
    [
        {"member": None},
        {
            "member": replace(MEMBER, valid_until=NOW + timedelta(seconds=1)),
            "policy": replace(POLICY, evaluated_at=NOW + timedelta(seconds=1)),
        },
        {"policy": replace(POLICY, token_validated=False)},
        {"policy": replace(POLICY, evaluated_at=NOW.replace(tzinfo=None))},
        {"policy": replace(POLICY, extension_checks=(False,))},
        {"policy": replace(POLICY, extension_checks=(None,))},  # type: ignore[arg-type]
        {"policy": replace(POLICY, issuer_provenance="untrusted")},
        {"capability": Capability("unknown")},
        {"capability": Capability([])},  # type: ignore[arg-type]
        {"scope": replace(SCOPE, name="unknown")},
        {"resource": replace(SCOPE, resource_id=UUID(int=2))},
        {"member": replace(MEMBER, project_id=UUID(int=2))},
        {"member": replace(MEMBER, tenant_id=UUID(int=2))},
        {"member": replace(MEMBER, organization_id=UUID(int=2))},
        {"member": replace(MEMBER, principal_id=UUID(int=2))},
        {"principal": None},
        {
            "capability": Capability("platform.manage"),
            "policy": replace(POLICY, platform_roles=(Role("platform_admin"),)),
        },
    ],
)
def test_deny(changes):
    assert check(**changes).effect == "deny"


def test_minimal_union_and_no_implicit_project_grant():
    member = replace(MEMBER, roles=("owner", "viewer"))
    assert check(member=member).effect == "allow"
    assert check(member=member, capability=Capability("ownership.delegate")).effect == "allow"
    assert check(member=member, capability=Capability("edits.create")).effect == "deny"
    assert check(member=replace(MEMBER, project_id=None)).effect == "deny"


@pytest.mark.parametrize("role,level,grants", MATRIX)
def test_exact_matrix(role, level, grants):
    scope = replace(SCOPE, name=level, project_id=ID if level == "project" else None)
    member = replace(
        MEMBER, project_id=scope.project_id, roles=("viewer",) if level == "platform" else (role,)
    )
    policy = replace(POLICY, platform_roles=(Role(role),) if level == "platform" else ())
    for grant in grants:
        assert (
            check(
                policy=policy,
                member=member,
                scope=scope,
                resource=scope,
                capability=Capability(grant),
            ).effect
            == "allow"
        )


def test_contracts_and_decision():
    base = Path(__file__).resolve().parents[1] / "contracts-public"
    for path in [
        base / "schemas/authorization-public.schema.json",
        base / "found_0016_definir_autorizacao_contextual_server_side.json",
    ]:
        schema = json.loads(path.read_text())
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        validator.validate(
            json.loads((base / "examples/valid/authorization-public.json").read_text())
        )
        assert list(
            validator.iter_errors(
                json.loads((base / "examples/invalid/authorization-public.json").read_text())
            )
        )
        decision = asdict(check())
        decision["evaluated_at"] = decision["evaluated_at"].isoformat()
        validator.validate(dict(schema_version="1.0.0", **decision))
        assert schema["x-role-scope-capabilities"] == [
            dict(role=r, scope=s, capabilities=sorted(c)) for r, s, c in MATRIX
        ]


@pytest.mark.parametrize("roles", [("unknown",), (["owner"],), ("platform_admin",), ()])
def test_hostile_membership_claims(roles):
    # Simulate deserialization bypassing constructor validation.
    member = replace(MEMBER)
    object.__setattr__(member, "roles", roles)
    assert check(member=member).effect == "deny"


def test_provenance_is_sanitized_and_missing_claims_deny():
    result = check(policy=replace(POLICY, token_provenance="secret-token"))
    assert result.effect == "deny"
    assert result.token_provenance == "unavailable"
    assert "secret-token" not in str(result)
    assert check(policy=None).effect == "deny"
    assert check(policy=replace(POLICY, platform_roles=(Role("owner"),))).effect == "deny"
    assert check(member=replace(MEMBER, valid_from=NOW + timedelta(seconds=1))).effect == "deny"
