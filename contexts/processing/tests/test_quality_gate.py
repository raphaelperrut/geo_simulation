"""FOUND-0043 conformance: Quality Gate binding contract and frozen domain values."""

import copy
import json
from dataclasses import FrozenInstanceError, fields, replace
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, ValidationError  # type: ignore[import-untyped]
from referencing import Registry, Resource

from contexts.processing.domain.quality_gate import (
    Category,
    Evidence,
    Metric,
    MetricName,
    Operator,
    Override,
    QualityGate,
    Threshold,
)

# Geo and AI are CONSUMER surfaces (no CONTRACT surface); both normative selectors collect it.
pytestmark = [pytest.mark.geo, pytest.mark.ai_conformance]
PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
ROOT = PUBLIC.parents[2]
CONTRACT_NAME = "found_0043_materializar_quality_gate_contract.json"
CONTRACT = json.loads((PUBLIC / CONTRACT_NAME).read_text())
SHARED = json.loads((ROOT / "05-contracts" / "schemas" / "quality-gate.schema.json").read_text())
REGISTRY: Any = Registry().with_resource(SHARED["$id"], Resource.from_contents(SHARED))
VALIDATOR = Draft202012Validator(
    CONTRACT, registry=REGISTRY, format_checker=Draft202012Validator.FORMAT_CHECKER
)


def load(rel: str) -> Any:
    return json.loads((PUBLIC / rel).read_text())


def valid() -> dict[str, Any]:
    record: dict[str, Any] = load("examples/valid/found-0043.json")
    return record


def test_contract_reuses_shared_schema_and_projection() -> None:
    Draft202012Validator.check_schema(CONTRACT)
    assert CONTRACT["additionalProperties"] is False
    assert CONTRACT["properties"]["quality_gate"]["allOf"][0] == {"$ref": SHARED["$id"]}
    text = json.dumps(CONTRACT)
    assert '"enum"' not in text  # shared enums are reused by $ref, never redeclared
    assert CONTRACT["properties"]["schema_version"] == {"const": "1.0.0"}
    assert (ROOT / "05-contracts" / CONTRACT_NAME).read_bytes() == (
        PUBLIC / CONTRACT_NAME
    ).read_bytes()
    assert (PUBLIC / "schemas" / "quality-gate.schema.json").read_bytes() == (
        ROOT / "05-contracts" / "schemas" / "quality-gate.schema.json"
    ).read_bytes()


def test_valid_example_covers_three_categories() -> None:
    record = valid()
    VALIDATOR.validate(record)
    gate = QualityGate.from_record(record)
    assert {m.category for m in gate.metrics} == set(Category)
    assert {m.metric for m in gate.metrics} >= {
        MetricName.BLIND_HUMAN_SCORE,
        MetricName.REJECTION_RATE,
    }


def test_invalid_example_exercises_each_failure() -> None:
    invalid = load("examples/invalid/found-0043.json")
    messages = " ".join(e.message for e in VALIDATOR.iter_errors(invalid))
    for needle in (
        "'BUSINESS'",
        "'made_up_metric'",
        "'APPROX'",
        "'yes' is not of type 'boolean'",
        "metric_enum",
    ):
        assert needle in messages
    with pytest.raises(ValueError):
        QualityGate.from_record(invalid)


def test_blind_review_requires_evidence() -> None:
    bad = valid()
    bad["quality_gate"]["evidence_required"] = []
    with pytest.raises(ValidationError):
        VALIDATOR.validate(bad)
    with pytest.raises(ValueError, match="BLIND_REQUIRED"):
        QualityGate.from_record(bad)


def test_category_is_attribute_and_no_hardcoded_threshold() -> None:
    assert [f.name for f in fields(Metric)] == ["metric", "operator", "threshold", "category"]
    with pytest.raises(TypeError):
        Metric(MetricName.ALPHA_LEAKAGE, Operator.LT, category=Category.TECHNICAL)  # type: ignore[call-arg]
    with pytest.raises(ValueError):
        Metric(MetricName.ALPHA_LEAKAGE, Operator.LT, True, Category.TECHNICAL)
    with pytest.raises(ValueError):
        Metric(MetricName.ALPHA_LEAKAGE, Operator.LT, 0.1, "TECHNICAL")  # type: ignore[arg-type]
    assert Threshold(Operator.LTE, 0.5).passes(0.5) and not Threshold(Operator.LT, 0.5).passes(0.5)


def test_enums_match_shared_schema() -> None:
    props = SHARED["properties"]["metrics"]["items"]["properties"]
    assert [e.value for e in MetricName] == props["metric"]["enum"]
    assert [e.value for e in Operator] == props["operator"]["enum"]
    assert [e.value for e in Category] == props["category"]["enum"]


def test_override_bound_to_evidence_and_policy() -> None:
    gate = QualityGate.from_record(valid())
    assert gate.overrides[0].justification_evidence_id in {e.evidence_id for e in gate.evidence}
    ghost = replace(
        gate.overrides[0], justification_evidence_id="01900000-0000-7000-8000-0000000000ff"
    )
    with pytest.raises(ValueError, match="Evidence"):
        replace(gate, overrides=(ghost,))
    with pytest.raises(ValueError, match="role"):
        replace(gate, overrides=(replace(gate.overrides[0], role="intruder"),))
    with pytest.raises(ValueError, match="not allowed"):
        replace(gate, override_allowed=False)
    with pytest.raises(ValueError):
        Override("x", "y", "r", "z", gate.created_at)
    schema_bad = valid()
    schema_bad["overrides"][0]["justification_evidence_id"] = "free text"
    with pytest.raises(ValidationError):
        VALIDATOR.validate(schema_bad)


def test_immutability_tenancy_lineage_and_time() -> None:
    gate = QualityGate.from_record(valid())
    with pytest.raises(FrozenInstanceError):
        gate.name = "x"  # type: ignore[misc]
    assert gate.tenant_id and gate.correlation_id
    for key in ("tenant_id", "lineage", "created_at"):
        missing = copy.deepcopy(valid())
        del missing[key]
        with pytest.raises(ValidationError):
            VALIDATOR.validate(missing)
    with pytest.raises(ValueError, match="timezone"):
        replace(gate, created_at=gate.created_at.replace(tzinfo=None))
    with pytest.raises(ValueError, match="UUIDv7"):
        replace(gate, tenant_id="not-a-uuid")
    with pytest.raises(ValueError):
        Evidence("01900000-0000-7000-8000-0000000000e1", "k", "bad", gate.created_at)
