"""Verifica o contrato OpenAPI estático da ocorrência GEO-0207@1.2."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pytest
import yaml  # type: ignore[import-untyped]
from fastapi.openapi.models import OpenAPI
from jsonschema import Draft202012Validator, FormatChecker

pytestmark = pytest.mark.contract_api
ROOT = Path(__file__).resolve().parents[3]
CONTRACT = ROOT / "platform/contracts-kernel/api/geo_0207_contratos_http_minimos.yaml"
PROBLEM_MEDIA = "application/problem+json"
SCHEMA_PREFIX = "#/components/schemas/"
PROJECT = "/projects/{project_id}"
RESOURCES = {
    (f"{PROJECT}/assets", "get"): "assets",
    (f"{PROJECT}/edit", "post"): "edit",
    (f"{PROJECT}/segment", "post"): "segment",
    (f"{PROJECT}/vectorize", "post"): "vectorize",
    (f"{PROJECT}/workflows", "post"): "workflows",
    (f"{PROJECT}/workflows/{{workflow_run_id}}", "get"): "workflows",
    (f"{PROJECT}/jobs/{{job_id}}", "get"): "jobs",
    ("/models", "get"): "models",
}

UUID = "0195acc8-4027-74d0-b2fd-79661557a31d"
ASSET = {"asset_id": UUID, "name": "Ortomosaico"}
MODEL = {"model_id": "mdl_0123456789", "revision": "1.0.0"}
PROBLEM = {
    "type": "urn:geosim:problem:v1:http_404",
    "status": 404,
    "code": "HTTP_404",
    "title": "Not Found",
    "detail": "Not Found",
    "correlation_id": "cor_0123456789abcdef",
    "retryable": False,
}
SCHEMA_CASES: dict[str, tuple[Any, Any]] = {
    "OpaqueIdV1": ("job_0123456789", "1"),
    "UuidV1": (UUID, "not-a-uuid"),
    "LimitV1": (200, 201),
    "OffsetV1": (10000, 10001),
    "AssetListResponseV1": ([ASSET], [ASSET] * 201),
    "AssetResponseV1": (ASSET, {**ASSET, "storage_key": "private"}),
    "EditRequestV1": (
        {
            "source_id": "src_0123456789",
            "scene_id": "scn_0123456789",
            "operation": "REFINE",
            "aoi_ref": "aoi_0123456789",
            "revision_target": "rev_0123456789",
        },
        {
            "source_id": "src_0123456789",
            "scene_id": "scn_0123456789",
            "operation": "DELETE",
            "aoi_ref": "aoi_0123456789",
            "revision_target": "rev_0123456789",
        },
    ),
    "SegmentRequestV1": (
        {"raster_dataset_id": "ras_0123456789", "method": "BOX"},
        {"raster_dataset_id": "ras_0123456789", "method": "VECTORIZATION"},
    ),
    "VectorizeRequestV1": (
        {"segmentation_run_id": "seg_0123456789"},
        {"segmentation_run_id": "seg_0123456789", "tenant_id": "ten_0123456789"},
    ),
    "WorkflowRequestV1": (
        {"workflow_name": "render", "workflow_version": "1.0.0", "inputs": {"bands": [1, 2]}},
        {"workflow_name": "../render", "workflow_version": "1.0.0"},
    ),
    "WorkflowResponseV1": (
        {"workflow_run_id": "wfr_0123456789", "state": "RUNNING"},
        {"workflow_run_id": "wfr_0123456789", "state": "LEASED"},
    ),
    "JobResponseV1": (
        {"job_id": "job_0123456789", "run_id": UUID, "state": "QUEUED"},
        {"job_id": "job_0123456789", "run_id": UUID, "state": "CANCELLING"},
    ),
    "ModelListResponseV1": ([MODEL], [MODEL] * 201),
    "ModelResponseV1": (MODEL, {**MODEL, "revision": "latest"}),
    "ProblemDetailsV1": (PROBLEM, {**PROBLEM, "status": 200}),
    "NotFoundProblemV1": (PROBLEM, {**PROBLEM, "detail": "Resource belongs to another project"}),
}


@pytest.fixture(scope="module")
def spec() -> dict[str, Any]:
    document = yaml.safe_load(CONTRACT.read_text(encoding="utf-8"))
    assert isinstance(document, dict)
    return document


def resolve_component(spec: dict[str, Any], value: dict[str, Any], kind: str) -> dict[str, Any]:
    if "$ref" not in value:
        return value
    prefix = f"#/components/{kind}/"
    ref = value["$ref"]
    assert ref.startswith(prefix)
    component: dict[str, Any] = spec["components"][kind][ref.removeprefix(prefix)]
    return component


def operations(spec: dict[str, Any]) -> dict[tuple[str, str], dict[str, Any]]:
    return {
        (path, method): operation
        for path, item in spec["paths"].items()
        for method, operation in item.items()
        if method != "parameters"
    }


def test_openapi_structure_and_resource_coverage(spec: dict[str, Any]) -> None:
    OpenAPI.model_validate(spec)
    assert spec["openapi"] == "3.1.0"
    assert spec["info"]["version"] == "1.0.0"
    assert spec["servers"] == [{"url": "/api/v1"}]
    assert not spec.get("webhooks")
    assert set(operations(spec)) == set(RESOURCES)
    operation_ids = set()
    for (path, method), operation in operations(spec).items():
        assert operation["tags"] == [RESOURCES[path, method]]
        assert operation["operationId"] not in operation_ids
        operation_ids.add(operation["operationId"])

        parameters = [
            resolve_component(spec, p, "parameters")
            for p in spec["paths"][path].get("parameters", []) + operation.get("parameters", [])
        ]
        assert {p["name"] for p in parameters if p["in"] == "path"} == set(
            re.findall(r"\{([^}]+)\}", path)
        )
        query_schemas = {p["name"]: p["schema"] for p in parameters if p["in"] == "query"}
        if operation["operationId"] in {"listAssets", "listModels"}:
            assert query_schemas == {
                "limit": {"$ref": SCHEMA_PREFIX + "LimitV1"},
                "offset": {"$ref": SCHEMA_PREFIX + "OffsetV1"},
            }
        else:
            assert not query_schemas
        for parameter in parameters:
            if parameter["in"] == "path":
                assert parameter["required"] is True
            else:
                assert parameter["in"] == "query"
                assert parameter["name"] in {"limit", "offset"}
            resolve_component(spec, parameter["schema"], "schemas")
        if method == "post":
            request = operation["requestBody"]
            assert request["required"] is True
            resolve_component(spec, request["content"]["application/json"]["schema"], "schemas")
        responses = operation["responses"]
        if operation["operationId"] == "submitEdit":
            assert not any(code.startswith("2") for code in responses)
            for code in ("403", "501"):
                assert responses[code]["content"][PROBLEM_MEDIA]["schema"] == {
                    "$ref": SCHEMA_PREFIX + "ProblemDetailsV1"
                }
        else:
            success = resolve_component(
                spec, responses["202" if method == "post" else "200"], "responses"
            )
            resolve_component(spec, success["content"]["application/json"]["schema"], "schemas")


def test_contract_declares_only_the_edit_guard_implemented(spec: dict[str, Any]) -> None:
    assert spec["x-api-mode"] == "CONTRACT"
    assert spec["x-implementation-status"] == "PLANNED"
    for operation in operations(spec).values():
        expected = "GUARD_IMPLEMENTED" if operation["operationId"] == "submitEdit" else "PLANNED"
        assert operation["x-implementation-status"] == expected


def test_all_operations_share_the_same_scoped_not_found(spec: dict[str, Any]) -> None:
    for operation in operations(spec).values():
        assert operation["responses"]["404"] == {"$ref": "#/components/responses/NotFound"}
        assert operation["responses"]["default"] == {"$ref": "#/components/responses/Problem"}

    responses = spec["components"]["responses"]
    assert responses["NotFound"]["content"] == {
        PROBLEM_MEDIA: {"schema": {"$ref": SCHEMA_PREFIX + "NotFoundProblemV1"}, "example": PROBLEM}
    }
    assert responses["Problem"]["content"] == {
        PROBLEM_MEDIA: {"schema": {"$ref": SCHEMA_PREFIX + "ProblemDetailsV1"}}
    }


def test_all_component_schemas_are_versioned_and_covered(spec: dict[str, Any]) -> None:
    schemas = spec["components"]["schemas"]
    assert set(schemas) == set(SCHEMA_CASES)
    for name, schema in schemas.items():
        assert re.search(r"V[1-9][0-9]*$", name)
        Draft202012Validator.check_schema(schema)
        if schema.get("type") == "object":
            assert schema["additionalProperties"] is False


@pytest.mark.parametrize("name", SCHEMA_CASES)
def test_schema_accepts_valid_and_rejects_invalid_fixtures(spec: dict[str, Any], name: str) -> None:
    valid, invalid = SCHEMA_CASES[name]
    validator = Draft202012Validator(
        {"$ref": SCHEMA_PREFIX + name, "components": spec["components"]},
        format_checker=FormatChecker(),
    )
    validator.validate(valid)
    assert not validator.is_valid(invalid)
    if isinstance(valid, dict):
        assert not validator.is_valid({**valid, "unknown_field": True})
