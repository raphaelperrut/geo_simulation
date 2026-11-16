"""FOUND-0024: retention policy, GC safety rules, tombstones and contract."""

import copy
import json
from dataclasses import FrozenInstanceError, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

from contexts.storage.domain.artifact import Artifact, RetentionState
from contexts.storage.domain.retention import (
    GC_EXEMPT_CLASSES,
    GcCandidate,
    GcRefusedError,
    Provenance,
    ReferenceProof,
    RetentionPolicy,
    Tombstone,
    collect,
    plan_gc,
)

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
NOW = datetime(2026, 11, 16, tzinfo=UTC)
PROV = Provenance("owner_demo_001", "storage.retention", NOW)
CLEAN = ReferenceProof(0, 0, 0, NOW)


def uid(n: int) -> UUID:
    return UUID(f"0192f3a0-0000-7000-8000-{n:012x}")


def artifact(cls: str = "ephemeral") -> Artifact:
    return Artifact(
        uid(4),
        uid(1),
        uid(2),
        uid(3),
        "owner_demo_001",
        "COG",
        "image/tiff",
        "s3://tenant-demo/a/4",
        10,
        "a" * 64,
        "b" * 64,
        "INTERNAL",
        RetentionState(cls, "DELETION_PENDING"),
        NOW,
        NOW,
    )


def policy(cls: str = "ephemeral", hold: bool = False, ttl: int | None = 3600) -> RetentionPolicy:
    return RetentionPolicy(uid(10), 1, uid(1), cls, "AVAILABLE", hold, ttl, 86400, NOW, PROV)


def validator() -> Draft202012Validator:
    reg: Registry = Registry()
    for f in (
        "schemas/artifact.schema.json",
        "found_0023_modelar_artifact_e_lineage_persistence.json",
    ):
        doc = json.loads((PUBLIC / f).read_text())
        reg = reg.with_resource(doc["$id"], Resource.from_contents(doc))
    schema = json.loads(
        (
            PUBLIC / "found_0024_definir_politica_de_retencao_e_garbage_collection_persistence.json"
        ).read_text()
    )
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, registry=reg, format_checker=FormatChecker())


def valid() -> dict[str, Any]:
    data: dict[str, Any] = json.loads((PUBLIC / "examples/valid/found-0024.json").read_text())
    return data


def test_examples_and_extension_of_found_0023() -> None:
    v = validator()
    assert not list(v.iter_errors(valid()))
    invalid = json.loads((PUBLIC / "examples/invalid/found-0024.json").read_text())
    assert len(list(v.iter_errors(invalid))) >= 6
    raw = (
        PUBLIC / "found_0024_definir_politica_de_retencao_e_garbage_collection_persistence.json"
    ).read_text()
    assert "found-0023-artifact-lineage.schema.json" in raw
    assert '"retention_class": {\n          "enum"' not in raw  # reused, not redefined
    assert {p["retention_class"] for p in valid()["policies"]} == {
        "ephemeral",
        "project",
        "audit",
        "legal_hold",
        "benchmark",
        "model_cache",
    }


def mutate(fn: Any) -> dict[str, Any]:
    d = copy.deepcopy(valid())
    fn(d)
    return d


@pytest.mark.parametrize(
    "fn",
    [
        lambda d: d["policies"][3].update(ttl_seconds=60),  # legal_hold x TTL
        lambda d: d["policies"][1].update(legal_hold=True),  # hold without exemption
        lambda d: d["policies"][2].update(ttl_seconds=60),  # audit exempt
        lambda d: d["policies"][0].update(retention_class="forever"),
        lambda d: d["gc_candidates"][0]["reference_proof"].update(artifact_references=1),
        lambda d: d["gc_candidates"][0]["reference_proof"].update(lineage_dependents=1),
        lambda d: d["gc_candidates"][0]["reference_proof"].update(backup_references=1),
        lambda d: d["gc_candidates"][0].update(retention_class="audit"),
        lambda d: d["gc_candidates"][0].update(legal_hold=True),
        lambda d: d["gc_candidates"][0].pop("eligible_at"),
        lambda d: d["tombstones"][0].pop("reason"),
        lambda d: d["tombstones"][0].pop("deleted_at"),
        lambda d: d["tombstones"][0].pop("audit_reference"),
        lambda d: d["tombstones"][0].update(sha256="x"),
        lambda d: d["tombstones"][0].update(reason="  "),
        lambda d: d["policies"][0].update(ttl_seconds=0),
        lambda d: d["tenancy"].update(tenant_id="not-a-uuid"),
        lambda d: d.update(extra=1),
    ],
)
def test_contract_rejects(fn: Any) -> None:
    assert list(validator().iter_errors(mutate(fn)))


