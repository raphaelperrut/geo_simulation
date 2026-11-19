"""FOUND-0038 conformance: Capability Registry contracts, domain and adapter."""

import copy
import json
from dataclasses import FrozenInstanceError
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, ValidationError  # type: ignore[import-untyped]

from contexts.ai.adapters.capability_registry import (
    CONTRACT_NAME,
    PERSISTENCE_NAME,
    capability_format_checker,
    capability_from_record,
    check_stable_operations,
    load_contract,
    load_registry,
    query_from_record,
    validate_persistence_record,
    validate_registry_record,
)
from contexts.ai.domain.capability_registry import (
    EXCLUSION_REASONS,
    LICENSE_STATUSES,
    MODALITIES,
    PRODUCTION_STATUSES,
    PRODUCTIVE_STATUSES,
    STABLE_OPERATIONS,
    Capability,
    filter_capabilities,
    modalities_within_runtime,
)

pytestmark = pytest.mark.ai_conformance
PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
ROOT = PUBLIC.parents[2]
DOMAIN = load_contract()
PERSISTENCE = load_contract(PERSISTENCE_NAME)
SHARED = json.loads((PUBLIC / "schemas" / "capability-registry.schema.json").read_text())


def collect_enums(node: Any) -> Any:
    if isinstance(node, dict):
        if "enum" in node:
            yield node["enum"]
        for value in node.values():
            yield from collect_enums(value)
    elif isinstance(node, list):
        for value in node:
            yield from collect_enums(value)


def fixtures(kind: str) -> dict[str, Any]:
    data: dict[str, Any] = json.loads((PUBLIC / f"examples/{kind}/found-0038.json").read_text())
    return data


def registry() -> dict[str, Any]:
    return copy.deepcopy(fixtures("valid")["registry"])


def persistence() -> dict[str, Any]:
    return copy.deepcopy(fixtures("valid")["persistence"])


def validator(contract: dict[str, Any]) -> Draft202012Validator:
    return Draft202012Validator(
        contract, registry=load_registry(), format_checker=capability_format_checker()
    )


def test_two_contracts_reuse_shared_schema_without_redeclaring() -> None:
    for contract in (DOMAIN, PERSISTENCE):
        Draft202012Validator.check_schema(contract)
        assert contract["$schema"] == "https://json-schema.org/draft/2020-12/schema"
        assert contract["additionalProperties"] is False
        assert "$defs" not in contract
    ref = SHARED["$id"]
    assert DOMAIN["properties"]["capabilities"]["items"] == {"$ref": ref}
    assert PERSISTENCE["properties"]["capability"]["$ref"] == ref
    assert PERSISTENCE["properties"]["capability"]["properties"] == {
        "schema_version": {"const": "1.1.0"}
    }
    for contract in (DOMAIN, PERSISTENCE):
        # normative enums are owned by the shared schema; only $ref'd, never listed
        enums = list(collect_enums(contract))
        assert not {"APPROVED", "EXPERIMENTAL", "edit.intent.interpret.v1", "TEXT"} & {
            v for e in enums for v in e
        }
    for name in (CONTRACT_NAME, PERSISTENCE_NAME):
        assert (ROOT / "05-contracts" / name).read_bytes() == (PUBLIC / name).read_bytes()


def test_valid_and_invalid_fixtures() -> None:
    validator(DOMAIN).validate(registry())
    validator(PERSISTENCE).validate(persistence())
    validate_registry_record(registry())
    validate_persistence_record(persistence())
    invalid = fixtures("invalid")
    assert len(list(validator(DOMAIN).iter_errors(invalid["registry"]))) >= 3
    assert len(list(validator(PERSISTENCE).iter_errors(invalid["persistence"]))) >= 3
    with pytest.raises(ValidationError):
        validate_registry_record(invalid["registry"])
    with pytest.raises(ValidationError):
        validate_persistence_record(invalid["persistence"])


def test_all_normative_fields_and_enums_published() -> None:
    required = {
        "schema_version",
        "capability_manifest_id",
        "backend_id",
        "model_manifest_id",
        "supported_operations",
        "supported_modalities",
        "supports_mask",
        "supports_scribble",
        "supports_reference_images",
        "maximum_pixels",
        "required_vram_mb",
        "supported_dtypes",
        "license_status",
        "production_status",
        "quality_profile",
        "timeout_profile",
        "published_at",
    }
    assert set(SHARED["required"]) == required
    for capability in registry()["capabilities"]:
        assert required <= set(capability)
    props = SHARED["properties"]
    assert tuple(props["supported_operations"]["items"]["enum"]) == STABLE_OPERATIONS
    assert tuple(props["supported_modalities"]["items"]["enum"]) == MODALITIES
    assert tuple(props["license_status"]["enum"]) == LICENSE_STATUSES
    assert tuple(props["production_status"]["enum"]) == PRODUCTION_STATUSES
    check_stable_operations()
    # filter enums resolve through $ref to the very same shared enums
    query = DOMAIN["properties"]["query"]["properties"]
    assert query["license_status"]["items"]["$ref"].endswith("#/properties/license_status")
    assert query["production_status"]["items"]["$ref"].endswith("#/properties/production_status")


