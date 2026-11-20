"""FOUND-0044: public error taxonomy, safe messages and exception mapping."""

import copy
import dataclasses
import json
import re
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from contexts.processing.domain.error_taxonomy import (
    ERROR_CATALOG,
    EXCEPTION_MAPPING,
    MAPPING_VERSION,
    ErrorCategory,
    PublicError,
    error_code_for,
    new_correlation_id,
    sanitize_details,
    to_public_error,
)

pytestmark = pytest.mark.contract_api

ROOT = Path(__file__).resolve().parents[3]
PUBLIC = ROOT / "contexts/processing/contracts-public"
CONTRACT = "found_0044_definir_taxonomia_de_erros_persistence.json"
CATEGORIES = {
    "VALIDATION",
    "AUTHENTICATION",
    "AUTHORIZATION",
    "POLICY",
    "RESOURCE",
    "GEOSPATIAL",
    "AI_BACKEND",
    "TIMEOUT",
    "CANCELLED",
    "CONFLICT",
    "INTERNAL",
}
CORPUS = [
    "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ0ZW5hbnQtYiJ9.c2lnbmF0dXJlLXNpZw",
    "Bearer abcDEF123456.token-value",
    "AKIAIOSFODNN7EXAMPLE",
    "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
]


def validator() -> Draft202012Validator:
    schema = json.loads((PUBLIC / CONTRACT).read_text())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def example(kind: str) -> dict[str, Any]:
    data: dict[str, Any] = json.loads((PUBLIC / f"examples/{kind}/found-0044.json").read_text())
    return data


def test_examples_projection_and_single_definition() -> None:
    v = validator()
    assert not list(v.iter_errors(example("valid")))
    assert len(list(v.iter_errors(example("invalid")))) >= 5
    assert (PUBLIC / CONTRACT).read_bytes() == (ROOT / "05-contracts" / CONTRACT).read_bytes()
    schema = json.loads((PUBLIC / CONTRACT).read_text())
    assert schema["additionalProperties"] is False
    assert set(schema["$defs"]["category"]["enum"]) == CATEGORIES
    assert schema["properties"]["schema_version"] == {"const": "1.0.0"}


@pytest.mark.parametrize(
    "fn",
    [
        lambda d: d.update(schema_version="2.0.0"),
        lambda d: d["error"].update(category="OTHER"),
        lambda d: d["error"].update(correlation_id="short"),
        lambda d: d["error"].update(retryable="yes"),
        lambda d: d["error"].update(details={"stack": "x"}),
        lambda d: d["error"].update(extra=1),
        lambda d: d["error"].pop("message"),
        lambda d: d["exception_mapping"].update(fallback_error_code="VALIDATION_FAILED"),
        lambda d: d.pop("catalog"),
    ],
)
def test_contract_rejects(fn: Any) -> None:
    data = copy.deepcopy(example("valid"))
    fn(data)
    assert list(validator().iter_errors(data))


def test_catalog_matches_contract_and_errors_md() -> None:
    valid = example("valid")
    assert {c.value for c in ErrorCategory} == CATEGORIES
    assert {d.category.value for d in ERROR_CATALOG.values()} == CATEGORIES
    assert valid["catalog"] == [
        {
            "error_code": d.error_code,
            "category": d.category.value,
            "message": d.message,
            "retryable": d.retryable,
        }
        for d in ERROR_CATALOG.values()
    ]
    assert valid["exception_mapping"]["mapping_version"] == MAPPING_VERSION
    assert {e["exception"]: e["error_code"] for e in valid["exception_mapping"]["entries"]} == (
        dict(EXCEPTION_MAPPING)
    )
    assert set(EXCEPTION_MAPPING.values()) <= set(ERROR_CATALOG)
    text = (ROOT / "05-contracts/ERRORS.md").read_text()
    assert all(f"`{c}`" in text for c in CATEGORIES)


def test_retryability_follows_adr_035() -> None:
    for definition in ERROR_CATALOG.values():
        if definition.category.value in {"CONFLICT", "VALIDATION", "POLICY"}:
            assert definition.retryable is False
    assert {d.error_code for d in ERROR_CATALOG.values() if d.retryable} == {
        "AI_BACKEND_UNAVAILABLE",
        "TIMEOUT_EXCEEDED",
    }
    with pytest.raises(ValueError, match="retryable"):
        PublicError(
            "VALIDATION_FAILED",
            ErrorCategory.VALIDATION,
            "The request is invalid.",
            True,
            "corr-12345678",
        )


