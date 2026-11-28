"""FOUND-0015: immutable records, scope contract and migration invariants."""

import json
from dataclasses import FrozenInstanceError
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from contexts.identity.domain.tenancy import OrganizationMembership, Principal, UserIdentity

ROOT = Path(__file__).resolve().parents[3]
IDENTIFIER = UUID(int=1)


def membership(**changes: object) -> OrganizationMembership:
    values = dict(
        tenant_id=IDENTIFIER,
        organization_id=IDENTIFIER,
        principal_id=IDENTIFIER,
        membership_id=IDENTIFIER,
        roles=("viewer",),
        valid_from=datetime(2026, 11, 16, tzinfo=UTC),
    )
    values.update(changes)
    return OrganizationMembership(**values)  # type: ignore[arg-type]


def test_temporal_membership_is_immutable() -> None:
    start = datetime(2026, 11, 16, tzinfo=UTC)
    end = start + timedelta(days=1)
    item = membership(valid_until=end, project_id=UUID(int=2))
    assert item.active_at(start)
    assert not item.active_at(start - timedelta(seconds=1))
    assert not item.active_at(end)
    with pytest.raises(FrozenInstanceError):
        item.project_id = IDENTIFIER  # type: ignore[misc]


@pytest.mark.parametrize(
    "changes",
    [
        {"roles": ()},
        {"roles": ("platform_admin",)},
        {"roles": ("viewer", "viewer")},
        {"valid_from": datetime(2026, 11, 16)},
        {"valid_until": datetime(2026, 11, 15, tzinfo=UTC)},
    ],
)
def test_invalid_membership(changes: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        membership(**changes)


def test_principal_and_oidc_identity() -> None:
    assert Principal(IDENTIFIER, IDENTIFIER, "service_account").kind == "service_account"
    with pytest.raises(ValueError):
        UserIdentity(IDENTIFIER, IDENTIFIER, "", "subject")


def test_scope_contract_examples() -> None:
    base = ROOT / "contexts/identity/contracts-public"
    schema = json.loads(
        (base / "found_0015_definir_schema_base_multi_tenant_persistence.json").read_text()
    )
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    valid = json.loads((base / "examples/valid/found-0015.json").read_text())
    validator.validate(valid)
    invalid = json.loads((base / "examples/invalid/found-0015.json").read_text())
    assert list(validator.iter_errors(invalid))
    assert list(validator.iter_errors({**valid, "tenant_id": "invalid"}))
    assert list(validator.iter_errors({**valid, "roles": ["owner"]}))


def test_migration_owns_only_identity_and_scopes_foreign_keys() -> None:
    sql = (ROOT / "migrations/identity/202611160039_identity_tenancy.sql").read_text()
    assert "CREATE TABLE identity.organization_membership" in sql
    assert "FOREIGN KEY (tenant_id, organization_id)" in sql
    assert "FOREIGN KEY (tenant_id, principal_id)" in sql
    assert "REFERENCES projects." not in sql
    assert "CREATE TABLE identity.project" not in sql
    assert "DROP " not in sql


@pytest.mark.integration_database
def test_postgresql_migration_and_cross_tenant_constraints() -> None:
    """Run only against an explicitly supplied empty disposable database."""
    import os
    import shutil
    import subprocess

    url = os.environ.get("IDENTITY_TEST_DATABASE_URL")
    if not url or not shutil.which("psql"):
        pytest.skip("requires psql and IDENTITY_TEST_DATABASE_URL (empty disposable PostgreSQL)")
    sql = (ROOT / "migrations/identity/202611160039_identity_tenancy.sql").read_text()
    sql = sql.replace("COMMIT;", "")
    checks = """
    INSERT INTO identity.tenant VALUES
      ('00000000-0000-0000-0000-000000000001'),
      ('00000000-0000-0000-0000-000000000002');
    INSERT INTO identity.organization VALUES
      ('00000000-0000-0000-0000-000000000001',
       '00000000-0000-0000-0000-000000000003');
    INSERT INTO identity.principal VALUES
      ('00000000-0000-0000-0000-000000000002',
       '00000000-0000-0000-0000-000000000004', 'service_account');
    DO $$ BEGIN
      BEGIN
        INSERT INTO identity.organization_membership VALUES
          ('00000000-0000-0000-0000-000000000001',
           '00000000-0000-0000-0000-000000000003',
           '00000000-0000-0000-0000-000000000005',
           '00000000-0000-0000-0000-000000000004',
           NULL, ARRAY['viewer'], now(), NULL);
        RAISE EXCEPTION 'cross-tenant membership accepted';
      EXCEPTION WHEN foreign_key_violation THEN NULL;
      END;
    END $$;
    ROLLBACK;
    """
    result = subprocess.run(
        ["psql", "--no-psqlrc", "--set=ON_ERROR_STOP=1", "--dbname", url],
        input=sql + checks,
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, "PostgreSQL migration/constraint check failed"
