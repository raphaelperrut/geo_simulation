"""FOUND-0037 conformance: AI Backend persistence contract, domain and adapter."""

import copy
import json
from dataclasses import FrozenInstanceError
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, ValidationError  # type: ignore[import-untyped]

from contexts.ai.adapters.ai_backend import (
    CONTRACT_NAME,
    backend_format_checker,
    check_method_bindings,
    descriptor_from_record,
    load_contract,
    load_registry,
    validate_persistence_record,
)
from contexts.ai.domain.ai_backend import (
    METHODS,
    PLANNER_CONTRACT_REF,
    VISUAL_CONTEXT_REQUIRED,
    AIBackend,
    BackendRequest,
    BackendResponse,
    MethodBinding,
)

pytestmark = pytest.mark.ai_conformance
PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
CONTRACT = load_contract()
WIRE_ID = "https://schemas.geosaas.local/v2/ai-backend-invocation.schema.json"


def load(rel: str) -> Any:
    return json.loads((PUBLIC / rel).read_text())


def fixture() -> dict[str, Any]:
    record: dict[str, Any] = load("examples/valid/found-0037.json")
    return record


def wire(name: str) -> dict[str, Any]:
    message: dict[str, Any] = load(f"examples/scenarios/{name}.json")
    return message


def assert_wire_valid(message: dict[str, Any]) -> None:
    Draft202012Validator(
        {"$ref": WIRE_ID}, registry=load_registry(), format_checker=backend_format_checker()
    ).validate(message)


def to_request(message: dict[str, Any]) -> BackendRequest:
    return BackendRequest(
        message["method"],
        message["request_id"],
        message["tenant_id"],
        message["idempotency_key"],
        message,
    )


class FakeBackend:
    """In-memory conformance double; independent of any model type."""

    def __init__(self) -> None:
        self.executions = 0
        self.published: dict[str, str] = {}
        self._results: dict[str, BackendResponse] = {}

    def _respond(self, req: BackendRequest, **extra: Any) -> BackendResponse:
        base = wire(f"{req.method}-response")
        base.update(request_id=req.request_id, **extra)
        return BackendResponse(req.method, req.request_id, base["status"], base)

    def supports(self, request: BackendRequest) -> BackendResponse:
        return self._respond(request)

    def estimate(self, request: BackendRequest) -> BackendResponse:
        return self._respond(request)

    def execute(self, request: BackendRequest) -> BackendResponse:
        key = request.idempotency_key or request.request_id
        if key in self._results:
            return self._results[key]
        if request.payload.get("cancel"):
            response = self._respond(
                request,
                execution_status="CANCELLED",
                staged_outputs=[],
                completion_disposition="CLEANED_UP",
            )
        elif request.payload.get("visual_reference") == "MISSING":
            payload = dict(self._respond(request).payload)
            payload.update(
                status="FAILED",
                execution_status="FAILED",
                staged_outputs=[],
                completion_disposition="CLEANED_UP",
                error={
                    "category": "INVALID_REQUEST",
                    "code": VISUAL_CONTEXT_REQUIRED,
                    "retryable": False,
                    "message": "visual reference absent",
                    "backend_error_code": None,
                },
            )
            response = BackendResponse(
                "execute", request.request_id, "FAILED", payload, VISUAL_CONTEXT_REQUIRED
            )
        else:
            self.executions += 1
            response = self._respond(request)
        self._results[key] = response
        return response

    def validate(self, request: BackendRequest) -> BackendResponse:
        if request.payload.get("visual_reference") == "MISSING":
            response = self._respond(
                request,
                valid=False,
                recommended_disposition="REJECT",
                blocking_failures=[{"code": VISUAL_CONTEXT_REQUIRED}],
            )
            return BackendResponse(
                "validate", request.request_id, "OK", response.payload, VISUAL_CONTEXT_REQUIRED
            )
        return self._respond(request)

    def publish(self, request: BackendRequest) -> BackendResponse:
        key = request.payload["publication_key"]
        token = request.payload["compare_and_set_token"]
        if self.published.setdefault(key, token) != token:
            return self._respond(
                request,
                published=False,
                artifact_ids=[],
                publication_manifest_artifact_id=None,
                audit_event_id=None,
            )
        return self._respond(request)


def test_contract_schema_reuse_and_examples() -> None:
    Draft202012Validator.check_schema(CONTRACT)
    validator = Draft202012Validator(
        CONTRACT, registry=load_registry(), format_checker=backend_format_checker()
    )
    validator.validate(fixture())
    invalid = load("examples/invalid/found-0037.json")
    assert len(list(validator.iter_errors(invalid))) >= 2
    with pytest.raises(ValidationError):
        validate_persistence_record(invalid)
    assert "$defs" not in CONTRACT and "interface_methods" not in json.dumps(CONTRACT)
    assert CONTRACT["additionalProperties"] is False
    assert CONTRACT["properties"]["descriptor"] == {
        "$ref": load("schemas/ai-backend.schema.json")["$id"]
    }
    assert CONTRACT["properties"]["invocation"] == {"$ref": WIRE_ID}
    assert (PUBLIC.parents[2] / "05-contracts" / CONTRACT_NAME).read_bytes() == (
        PUBLIC / CONTRACT_NAME
    ).read_bytes()