@pytest.mark.parametrize(
    ("exc", "code"),
    [
        (ValueError("x"), "VALIDATION_FAILED"),
        (PermissionError("x"), "AUTHORIZATION_DENIED"),
        (KeyError("x"), "RESOURCE_NOT_FOUND"),
        (FileNotFoundError("/etc/passwd"), "RESOURCE_NOT_FOUND"),
        (TimeoutError("x"), "TIMEOUT_EXCEEDED"),
        (ConnectionResetError("10.0.0.7"), "AI_BACKEND_UNAVAILABLE"),
        (RuntimeError("boom"), "INTERNAL_ERROR"),
        (type("CancelledError", (BaseException,), {})("x"), "CANCELLED_BY_REQUEST"),
    ],
)
def test_exception_mapping_and_fallback(exc: BaseException, code: str) -> None:
    assert error_code_for(exc) == code
    assert to_public_error(exc).error_code == code


@pytest.mark.parametrize("secret", CORPUS)
def test_secrets_in_exception_never_leave(secret: str) -> None:
    exc = ValueError(f"failed with Authorization: Bearer {secret} at /srv/app/x.py host 10.1.2.3")
    err = to_public_error(
        exc,
        details={
            "field": f"q={secret}\nINJECTED\x1b[31m",
            "token": secret,
            "Authorization": secret,
            "stack": "Traceback",
            "file": "/srv/app/x.py",
            "internal_ip": "10.1.2.3",
        },
    )
    out = json.dumps(err.to_dict())
    assert secret not in out and "Traceback" not in out and "/srv" not in out
    assert "10.1.2.3" not in out and "\\n" not in out and "\\u001b" not in out
    assert set(err.details) == {"field"}
    assert err.message == ERROR_CATALOG["VALIDATION_FAILED"].message
    assert not list(validator().iter_errors({**example("valid"), "error": err.to_dict()}))


def test_unmapped_exception_is_generic_not_pass_through() -> None:
    err = to_public_error(RuntimeError("db password=hunter2 at tenant-b"))
    assert err.error_code == "INTERNAL_ERROR"
    assert err.message == "An internal error occurred."
    assert "hunter2" not in json.dumps(err.to_dict())


def test_cross_tenant_error_has_no_other_tenant_data() -> None:
    tenant_a, tenant_b = "tenant-aaaa-0001", "tenant-bbbb-0002"
    err_a = to_public_error(PermissionError(f"{tenant_b} denied for {tenant_a}"))
    err_b = to_public_error(PermissionError(f"{tenant_a} denied for {tenant_b}"))
    for err in (err_a, err_b):
        out = json.dumps(err.to_dict())
        assert tenant_a not in out and tenant_b not in out
    assert err_a.correlation_id != err_b.correlation_id
    assert err_a.message == err_b.message


def test_correlation_id_is_server_generated_and_opaque() -> None:
    ids = {new_correlation_id() for _ in range(50)}
    assert len(ids) == 50
    assert all(re.fullmatch(r"corr-[A-Za-z0-9_-]{24}", i) for i in ids)
    assert to_public_error(ValueError("x")).correlation_id.startswith("corr-")
    assert to_public_error(ValueError("x"), correlation_id="req-12345678").correlation_id == (
        "req-12345678"
    )


def test_domain_invariants_and_immutability() -> None:
    err = to_public_error(ValueError("x"), details={"field": "name", "limit": 3})
    assert err.schema_version == "1.0.0" and err.details == {"field": "name", "limit": 3}
    with pytest.raises(dataclasses.FrozenInstanceError):
        err.message = "other"  # type: ignore[misc]
    with pytest.raises(TypeError):
        err.details["field"] = "x"  # type: ignore[index]
    base: dict[str, Any] = err.to_dict()
    cases: list[tuple[dict[str, Any], str]] = [
        ({"category": "OTHER"}, "category"),
        ({"category": ErrorCategory.POLICY}, "match"),
        ({"correlation_id": "bad id!"}, "correlation_id"),
        ({"correlation_id": "short"}, "correlation_id"),
        ({"error_code": "NOPE"}, "unknown"),
        ({"message": "Raw exception text"}, "message"),
        ({"schema_version": "2.0.0"}, "schema_version"),
        ({"details": {"stack": "x"}}, "details"),
        ({"details": {"field": "a\nb"}}, "details"),
    ]
    for change, match in cases:
        kwargs = {**base, "category": ErrorCategory(base["category"]), **change}
        with pytest.raises(ValueError, match=match):
            PublicError(**kwargs)


def test_sanitize_details_allowlist_and_types() -> None:
    assert sanitize_details(None) == {}
    assert sanitize_details({"field": ["x"], "limit": 1.5, "unknown": "x"}) == {}
    assert sanitize_details({"field": "a" * 500})["field"] == "a" * 200