def test_referenced_vs_orphan_candidate() -> None:
    plan = plan_gc(policy(), artifact(), CLEAN, NOW, PROV)
    assert plan.eligible_at == NOW + timedelta(seconds=86400)
    for proof in (
        ReferenceProof(1, 0, 0, NOW),
        ReferenceProof(0, 1, 0, NOW),
        ReferenceProof(0, 0, 1, NOW),
    ):
        with pytest.raises(GcRefusedError):
            plan_gc(policy(), artifact(), proof, NOW, PROV)


@pytest.mark.parametrize("cls", sorted(GC_EXEMPT_CLASSES))
def test_exempt_classes_never_collected(cls: str) -> None:
    with pytest.raises(GcRefusedError):
        plan_gc(policy(cls, hold=cls == "legal_hold", ttl=None), artifact(cls), CLEAN, NOW, PROV)


def test_legal_hold_prevails_over_ttl() -> None:
    with pytest.raises(ValueError):
        policy("project", hold=True, ttl=60)
    with pytest.raises(GcRefusedError):
        plan_gc(policy("project", hold=True, ttl=None), artifact("project"), CLEAN, NOW, PROV)
    with pytest.raises(ValueError):
        policy("legal_hold", hold=False, ttl=None)


def test_policy_validation_key_and_tenant() -> None:
    p = policy()
    assert p.key == ("ephemeral", "AVAILABLE", uid(1), False)
    with pytest.raises(FrozenInstanceError):
        p.ttl_seconds = 1  # type: ignore[misc]
    for change in (
        {"retention_class": "forever"},
        {"publication_state": "X"},
        {"policy_version": 0},
        {"safety_window_seconds": 0},
        {"ttl_seconds": 0},
        {"tenant_id": UUID(int=1)},
    ):
        with pytest.raises(ValueError):
            replace(p, **change)  # type: ignore[arg-type]
    with pytest.raises(GcRefusedError):
        plan_gc(replace(p, tenant_id=uid(9)), artifact(), CLEAN, NOW, PROV)


def test_collect_requires_safety_window_and_leaves_tombstone() -> None:
    art = artifact()
    cand = plan_gc(policy(), art, CLEAN, NOW, PROV)
    with pytest.raises(GcRefusedError):
        collect(cand, art, "ttl_expired", NOW, "audit_entry_001", PROV)
    tomb = collect(cand, art, "ttl_expired", cand.eligible_at, "audit_entry_001", PROV)
    assert (tomb.sha256, tomb.metadata_hash) == (art.sha256, art.metadata_hash)
    assert (
        tomb.reason
        and tomb.deleted_at
        and tomb.audit_reference
        and tomb.created_at == art.created_at
    )
    with pytest.raises(GcRefusedError):
        collect(replace(cand, legal_hold=True), art, "r", cand.eligible_at, "audit_entry_001", PROV)
    with pytest.raises(GcRefusedError):
        collect(
            replace(cand, proof=ReferenceProof(1, 0, 0, NOW)), art, "r", cand.eligible_at, "a", PROV
        )


def test_tombstone_and_candidate_validation() -> None:
    cand = plan_gc(policy(), artifact(), CLEAN, NOW, PROV)
    tomb = collect(cand, artifact(), "ttl", cand.eligible_at, "audit_entry_001", PROV)
    for change in (
        {"reason": " "},
        {"audit_reference": ""},
        {"sha256": "x"},
        {"deleted_at": NOW - timedelta(days=1)},
        {"deleted_at": datetime(2027, 1, 1)},
    ):
        with pytest.raises(ValueError):
            replace(tomb, **change)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        replace(cand, eligible_at=cand.safety_window_started_at)
    with pytest.raises(ValueError):
        GcCandidate(uid(4), uid(1), "forever", False, CLEAN, NOW, NOW + timedelta(days=1), PROV)
    assert isinstance(tomb, Tombstone)


def test_tombstone_domain_matches_contract_lengths() -> None:
    cand = plan_gc(policy(), artifact(), CLEAN, NOW, PROV)
    tomb = collect(cand, artifact(), "ttl", cand.eligible_at, "audit_entry_001", PROV)
    for change in ({"reason": "ab"}, {"audit_reference": "x"}, {"audit_reference": "_bad_ref_1"}):
        with pytest.raises(ValueError):
            replace(tomb, **change)  # type: ignore[arg-type]