def test_methods_fixed_at_five_and_integrity_preserved() -> None:
    record = fixture()
    assert record["descriptor"]["interface_methods"] == list(METHODS) and len(METHODS) == 5
    validate_persistence_record(record)
    descriptor = descriptor_from_record(record["descriptor"])
    assert [b.method for b in descriptor.bindings] == list(METHODS)
    assert (
        descriptor.integrity.descriptor_hash == record["descriptor"]["integrity"]["descriptor_hash"]
    )
    assert descriptor.integrity.signature_ref == record["descriptor"]["integrity"]["signature_ref"]
    assert record["outbox"]["descriptor_hash"] == descriptor.integrity.descriptor_hash
    with pytest.raises(FrozenInstanceError):
        descriptor.backend_id = "other"  # type: ignore[misc]
    four = copy.deepcopy(record)
    four["descriptor"]["interface_methods"].remove("estimate")
    with pytest.raises(ValidationError):
        validate_persistence_record(four)
    with pytest.raises(ValueError):
        check_method_bindings(four["descriptor"])
    with pytest.raises(ValueError):
        MethodBinding("plan", "NONE", "NATURAL", "plan_ms")


def test_binding_checks_reject_tampering() -> None:
    tampered = fixture()
    tampered["outbox"]["descriptor_hash"] = "b" * 64
    with pytest.raises(ValueError, match="outbox"):
        validate_persistence_record(tampered)
    bad_key = fixture()
    bad_key["descriptor"]["method_contracts"]["execute"]["timeout_key"] = "missing_ms"
    with pytest.raises(ValueError, match="timeout_key"):
        validate_persistence_record(bad_key)
    bad_side = fixture()
    bad_side["descriptor"]["method_contracts"]["publish"]["side_effects"] = "NONE"
    with pytest.raises(ValidationError):
        validate_persistence_record(bad_side)


def test_idempotency() -> None:
    backend: AIBackend = FakeBackend()
    request = to_request(wire("execute-request"))
    first, second = backend.execute(request), backend.execute(request)
    assert first == second and backend.executions == 1  # type: ignore[attr-defined]
    assert_wire_valid(dict(first.payload))


def test_cancellation() -> None:
    backend = FakeBackend()
    message = wire("execute-request") | {"cancel": True, "idempotency_key": "cancel_key_001"}
    response = backend.execute(to_request(message))
    assert response.payload["execution_status"] == "CANCELLED"
    assert backend.executions == 0
    assert_wire_valid(dict(response.payload))


def test_error_maps_to_failed_status() -> None:
    backend = FakeBackend()
    message = wire("execute-request") | {
        "visual_reference": "MISSING",
        "idempotency_key": "error_key_001",
    }
    response = backend.execute(to_request(message))
    assert response.status == "FAILED" and response.reason_code == VISUAL_CONTEXT_REQUIRED
    assert response.payload["error"]["category"] == "INVALID_REQUEST"
    assert_wire_valid(dict(response.payload))


def test_staging() -> None:
    response = FakeBackend().execute(to_request(wire("execute-request")))
    assert response.payload["completion_disposition"] == "READY_FOR_VALIDATION"
    assert response.payload["staged_outputs"]
    assert_wire_valid(dict(response.payload))
    binding = fixture()["descriptor"]["method_contracts"]["execute"]
    assert binding["side_effects"] == "STAGED_OUTPUTS"


def test_validation() -> None:
    backend = FakeBackend()
    ok = backend.validate(to_request(wire("validate-request")))
    assert ok.payload["valid"] is True
    assert_wire_valid(dict(ok.payload))
    rejected = backend.validate(
        to_request(wire("validate-request") | {"visual_reference": "MISSING"})
    )
    assert rejected.reason_code == VISUAL_CONTEXT_REQUIRED
    assert rejected.payload["valid"] is False
    assert_wire_valid(dict(rejected.payload))


def test_publication_compare_and_set() -> None:
    backend = FakeBackend()
    request = to_request(wire("publish-request"))
    first = backend.publish(request)
    assert first.payload["published"] is True
    assert backend.publish(request).payload["published"] is True  # same token: idempotent
    other = to_request(wire("publish-request") | {"compare_and_set_token": "compare_set_token_002"})
    lost = backend.publish(other)
    assert lost.payload["published"] is False
    assert_wire_valid(dict(first.payload))
    assert_wire_valid(dict(lost.payload))
    assert (
        fixture()["descriptor"]["method_contracts"]["publish"]["idempotency"]
        == "PUBLICATION_KEY_COMPARE_AND_SET"
    )


def test_planner_result_validates_before_publication() -> None:
    """External PlannerResult.v1 is validated on its own; the backend only names it."""
    planner_schema = load("schemas/planner-result.schema.json")
    Draft202012Validator.check_schema(planner_schema)
    validator = Draft202012Validator(planner_schema)
    validator.validate(load("examples/valid/planner-result.json"))
    assert list(validator.iter_errors(load("examples/invalid/planner-result.json")))
    record = fixture()
    assert record["lineage"]["planner_contract_ref"] == {"contract_ref": PLANNER_CONTRACT_REF}
    serialized = json.dumps(CONTRACT)
    assert planner_schema["$id"] not in serialized and "planner-result.schema" not in serialized
    assert "VISUAL_CONTEXT_REQUIRED" not in json.dumps(load("schemas/ai-backend.schema.json"))
    assert VISUAL_CONTEXT_REQUIRED in planner_schema["properties"]["status"]["enum"]
    # reason code is an outbox status value, never a schema type
    assert CONTRACT["properties"]["outbox"]["properties"]["reason_code"]["enum"] == [
        VISUAL_CONTEXT_REQUIRED
    ]
    assert "$defs" not in CONTRACT


def test_domain_has_no_model_names() -> None:
    root = Path(__file__).resolve().parents[1]
    for rel in ("domain/ai_backend.py", "adapters/ai_backend.py"):
        text = (root / rel).read_text().lower()
        assert not any(name in text for name in ("qwen", "kimi", "openai", "anthropic"))
        assert "planner-result" not in text