def test_filters_are_first_class_parameters() -> None:
    required = DOMAIN["properties"]["query"]["required"]
    for name in (
        "license_status",
        "production_status",
        "required_vram_mb",
        "maximum_pixels",
        "supported_modalities",
        "tenant_id",
    ):
        assert name in required
    record = registry()
    capabilities = [capability_from_record(c) for c in record["capabilities"]]
    base = query_from_record(record["query"])
    assert filter_capabilities(capabilities, base).selected == ("cap_image_edit_v1",)

    def reasons(**change: Any) -> dict[str, tuple[str, ...]]:
        query = type(base)(**{**base.__dict__, **change})
        return dict(filter_capabilities(capabilities, query).excluded)

    assert "LICENSE_STATUS" in reasons(license_status=("APPROVED",))["cap_image_edit_restricted_v1"]
    assert "cap_image_edit_restricted_v1" not in reasons(
        license_status=("APPROVED", "RESTRICTED"), required_vram_mb=90000
    )
    assert "REQUIRED_VRAM_MB" in reasons(required_vram_mb=1000)["cap_image_edit_v1"]
    assert "MAXIMUM_PIXELS" in reasons(maximum_pixels=10**9)["cap_image_edit_v1"]
    assert (
        "SUPPORTED_MODALITIES"
        in reasons(supported_modalities=("TEXT", "VECTOR"))["cap_image_edit_v1"]
    )
    assert "PRODUCTION_STATUS" in reasons(production_status=("CANARY",))["cap_image_edit_v1"]
    assert set(EXCLUSION_REASONS) == set(
        DOMAIN["properties"]["selection"]["properties"]["excluded"]["items"]["properties"][
            "reasons"
        ]["items"]["enum"]
    )


def test_tenant_allowlist_filter() -> None:
    record = registry()
    record["capabilities"][1]["tenant_allowlist"] = ["tenant_other_001"]
    capabilities = [capability_from_record(c) for c in record["capabilities"]]
    result = filter_capabilities(capabilities, query_from_record(record["query"]))
    assert "TENANT_ALLOWLIST" in dict(result.excluded)["cap_image_edit_v1"]
    record["query"]["tenant_id"] = "tenant_other_001"
    result = filter_capabilities(capabilities, query_from_record(record["query"]))
    assert "TENANT_ALLOWLIST" not in dict(result.excluded).get("cap_image_edit_v1", ())


def test_experimental_publishable_but_not_productive() -> None:
    record = registry()
    planner = capability_from_record(record["capabilities"][0])
    assert planner.production_status == "EXPERIMENTAL"
    validate_registry_record(record)  # publication is not blocked
    assert planner.production_status not in PRODUCTIVE_STATUSES
    query = query_from_record(record["query"] | {"operation": "prompt.plan.generate.v1"})
    excluded = dict(filter_capabilities([planner], query).excluded)
    assert "PRODUCTION_STATUS" in excluded[planner.capability_manifest_id]
    assert "kimi" not in json.dumps(record).lower()


def test_modalities_published_subset_of_runtime() -> None:
    record = registry()
    planner = capability_from_record(record["capabilities"][0])
    assert set(planner.supported_modalities) == {"TEXT", "STRUCTURED_CONTEXT"}
    assert modalities_within_runtime(planner, record["runtime_modalities"])
    record["runtime_modalities"] = ["TEXT"]
    with pytest.raises(ValueError, match="runtime"):
        validate_registry_record(record)
    assert not modalities_within_runtime(planner, ["TEXT"])


def test_stable_ids_are_operations_not_models() -> None:
    assert STABLE_OPERATIONS == (
        "edit.intent.interpret.v1",
        "edit.plan.generate.v1",
        "mask.plan.generate.v1",
        "prompt.plan.generate.v1",
        "mask.segment.v1",
        "image.edit.v1",
    )
    record = registry()
    for capability in record["capabilities"]:
        assert set(capability["supported_operations"]) <= set(STABLE_OPERATIONS)
    duplicated = registry()
    duplicated["capabilities"].append(copy.deepcopy(duplicated["capabilities"][0]))
    with pytest.raises(ValueError, match="unique"):
        validate_registry_record(duplicated)


def test_selection_must_match_filter_outcome() -> None:
    tampered = registry()
    tampered["selection"]["selected_capability_manifest_ids"] = ["cap_image_edit_restricted_v1"]
    with pytest.raises(ValueError, match="selection"):
        validate_registry_record(tampered)
    wrong_reason = registry()
    wrong_reason["selection"]["excluded"][0]["reasons"] = ["TENANT_ALLOWLIST"]
    with pytest.raises(ValueError, match="excluded"):
        validate_registry_record(wrong_reason)


def test_persistence_binding_and_outbox_metadata_only() -> None:
    record = persistence()
    assert record["artifact"]["artifact_type"] == "CAPABILITY_REGISTRY"
    assert PERSISTENCE["properties"]["capability"]["properties"]["schema_version"] == {
        "const": "1.1.0"
    }
    tampered = copy.deepcopy(record)
    tampered["outbox"]["backend_id"] = "backend_other_0001"
    with pytest.raises(ValueError, match="outbox"):
        validate_persistence_record(tampered)
    leaky = copy.deepcopy(record)
    leaky["outbox"]["prompt"] = "secret"
    with pytest.raises(ValidationError):
        validate_persistence_record(leaky)
    old = copy.deepcopy(record)
    old["capability"]["schema_version"] = "1.0.0"
    with pytest.raises(ValidationError):
        validate_persistence_record(old)


def test_domain_values_are_frozen_and_model_agnostic() -> None:
    capability = capability_from_record(registry()["capabilities"][1])
    with pytest.raises(FrozenInstanceError):
        capability.backend_id = "other"  # type: ignore[misc]
    with pytest.raises(ValueError):
        Capability(**{**capability.__dict__, "license_status": "OPEN"})
    root = Path(__file__).resolve().parents[1]
    for rel in ("domain/capability_registry.py", "adapters/capability_registry.py"):
        text = (root / rel).read_text().lower()
        assert not any(name in text for name in ("qwen", "kimi", "openai", "anthropic"))
