"""FOUND-0023: Artifact immutability, hashes, URI control, DAG lineage and contract."""

import json
from dataclasses import FrozenInstanceError, replace
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID

import pytest
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

from contexts.storage.domain.artifact import (
    RELATION_TYPES,
    Artifact,
    ArtifactLineage,
    ArtifactRelation,
    LineageCycleError,
    RetentionState,
    supersede,
)

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
NOW = datetime(2026, 11, 16, tzinfo=UTC)
SHA = "a" * 64


def uid(n: int) -> UUID:
    return UUID(f"0192f3a0-0000-7000-8000-{n:012x}")


def artifact(n: int = 4) -> Artifact:
    return Artifact(
        artifact_id=uid(n),
        tenant_id=uid(1),
        organization_id=uid(2),
        project_id=uid(3),
        owner="owner_demo_001",
        artifact_type="COG",
        media_type="image/tiff",
        storage_uri=f"s3://tenant-demo/artifacts/{n}",
        size_bytes=10,
        sha256=SHA,
        metadata_hash="b" * 64,
        classification="INTERNAL",
        retention_state=RetentionState("project", "AVAILABLE"),
        created_at=NOW,
        updated_at=NOW,
    )


def rel(a: int, b: int, kind: str = "DERIVED_FROM") -> ArtifactRelation:
    return ArtifactRelation(uid(a), uid(b), kind, uid(1), NOW)


def validator() -> Draft202012Validator:
    shared = json.loads((PUBLIC / "schemas/artifact.schema.json").read_text())
    schema = json.loads(
        (PUBLIC / "found_0023_modelar_artifact_e_lineage_persistence.json").read_text()
    )
    registry: Registry = Registry().with_resource(shared["$id"], Resource.from_contents(shared))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, registry=registry, format_checker=FormatChecker())


def test_contract_examples_and_shared_schema_reused() -> None:
    v = validator()
    valid = json.loads((PUBLIC / "examples/valid/found-0023.json").read_text())
    invalid = json.loads((PUBLIC / "examples/invalid/found-0023.json").read_text())
    assert not list(v.iter_errors(valid))
    assert len(list(v.iter_errors(invalid))) >= 6
    assert list(v.iter_errors({**valid, "extra": 1}))
    schema = (PUBLIC / "found_0023_modelar_artifact_e_lineage_persistence.json").read_text()
    assert '"$ref": "https://schemas.geosaas.local/v2.1/artifact.schema.json"' in schema
    assert "integrity" not in json.loads(schema)["properties"]  # not redefined
    assert {r["relation"] for r in valid["relations"]} <= RELATION_TYPES


def test_contract_rejects_non_uuid7_tenancy_and_bad_hash() -> None:
    v = validator()
    valid = json.loads((PUBLIC / "examples/valid/found-0023.json").read_text())
    bad_tenant = {
        **valid,
        "tenancy": {**valid["tenancy"], "tenant_id": str(uid(1)).replace("-7", "-4", 1)},
    }
    assert list(v.iter_errors(bad_tenant))
    bad_hash = json.loads(json.dumps(valid))
    bad_hash["artifact"]["integrity"]["metadata_hash"] = "short"
    assert list(v.iter_errors(bad_hash))


def test_artifact_is_immutable() -> None:
    art = artifact()
    with pytest.raises(FrozenInstanceError):
        art.sha256 = "c" * 64  # type: ignore[misc]
    assert not [m for m in dir(art) if m.startswith(("set_", "update_", "mutate"))]


@pytest.mark.parametrize(
    "change",
    [
        {"artifact_id": UUID("00000000-0000-4000-8000-000000000001")},
        {"sha256": "XYZ"},
        {"metadata_hash": "A" * 64},
        {"size_bytes": -1},
        {"storage_uri": "http://example.com/x"},
        {"media_type": " "},
        {"owner": ""},
        {"classification": "SECRET"},
        {"artifact_type": "OTHER"},
        {"updated_at": datetime(2026, 1, 1, tzinfo=UTC)},
        {"created_at": datetime(2026, 11, 16)},
    ],
)
def test_artifact_rejects_invalid(change: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        replace(artifact(), **change)  # type: ignore[arg-type]


def test_retention_state_minimal_validation() -> None:
    with pytest.raises(ValueError):
        RetentionState("forever", "AVAILABLE")
    with pytest.raises(ValueError):
        RetentionState("project", "GONE")


def test_lineage_dag_accepts_diamond_and_rejects_cycles() -> None:
    lineage = ArtifactLineage((rel(4, 5), rel(4, 6), rel(5, 7), rel(6, 7)))
    assert lineage.ancestors(uid(4)) == {uid(5), uid(6), uid(7)}
    with pytest.raises(LineageCycleError):
        lineage.add(rel(7, 4))
    with pytest.raises(LineageCycleError):
        ArtifactLineage((rel(4, 5), rel(5, 6), rel(6, 4)))
    with pytest.raises(LineageCycleError):
        lineage.add(rel(4, 4))


def test_relation_validation_and_tenant_scope() -> None:
    with pytest.raises(ValueError):
        rel(4, 5, "MUTATES")
    other = ArtifactRelation(uid(8), uid(9), "DERIVED_FROM", uid(2), NOW)
    with pytest.raises(ValueError):
        ArtifactLineage((rel(4, 5),)).add(other)


def test_supersede_creates_new_artifact_relation_and_keeps_old() -> None:
    old, new = artifact(4), artifact(5)
    relation, lineage = supersede(old, new, NOW)
    assert (relation.source_artifact_id, relation.target_artifact_id) == (uid(5), uid(4))
    assert relation.relation == "SUPERSEDES" and lineage.relations == (relation,)
    assert old == artifact(4)
    with pytest.raises(ValueError):
        supersede(old, replace(new, tenant_id=uid(9)), NOW)
