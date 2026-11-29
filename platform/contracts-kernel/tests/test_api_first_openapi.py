"""FOUND-0051: conformance of the structural OpenAPI 3.1 contract (no business paths)."""

import copy
import json
import re
import unittest
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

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


class ApiFirstOpenApiTest(unittest.TestCase):
    def test_structure_has_no_business_paths(self) -> None:
        spec = load()
        self.assertTrue(spec["openapi"].startswith("3.1"))
        self.assertFalse(spec.get("paths"))
        self.assertFalse(spec.get("webhooks"))
        self.assertTrue(
            not (ROOT / "platform/contracts-kernel/api").exists()
            or {
                (entry.name, entry.is_file(), entry.is_symlink())
                for entry in (ROOT / "platform/contracts-kernel/api").iterdir()
            }
            == {("geo_0207_contratos_http_minimos.yaml", True, False)}
        )

    def test_semver_and_base_path(self) -> None:
        spec = load()
        self.assertTrue(SEMVER.match(spec["info"]["version"]))
        self.assertEqual([s["url"] for s in spec["servers"]], ["/api/v1"])
        self.assertEqual(spec["x-api-first"]["versioning"]["scheme"], "SemVer")

    def test_security_schemes_only_oidc_bearer(self) -> None:
        schemes = load()["components"]["securitySchemes"]
        kinds = {(s["type"], s.get("scheme")) for s in schemes.values()}
        self.assertTrue(kinds <= {("http", "bearer"), ("openIdConnect", None)})
        self.assertEqual(schemes["oidcBearer"]["bearerFormat"], "JWT")
        self.assertEqual(load()["security"], [{"oidcBearer": []}])

    def test_idempotency_and_concurrency_headers(self) -> None:
        components = load()["components"]
        key = components["parameters"]["IdempotencyKey"]
        self.assertEqual(
            (key["name"], key["in"], key["required"]), ("Idempotency-Key", "header", True)
        )
        self.assertEqual(components["parameters"]["IfMatch"]["name"], "If-Match")
        self.assertIn("ETag", components["headers"])
        pattern = components["schemas"]["EntityTag"]["pattern"]
        self.assertTrue(re.match(pattern, '"v1-abc"'))
        self.assertFalse(re.match(pattern, "no-quotes"))

    def test_cursor_pagination_has_no_offset(self) -> None:
        page = load()["components"]["schemas"]["CursorPage"]
        self.assertEqual(set(page["required"]), {"items", "next_cursor"})
        self.assertIs(page["additionalProperties"], False)
        self.assertNotIn("offset", page["properties"])

    def test_valid_problem_example_conforms(self) -> None:
        self.assertEqual(list(problem_validator().iter_errors(VALID_PROBLEM)), [])
        media = load()["components"]["responses"]["Problem"]["content"]
        self.assertEqual(list(media), ["application/problem+json"])

    def test_invalid_problem_examples_are_rejected(self) -> None:
        mutations: list[dict[str, Any]] = [
            {"type": "about:blank"},
            {"type": "urn:geosim:problem:validation"},
            {"status": 200},
            {"correlation_id": "42"},
            {"stack": "Traceback (most recent call last)"},
        ]
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                invalid = {**copy.deepcopy(VALID_PROBLEM), **mutation}
                self.assertTrue(list(problem_validator().iter_errors(invalid)))

    def test_problem_missing_required_is_rejected(self) -> None:
        invalid = copy.deepcopy(VALID_PROBLEM)
        del invalid["correlation_id"]
        self.assertTrue(list(problem_validator().iter_errors(invalid)))

    def test_primitive_schemas(self) -> None:
        cases = [
            ("OpaqueId", "prj_01HXYZ123456", True),
            ("OpaqueId", "12345", False),
            ("Timestamp", "2026-07-15T18:00:00Z", True),
            ("Timestamp", "2026-07-15T18:00:00-03:00", False),
            ("Timestamp", "2026-07-15 18:00:00", False),
            ("Cursor", "eyJrIjoxfQ", True),
            ("Cursor", "1 OR 1=1", False),
        ]
        for schema, value, ok in cases:
            with self.subTest(schema=schema, value=value):
                self.assertIs(list(id_validator(schema).iter_errors(value)) == [], ok)

    def test_no_secret_or_internal_url_and_deferred_items(self) -> None:
        text = CONTRACT.read_text(encoding="utf-8")
        self.assertIsNone(FORBIDDEN.search(text))
        deferred = load()["x-api-first"]["deferred"]
        self.assertEqual(deferred["sdk"], "deferred")
        self.assertEqual(deferred["generator"], "deferred")
        self.assertEqual(deferred["compatibility_checker"], "deferred")

    def test_manifest_registers_contract_with_owner_platform(self) -> None:
        manifest = json.loads(
            (ROOT / "platform/contracts-kernel/contracts-manifest.json").read_text()
        )
        rows = [e for e in manifest["entries"] if e["source"].endswith(CONTRACT.name)]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["owner"], "PLATFORM")
        self.assertEqual(rows[0]["status"], "APPROVED")


if __name__ == "__main__":
    unittest.main()
