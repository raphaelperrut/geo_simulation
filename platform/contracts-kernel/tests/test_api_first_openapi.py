"""FOUND-0051: conformance of the structural OpenAPI 3.1 contract (no business paths)."""

import copy
import json
import re
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, FormatChecker

pytestmark = pytest.mark.contract_api

ROOT = Path(__file__).resolve().parents[3]
PUBLIC = ROOT / "platform/contracts-kernel/contracts-public"
CONTRACT = PUBLIC / "found_0051_definir_api_first_e_geracao_de_clientes.openapi.json"
SEMVER = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
FORBIDDEN = re.compile(
    r"(apiKey|\"basic\"|password|secret|BEGIN [A-Z ]*PRIVATE|localhost|127\.0\.0\.1|"
    r"\.internal|s3://|amqp://|postgres(ql)?://|Traceback)",
    re.IGNORECASE,
)


def load() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(CONTRACT.read_text(encoding="utf-8"))
    return data


def problem_validator() -> Draft202012Validator:
    spec = load()
    schema = {"$ref": "#/components/schemas/ProblemDetails", "components": spec["components"]}
    return Draft202012Validator(schema, format_checker=FormatChecker())


def id_validator(name: str) -> Draft202012Validator:
    spec = load()
    schema = {"$ref": f"#/components/schemas/{name}", "components": spec["components"]}
    return Draft202012Validator(schema, format_checker=FormatChecker())


VALID_PROBLEM = load()["components"]["examples"]["ProblemValidation"]["value"]


def test_structure_has_no_business_paths() -> None:
    spec = load()
    assert spec["openapi"].startswith("3.1")
    assert not spec.get("paths")
    assert not spec.get("webhooks")
    assert not (ROOT / "platform/contracts-kernel/api").exists()


def test_semver_and_base_path() -> None:
    spec = load()
    assert SEMVER.match(spec["info"]["version"])
    assert [s["url"] for s in spec["servers"]] == ["/api/v1"]
    assert spec["x-api-first"]["versioning"]["scheme"] == "SemVer"


def test_security_schemes_only_oidc_bearer() -> None:
    schemes = load()["components"]["securitySchemes"]
    kinds = {(s["type"], s.get("scheme")) for s in schemes.values()}
    assert kinds <= {("http", "bearer"), ("openIdConnect", None)}
    assert schemes["oidcBearer"]["bearerFormat"] == "JWT"
    assert load()["security"] == [{"oidcBearer": []}]


def test_idempotency_and_concurrency_headers() -> None:
    components = load()["components"]
    key = components["parameters"]["IdempotencyKey"]
    assert (key["name"], key["in"], key["required"]) == ("Idempotency-Key", "header", True)
    assert components["parameters"]["IfMatch"]["name"] == "If-Match"
    assert "ETag" in components["headers"]
    pattern = components["schemas"]["EntityTag"]["pattern"]
    assert re.match(pattern, '"v1-abc"') and not re.match(pattern, "no-quotes")


def test_cursor_pagination_has_no_offset() -> None:
    page = load()["components"]["schemas"]["CursorPage"]
    assert set(page["required"]) == {"items", "next_cursor"}
    assert page["additionalProperties"] is False
    assert "offset" not in page["properties"]


def test_valid_problem_example_conforms() -> None:
    assert list(problem_validator().iter_errors(VALID_PROBLEM)) == []
    media = load()["components"]["responses"]["Problem"]["content"]
    assert list(media) == ["application/problem+json"]


@pytest.mark.parametrize(
    "mutation",
    [
        {"type": "about:blank"},
        {"type": "urn:geosim:problem:validation"},
        {"status": 200},
        {"correlation_id": "42"},
        {"stack": "Traceback (most recent call last)"},
    ],
)
def test_invalid_problem_examples_are_rejected(mutation: dict[str, Any]) -> None:
    invalid = {**copy.deepcopy(VALID_PROBLEM), **mutation}
    assert list(problem_validator().iter_errors(invalid))


def test_problem_missing_required_is_rejected() -> None:
    invalid = copy.deepcopy(VALID_PROBLEM)
    del invalid["correlation_id"]
    assert list(problem_validator().iter_errors(invalid))


@pytest.mark.parametrize(
    ("schema", "value", "ok"),
    [
        ("OpaqueId", "prj_01HXYZ123456", True),
        ("OpaqueId", "12345", False),
        ("Timestamp", "2026-07-15T18:00:00Z", True),
        ("Timestamp", "2026-07-15T18:00:00-03:00", False),
        ("Timestamp", "2026-07-15 18:00:00", False),
        ("Cursor", "eyJrIjoxfQ", True),
        ("Cursor", "1 OR 1=1", False),
    ],
)
def test_primitive_schemas(schema: str, value: str, ok: bool) -> None:
    assert (list(id_validator(schema).iter_errors(value)) == []) is ok


def test_no_secret_or_internal_url_and_deferred_items() -> None:
    text = CONTRACT.read_text(encoding="utf-8")
    assert not FORBIDDEN.search(text)
    deferred = load()["x-api-first"]["deferred"]
    assert (
        deferred["sdk"] == deferred["generator"] == deferred["compatibility_checker"] == "deferred"
    )


def test_manifest_registers_contract_with_owner_platform() -> None:
    manifest = json.loads((ROOT / "platform/contracts-kernel/contracts-manifest.json").read_text())
    rows = [e for e in manifest["entries"] if e["source"].endswith(CONTRACT.name)]
    assert len(rows) == 1
    assert rows[0]["owner"] == "PLATFORM"
    assert rows[0]["status"] == "APPROVED"
