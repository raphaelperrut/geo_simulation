"""FOUND-0037 conformance: AI Backend persistence contract, domain and adapter."""

import copy
import json
from dataclasses import FrozenInstanceError
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, ValidationError

from contexts.ai.adapters.ai_backend import (
    CONTRACT_NAME,
    backend_format_checker,
    check_method_bindings,
    descriptor_from_record,
    load_contract,
    load_registry,
    validate_descriptor,
    validate_persistence_record,
)
from contexts.ai.domain.ai_backend import (
    METHODS,
    PLANNER_CONTRACT_REF,
    REASON_CODES,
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


@pytest.mark.parametrize(
    ("backend_id", "operation", "modalities"),
    [
        ("ImageEditBackend", "image.edit.v1", ["RASTER"]),
        ("SegmentationBackend", "mask.segment.v1", ["RASTER", "MASK"]),
        ("AnalysisBackend", "edit.intent.interpret.v1", ["TEXT", "STRUCTURED_CONTEXT"]),
        ("VectorizationBackend", "vector.vectorize.v1", ["RASTER", "VECTOR"]),
    ],
)
def test_geo_0105_model_descriptor(backend_id: str, operation: str, modalities: list[str]) -> None:
    record = fixture()
    descriptor = record["descriptor"]
    descriptor.update(
        schema_version="2.1.0",
        backend_id=backend_id,
        backend_kind="MODEL",
        supported_operations=[operation],
        supported_modalities=modalities,
    )
    projected = validate_descriptor(descriptor)
    assert projected.backend_id == backend_id
    assert projected.adapter_version == descriptor["adapter_version"]
    assert projected.supported_operations == (operation,)
    assert projected.supported_modalities == tuple(modalities)
    assert tuple(binding.method for binding in projected.bindings) == METHODS
    for method in ("supports", "estimate"):
        assert_wire_valid(
            wire(f"{method}-request")
            | {"contract_version": "2.1.0", "operation": operation, "backend_id": backend_id}
        )
    with pytest.raises(ValidationError):
        validate_descriptor(
            {key: value for key, value in descriptor.items() if key != "backend_kind"}
        )
    with pytest.raises(ValueError, match="catalog operation"):
        validate_descriptor(descriptor | {"supported_operations": ["edit.plan.generate.v1"]})


@pytest.mark.parametrize("backend_id", ["RasterRepository", "TileProvider"])
def test_geo_0105_data_descriptor(backend_id: str) -> None:
    model = fixture()["descriptor"]
    descriptor = {
        key: model[key]
        for key in (
            "kind",
            "adapter_version",
            "provider",
            "execution_mode",
            "health_contract",
            "error_mapping",
            "security_profile",
            "production_status",
            "feature_flag",
            "integrity",
        )
    } | {
        "schema_version": "2.1.0",
        "backend_id": backend_id,
        "backend_kind": "DATA",
        "interface_methods": [],
        "method_contracts": {},
        "supported_operations": [],
        "supported_modalities": ["RASTER"],
    }
    assert validate_descriptor(descriptor).bindings == ()
    for tampering in (
        {"backend_kind": "MODEL"},
        {"backend_kind": "UNKNOWN"},
        {"backend_id": "VectorizationBackend"},
        {"interface_methods": ["estimate", "execute"]},
        {"method_contracts": model["method_contracts"]},
        {"supported_operations": ["vector.vectorize.v1"]},
    ):
        with pytest.raises(ValidationError):
            validate_descriptor(descriptor | tampering)
    with pytest.raises(ValidationError):
        assert_wire_valid(wire("execute-request") | {"backend_id": backend_id})


def test_geo_0105_execute_envelope() -> None:
    message = wire("execute-request") | {
        "contract_version": "2.1.0",
        "backend_id": "VectorizationBackend",
    }
    assert_wire_valid(message)
    request = to_request(message)
    assert request.tenant_id == message["tenant_id"]
    assert request.idempotency_key == message["idempotency_key"]
    assert request.payload["deadline"] == message["deadline"]
    assert request.payload["cancellation_token_ref"] == message["cancellation_token_ref"]
    for tampering in (
        {"idempotency_key": None},
        {"tenant_id": ""},
        {"role": "admin"},
        {"command": "unsupported"},
        {"method": "plan"},
    ):
        with pytest.raises(ValidationError):
            assert_wire_valid(message | tampering)
    with pytest.raises(ValueError, match="idempotency_key"):
        to_request(message | {"idempotency_key": None})

    schema = load("schemas/ai-backend-invocation.schema.json")
    assert tuple(schema["$defs"]["reasonCode"]["enum"]) == REASON_CODES
    response = wire("supports-response") | {"contract_version": "2.1.0"}
    assert_wire_valid(response | {"reason_codes": [VISUAL_CONTEXT_REQUIRED]})
    with pytest.raises(ValidationError):
        assert_wire_valid(response | {"reason_codes": ["UNKNOWN_REASON"]})
    with pytest.raises(ValidationError):
        assert_wire_valid(response | {"status": "UNKNOWN"})


@pytest.mark.geo
@pytest.mark.parametrize(("width", "height"), [(512, 512), (1, 1)], ids=["nominal", "one-pixel"])
def test_geo_0105_raster_artifact(width: int, height: int) -> None:
    contracts = PUBLIC.parents[2] / "05-contracts"
    geo = json.loads((contracts / "examples/valid/geospatial-reference.json").read_text())
    geo.update(
        width=width,
        height=height,
        bounds=[100000, 9000000 - 5 * height, 100000 + 5 * width, 9000000],
    )
    schema = json.loads((contracts / "schemas/geospatial-reference.schema.json").read_text())
    validator = Draft202012Validator(schema)
    validator.validate(geo)
    assert geo["crs"] == "EPSG:31983"
    dx, _, x, _, dy, y = geo["transform"]
    assert geo["bounds"] == [x, y + height * dy, x + width * dx, y]
    assert geo["nodata_values"] == [None, None, None, 0]
    assert geo["nodata_policy"] == "VALIDITY_MASK"
    for tampering in (
        {"crs": ""},
        {"transform": [dx, dy]},
        {"bounds": [x, y]},
        {"nodata_policy": "UNKNOWN"},
        {"width": 0},
    ):
        with pytest.raises(ValidationError):
            validator.validate(geo | tampering)

    example = contracts / "examples/scenarios/artifact-profiles/valid/geotiff.json"
    artifact = json.loads(example.read_text())
    metadata = artifact["geospatial"]
    metadata.update(
        {key: geo[key] for key in metadata.keys() & geo.keys() - {"bands", "grid_alignment"}}
    )
    metadata["bands"] = len(geo["bands"])
    artifact_schema = json.loads((contracts / "schemas/artifact.schema.json").read_text())
    Draft202012Validator(artifact_schema).validate(artifact)
    assert artifact["artifact_type"] == "GEOTIFF"
    for key in ("crs", "transform", "bounds", "nodata_policy"):
        assert artifact["geospatial"][key] == geo[key]
