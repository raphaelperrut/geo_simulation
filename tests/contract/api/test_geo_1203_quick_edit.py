"""GEO-1203 Quick Edit HTTP contract: typed errors, fail-closed wiring, OpenAPI published."""

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from fastapi.testclient import TestClient

from apps.api.main import app
from contexts.editing.application.geo_1203_quick_edit import (
    BaseImage,
    EditRefusedError,
    LicenseDeniedError,
    SessionNotFoundError,
    UserMaskInput,
)

pytestmark = pytest.mark.contract_api
BODY: dict[str, Any] = {
    "instruction": "pavimentar o quintal",
    "source_id": "source-0001",
    "base_id": "base-0001",
    "mask_id": "mask-0001",
}
PATH = "/v1/projects/proj-0001/quick-edits"


class Inputs:
    def __init__(self, found: bool = True) -> None:
        self.found = found
        self.calls: list[tuple[str, str, str, str]] = []

    def load(self, tenant: str, project: str, base_id: str, mask_id: str) -> Any:
        self.calls.append((tenant, project, base_id, mask_id))
        if not self.found:
            return None
        return (
            BaseImage(base_id, tenant, project, 1, 1, b"\0\0\0", "EPSG:31983", (1, 0, 0, 0, -1, 0)),
            UserMaskInput(mask_id, tenant, base_id, 1, 1, b"\1"),
        )


class Service:
    def __init__(self, error: Exception | None = None) -> None:
        self.error = error

    def submit(self, request: Any) -> Any:
        if self.error:
            raise self.error
        base = request.base
        return SimpleNamespace(
            session_id="s1", state="AWAITING_CHOICE", base=base, overlay=None, variations=()
        )

    def choose(self, session_id: str, tenant: str, index: int) -> Any:
        raise SessionNotFoundError("session not found")

    def rollback(self, session_id: str, tenant: str) -> Any:
        raise SessionNotFoundError("session not found")


@pytest.fixture
def client() -> Any:
    app.state.dev_local_auth = True
    with TestClient(app, client=("127.0.0.1", 50000)) as test_client:
        yield test_client
    for name in ("quick_edit_service", "quick_edit_inputs"):
        if hasattr(app.state, name):
            delattr(app.state, name)
    del app.state.dev_local_auth


def test_unconfigured_is_fail_closed(client: TestClient) -> None:
    response = client.post(PATH, json=BODY)
    assert response.status_code == 501 and response.json()["code"] == "QUICK_EDIT_NOT_CONFIGURED"


def test_router_refusal_is_a_typed_error_never_success(client: TestClient) -> None:
    app.state.quick_edit_inputs = Inputs()
    refusal = EditRefusedError(("MANIFEST_EXECUTION_INELIGIBLE",), "r" * 64, "audit-1")
    app.state.quick_edit_service = Service(refusal)
    response = client.post(PATH, json=BODY)
    body = response.json()
    assert response.status_code == 422 and body["code"] == "EDIT_REFUSED"
    assert body["reason_codes"] == ["MANIFEST_EXECUTION_INELIGIBLE"]


def test_license_denied_and_missing_inputs(client: TestClient) -> None:
    app.state.quick_edit_inputs = Inputs()
    app.state.quick_edit_service = Service(LicenseDeniedError("no attestation"))
    assert client.post(PATH, json=BODY).status_code == 403
    app.state.quick_edit_inputs = Inputs(found=False)  # other tenant/project: indistinguishable
    assert client.post(PATH, json=BODY).status_code == 404


def test_tenant_comes_from_the_principal_and_server_fields_are_rejected(client: TestClient) -> None:
    inputs = Inputs()
    app.state.quick_edit_inputs, app.state.quick_edit_service = inputs, Service()
    assert client.post(PATH, json=BODY).status_code == 201
    assert inputs.calls[0][0] == "dev-local"
    for extra in ({"tenant_id": "local"}, {"seed": 1}, {"model_manifest_id": "no-model-user-mask"}):
        assert client.post(PATH, json=BODY | extra).status_code == 422
    assert client.post(PATH, json=BODY | {"variations": 4}).status_code == 422


def test_choice_and_rollback_errors_are_typed(client: TestClient) -> None:
    app.state.quick_edit_service = Service()
    assert client.post("/v1/quick-edits/session-0001/choice", json={"index": 0}).status_code == 404
    assert client.post("/v1/quick-edits/session-0001/rollback").status_code == 404


def test_openapi_publishes_the_quick_edit_routes() -> None:
    document = app.openapi()
    assert document == json.loads(Path("openapi.json").read_text(encoding="utf-8"))
    assert "/v1/projects/{project_id}/quick-edits" in document["paths"]
    assert "/v1/quick-edits/{session_id}/choice" in document["paths"]
