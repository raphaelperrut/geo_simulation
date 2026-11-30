"""GEO-0403 HTTP contract, scoped policy evaluation and audit outcomes."""

from __future__ import annotations

import re
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.main import app
from apps.api.routes import geo_0403_bloqueio_server_side as edit_route
from apps.api.schemas.geo_0201_configurar_fastapi import ProblemDetails
from contexts.catalog.domain.data_source import (
    Affine,
    Bounds,
    DataSource,
    GeoSpec,
    NoData,
    NoDataMode,
    Scope,
    SourceKind,
)
from contexts.catalog.domain.provider_policy import LicenseAttestation
from contexts.catalog.domain.source_usage_audit import SourceUsageAuditEvent

pytestmark = pytest.mark.contract_api

PROJECT = "0195acc8-4027-74d0-b2fd-79661557a31d"
PATH = f"/v1/projects/{PROJECT}/edit"
PAYLOAD = {
    "source_id": "src_0123456789",
    "scene_id": "scn_0123456789",
    "operation": "REFINE",
    "aoi_ref": "aoi_0123456789",
    "revision_target": "rev_0123456789",
}
NOW = datetime(2026, 12, 1, tzinfo=UTC)
SCOPE = Scope("tenant-a", "org-a")
PRINCIPAL = Principal("principal-a", SCOPE.organization_id)
SOURCE = DataSource(
    scope=SCOPE,
    source_id=PAYLOAD["source_id"],
    owner_principal_id=PRINCIPAL.principal_id,
    kind=SourceKind.WMS,
    location="https://maps.example.test/wms",
    provider_policy_id="provider-policy.custom-tile-service",
    provider_id="custom-tile-service",
    spec=GeoSpec(4326, Affine(0.1, 0, 0, 0, -0.1, 1), Bounds(0, 0, 1, 1), NoData(NoDataMode.ALPHA)),
    data_source_id=UUID("01930000-0000-7000-8000-000000002810"),
    license_text_hash="a" * 64,
)
LICENSE = LicenseAttestation(
    attestation_id=UUID("01930000-0000-7000-8000-000000002811"),
    provider_policy_id=SOURCE.provider_policy_id,
    provider_id=SOURCE.provider_id,
    policy_version="v1",
    attested_by=PRINCIPAL.principal_id,
    attested_at=NOW - timedelta(hours=1),
    tenant_id=SCOPE.tenant_id,
    project_id=PROJECT,
    source_id=SOURCE.source_id,
    text_hash="a" * 64,
    valid_until=NOW + timedelta(hours=1),
    terms_id="terms",
    terms_version=1,
    accepted_capabilities=frozenset({"can_use_for_inference", "can_create_derivative"}),
)


class Clock(datetime):
    @classmethod
    def now(cls, tz: object = None) -> Clock:
        return cls.fromtimestamp(NOW.timestamp(), UTC)


@dataclass
class Store:
    source: DataSource | None = SOURCE
    attestations: list[LicenseAttestation] = field(default_factory=list)
    events: list[SourceUsageAuditEvent] = field(default_factory=list)
    fail_save: bool = False
    fail_commit: bool = False
    fail_lookup: bool = False

    @contextmanager
    def begin(self, tenant: str) -> Iterator[Store]:
        assert tenant == SCOPE.tenant_id
        yield self
        if self.fail_commit:
            self.events.clear()
            raise RuntimeError("private commit error")

    def open_by_source_id(self, scope: Scope, source_id: str) -> DataSource | None:
        assert scope == SCOPE
        if self.fail_lookup:
            raise RuntimeError("private lookup error")
        # Return even a foreign row in the isolation case to exercise the guard's scope check.
        if self.source is not None and self.source.source_id == source_id:
            return self.source
        return None

    def find(self, *, tenant_id: str, source_id: str) -> list[LicenseAttestation]:
        assert (tenant_id, source_id) == (SCOPE.tenant_id, SOURCE.source_id)
        # Include invalid records to exercise covers() in addition to the repository filter.
        return self.attestations

    def save(self, event: SourceUsageAuditEvent) -> None:
        if self.fail_save:
            raise RuntimeError("private audit error")
        self.events.append(event)


@pytest.fixture
def store(monkeypatch: pytest.MonkeyPatch) -> Store:
    backing = Store()
    monkeypatch.setattr(edit_route, "_uow", backing)
    monkeypatch.setattr(edit_route, "datetime", Clock)
    monkeypatch.setattr(edit_route, "DataSourceRepository", lambda connection: connection)
    monkeypatch.setattr(edit_route, "LicenseAttestationRepository", lambda connection: connection)
    monkeypatch.setattr(
        edit_route, "SourceUsageAuditRepository", lambda connection, *, tenant_id: connection
    )
    return backing


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setitem(app.dependency_overrides, get_tenant, lambda: SCOPE.tenant_id)
    monkeypatch.setitem(app.dependency_overrides, get_principal, lambda: PRINCIPAL)
    return TestClient(app)


def problem(response: Response, status: int) -> ProblemDetails:
    assert response.status_code == status
    assert response.headers["content-type"] == "application/problem+json"
    body = ProblemDetails.model_validate(response.json())
    assert body.status == status
    assert re.fullmatch(r"cor_[0-9a-f]{32}", body.correlation_id)
    if status == 403:
        assert body.model_dump(exclude={"correlation_id"}) == {
            "code": "HTTP_403",
            "type": "urn:geosim:problem:v1:http_403",
            "title": "Forbidden",
            "status": 403,
            "detail": "Forbidden",
            "retryable": False,
        }
    return body


