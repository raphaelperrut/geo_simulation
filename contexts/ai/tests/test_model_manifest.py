"""FOUND-0041 conformance: Model Manifest contract, domain and adapter."""

import copy
import json
from dataclasses import FrozenInstanceError
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, ValidationError  # type: ignore[import-untyped]

from contexts.ai.adapters.ai_backend import backend_format_checker
from contexts.ai.adapters.model_manifest import (
    CONTRACT_NAME,
    load_contract,
    load_registry,
    validate_model_manifest_record,
    view_from_record,
)
from contexts.ai.domain.model_manifest import ModelManifestView, is_execution_allowed

pytestmark = pytest.mark.ai_conformance
PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
CONTRACT = load_contract()
MANIFEST_ID = "https://schemas.geosaas.local/v2/model-manifest.schema.json"
HASH = "a" * 64


def load(rel: str) -> Any:
    return json.loads((PUBLIC / rel).read_text())


def fixture() -> dict[str, Any]:
    record: dict[str, Any] = load("examples/valid/found-0041.json")
    return record


def verified() -> dict[str, Any]:
    record = fixture()
    m = record["manifest"]
    m["checkpoint_hash"] = HASH
    m["checkpoint_hash_attestation"] = "VERIFIED"
    m["benchmark"]["status"] = "PROJECT_VERIFIED"
    m["benchmark"]["promotion_eligible"] = True
    m["capability_maturity"] = "CANARY"
    m["execution_eligible"] = True
    return record


def test_contract_schema_reuse_and_examples() -> None:
    Draft202012Validator.check_schema(CONTRACT)
    validator = Draft202012Validator(
        CONTRACT, registry=load_registry(), format_checker=backend_format_checker()
    )
    validator.validate(fixture())
    invalid = load("examples/invalid/found-0041.json")
    assert len(list(validator.iter_errors(invalid))) >= 3
    with pytest.raises(ValidationError):
        validate_model_manifest_record(invalid)
    assert CONTRACT["additionalProperties"] is False
    assert CONTRACT["properties"]["manifest"] == {"$ref": MANIFEST_ID}
    text = json.dumps(CONTRACT)
    assert '"allOf"' not in text and '"enum"' not in text and '"checkpoint_hash"' not in text
    assert (PUBLIC.parents[2] / "05-contracts" / CONTRACT_NAME).read_bytes() == (
        PUBLIC / CONTRACT_NAME
    ).read_bytes()


def test_valid_record_and_frozen_domain() -> None:
    validate_model_manifest_record(fixture())
    view = view_from_record(fixture())
    assert not is_execution_allowed(view)
    with pytest.raises(FrozenInstanceError):
        view.revision = "x"  # type: ignore[misc]


def test_moving_tags_are_forbidden() -> None:
    for tag in ("latest", "main", "master"):
        record = fixture()
        record["manifest"]["revision"] = tag
        with pytest.raises(ValidationError):
            validate_model_manifest_record(record)
    view = view_from_record(fixture())
    with pytest.raises(ValueError, match="moving tag"):
        ModelManifestView(
            "p", "model_x_0001", "latest", None, "UNVERIFIED", "r", "EXPERIMENTAL",
            "NOT_EXECUTED", False, False,
        )  # fmt: skip
    assert view.revision not in ("latest", "main", "master")


def test_verified_requires_factual_hash() -> None:
    record = fixture()
    record["manifest"]["checkpoint_hash_attestation"] = "VERIFIED"
    with pytest.raises(ValidationError):
        validate_model_manifest_record(record)
    with pytest.raises(ValueError, match="VERIFIED"):
        ModelManifestView(
            "p", "model_x_0001", "r1", None, "VERIFIED", "r", "EXPERIMENTAL",
            "NOT_EXECUTED", False, False,
        )  # fmt: skip


def test_unverified_requires_null_hash_and_ineligible() -> None:
    record = fixture()
    record["manifest"]["checkpoint_hash"] = HASH
    with pytest.raises(ValidationError):
        validate_model_manifest_record(record)
    eligible = fixture()
    eligible["manifest"]["execution_eligible"] = True
    with pytest.raises(ValidationError):
        validate_model_manifest_record(eligible)
    claimed = fixture()
    claimed["manifest"]["benchmark"]["status"] = "PROJECT_VERIFIED"
    with pytest.raises(ValidationError):
        validate_model_manifest_record(claimed)


def test_execution_eligibility_is_cumulative_and_fail_closed() -> None:
    validate_model_manifest_record(verified())
    assert is_execution_allowed(view_from_record(verified()))
    mutations: tuple[tuple[str, str, Any], ...] = (
        ("", "checkpoint_hash_attestation", "UNVERIFIED"),
        ("benchmark", "status", "UPSTREAM_MEASUREMENTS_ONLY"),
        ("benchmark", "promotion_eligible", False),
    )
    for section, key, value in mutations:
        bad = verified()
        (bad["manifest"][section] if section else bad["manifest"])[key] = value
        with pytest.raises(ValidationError):
            validate_model_manifest_record(bad)


def test_experimental_until_project_benchmark() -> None:
    record = fixture()
    assert record["manifest"]["capability_maturity"] == "EXPERIMENTAL"
    assert record["manifest"]["status"] == "EXPERIMENTAL"
    promoted = fixture()
    promoted["manifest"]["capability_maturity"] = "CANARY"
    with pytest.raises(ValidationError):
        validate_model_manifest_record(promoted)
    short = fixture()
    short["manifest"]["benchmark"]["required_dimensions"] = ["latency"] * 1
    with pytest.raises(ValidationError):
        validate_model_manifest_record(short)
    dims = copy.deepcopy(fixture()["manifest"]["benchmark"]["required_dimensions"])
    assert set(dims) == {
        "latency", "throughput", "ram", "storage", "cold_start", "operational_cost",
    }  # fmt: skip


def test_upstream_multimodal_distinct_from_textual_runtime() -> None:
    m = fixture()["manifest"]
    assert "IMAGE" in m["upstream_model"]["official_modalities"]
    assert "IMAGE" not in m["runtime_engine"]["input_modalities"]
    assert m["runtime_engine"]["local"] is True
    assert m["fallback_policy"]["silent"] is False
    silent = fixture()
    silent["manifest"]["fallback_policy"]["silent"] = True
    with pytest.raises(ValidationError):
        validate_model_manifest_record(silent)


def test_pinning_flags_and_tenant_free_manifest() -> None:
    for flag, value in (("moving_tags_forbidden", False), ("mutable_after_publication", True)):
        bad = fixture()
        bad["pinning"][flag] = value
        with pytest.raises(ValidationError):
            validate_model_manifest_record(bad)
    root = Path(__file__).resolve().parents[1]
    for rel in ("domain/model_manifest.py", "adapters/model_manifest.py"):
        text = (root / rel).read_text().lower()
        assert not any(name in text for name in ("qwen", "kimi", "openai", "anthropic"))