def assert_attempt(
    store: Store,
    body: ProblemDetails,
    decision: str,
    operation: str,
    *,
    attestation_id: UUID | None = None,
    policy_version: str = "v1",
) -> None:
    (event,) = store.events
    assert event.audit_id.version == 7
    assert event.event_kind == "ATTEMPT"
    assert (event.project_id, event.source_id, event.actor_id) == (
        PROJECT,
        SOURCE.source_id,
        PRINCIPAL.principal_id,
    )
    assert store.source is not None
    assert event.provider_policy_id == store.source.provider_policy_id
    assert event.policy_version == policy_version
    assert event.occurred_at == NOW
    assert (event.decision, event.operation, event.attestation_id) == (
        decision,
        operation,
        attestation_id,
    )
    assert event.correlation_id == body.correlation_id


@pytest.mark.parametrize("prefix", ["", "/v1", "/api/v1"])
def test_requires_authentication(store: Store, prefix: str) -> None:
    response = TestClient(app).post(f"{prefix}/projects/{PROJECT}/edit", json=PAYLOAD)
    problem(response, 401)
    assert response.headers["www-authenticate"] == "Bearer"
    assert not store.events


def test_missing_attestation(client: TestClient, store: Store) -> None:
    body = problem(client.post(PATH, json=PAYLOAD), 403)
    assert_attempt(store, body, "REQUIRE_ATTESTATION", "can_use_for_inference")


@pytest.mark.parametrize(
    ("attestation", "operation"),
    [
        (replace(LICENSE, source_id="src_foreign123"), "can_use_for_inference"),
        (
            replace(LICENSE, project_id="0195acc8-4027-74d0-b2fd-79661557a31e"),
            "can_use_for_inference",
        ),
        (replace(LICENSE, tenant_id="tenant-b"), "can_use_for_inference"),
        (replace(LICENSE, attested_by="principal-b"), "can_use_for_inference"),
        (replace(LICENSE, valid_until=NOW), "can_use_for_inference"),
        (replace(LICENSE, attested_at=NOW + timedelta(minutes=1)), "can_use_for_inference"),
        (replace(LICENSE, text_hash="b" * 64), "can_use_for_inference"),
        (
            replace(LICENSE, accepted_capabilities=frozenset({"can_use_for_inference"})),
            "can_create_derivative",
        ),
    ],
)
def test_invalid_attestation(
    client: TestClient, store: Store, attestation: LicenseAttestation, operation: str
) -> None:
    store.attestations = [attestation]
    body = problem(client.post(PATH, json=PAYLOAD), 403)
    assert_attempt(store, body, "DENY", operation)


def test_valid_attestation_is_audited_but_edit_is_unavailable(
    client: TestClient, store: Store
) -> None:
    newer_invalid = replace(LICENSE, attested_at=NOW, text_hash="b" * 64)
    store.attestations = [LICENSE, newer_invalid]
    response = client.post(PATH, json=PAYLOAD, headers={"X-Correlation-ID": "untrusted"})
    body = problem(response, 501)
    assert body.detail == "Edição ainda não disponível."
    assert_attempt(
        store, body, "ALLOW", "can_create_derivative", attestation_id=LICENSE.attestation_id
    )


def test_unknown_policy(client: TestClient, store: Store) -> None:
    store.source = replace(SOURCE, provider_policy_id="unknown-policy")
    body = problem(client.post(PATH, json=PAYLOAD), 403)
    assert_attempt(store, body, "DENY", "can_create_derivative", policy_version="")


@pytest.mark.parametrize(
    "source",
    [
        None,
        replace(SOURCE, scope=Scope("tenant-b", SCOPE.organization_id)),
        replace(SOURCE, scope=Scope(SCOPE.tenant_id, "org-b")),
    ],
)
def test_source_is_missing_or_outside_scope(
    client: TestClient, store: Store, source: DataSource | None
) -> None:
    store.source = source
    response = problem(client.post(PATH, json=PAYLOAD), 404)
    assert response.detail == "Not Found"
    assert not store.events


def test_source_id_is_required(client: TestClient, store: Store) -> None:
    payload = {key: value for key, value in PAYLOAD.items() if key != "source_id"}
    problem(client.post(PATH, json=payload), 422)
    assert not store.events


def test_cannot_inject_attestation_via_frontend_bypass(client: TestClient, store: Store) -> None:
    payload = {**PAYLOAD, "attestation": str(LICENSE.attestation_id)}
    response = client.post(PATH, json=payload)
    problem(response, 403)
    assert str(LICENSE.attestation_id) not in response.text
    assert not store.events


@pytest.mark.parametrize("failure", ["fail_save", "fail_commit", "fail_lookup"])
def test_guard_fails_closed(client: TestClient, store: Store, failure: str) -> None:
    store.attestations = [LICENSE]
    setattr(store, failure, True)
    problem(client.post(PATH, json=PAYLOAD), 403)
    assert not store.events


def test_runtime_openapi_advertises_strict_body_and_problem_responses() -> None:
    spec = app.openapi()
    operation = spec["paths"]["/v1/projects/{project_id}/edit"]["post"]
    assert operation["operationId"] == "submitEdit"
    assert not any(code.startswith("2") for code in operation["responses"])
    for code in ("403", "501"):
        assert set(operation["responses"][code]["content"]) == {"application/problem+json"}
    schema = spec["components"]["schemas"]["EditRequestV1"]
    assert "source_id" in schema["required"]
    assert schema["additionalProperties"] is False
