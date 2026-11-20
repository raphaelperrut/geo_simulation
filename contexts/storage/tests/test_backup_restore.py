"""FOUND-0050: backup/restore/consistency contract conformance and domain rules."""

import copy
import json
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

from contexts.storage.domain.backup import (
    BackupSet,
    CoverageItem,
    RestorePoint,
    RestoreRefusedError,
    Verification,
    plan_restore,
)

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
CONTRACT = PUBLIC / "found_0050_definir_backup_restore_e_consistencia_persistence.json"
NOW = datetime(2026, 11, 16, tzinfo=UTC)


def uid(n: int) -> UUID:
    return UUID(f"0192f3a0-0000-7000-8000-{n:012x}")


def validator() -> Draft202012Validator:
    reg: Registry = Registry()
    doc = json.loads(
        (PUBLIC / "found_0023_modelar_artifact_e_lineage_persistence.json").read_text()
    )
    reg = reg.with_resource(doc["$id"], Resource.from_contents(doc))
    schema = json.loads(CONTRACT.read_text())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, registry=reg, format_checker=FormatChecker())


def valid() -> dict[str, Any]:
    data: dict[str, Any] = json.loads((PUBLIC / "examples/valid/found-0050.json").read_text())
    return data


def mutate(fn: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
    data = copy.deepcopy(valid())
    fn(data)
    return data


def full_backup(status: str = "COMPLETE") -> BackupSet:
    items = tuple(
        CoverageItem(k, f"s3://tenant-demo/backup/{k}", "a" * 64, 1)
        for k in ("database", "objects", "configs", "manifests")
    )
    return BackupSet(uid(0x20), uid(1), NOW, NOW, items, status)


@pytest.mark.integration_database
def test_examples_and_contract_schema() -> None:
    v = validator()
    assert list(v.iter_errors(valid())) == []
    invalid = json.loads((PUBLIC / "examples/invalid/found-0050.json").read_text())
    assert list(v.iter_errors(invalid))


def _drop_plane(d: dict[str, Any]) -> None:
    d["backup_sets"][0]["coverage"].pop()


def _restored_unverified(d: dict[str, Any]) -> None:
    d["restore_points"][0]["verification"]["objects_verified"] = False


def _restored_without_time(d: dict[str, Any]) -> None:
    del d["restore_points"][0]["restored_at"]


def _mutable(d: dict[str, Any]) -> None:
    d["backup_sets"][0]["immutable"] = False


def _bad_tenant(d: dict[str, Any]) -> None:
    d["backup_sets"][0]["tenant_id"] = "not-a-uuid"


def _extra(d: dict[str, Any]) -> None:
    d["backup_sets"][0]["coverage"][0]["extra"] = 1


@pytest.mark.integration_database
@pytest.mark.parametrize(
    "fn",
    [
        _drop_plane,
        _restored_unverified,
        _restored_without_time,
        _mutable,
        _bad_tenant,
        _extra,
    ],
)
def test_contract_rejects(fn: Callable[[dict[str, Any]], None]) -> None:
    assert list(validator().iter_errors(mutate(fn)))


def test_complete_backup_requires_all_planes() -> None:
    assert full_backup().status == "COMPLETE"
    partial = full_backup().coverage[:3]
    with pytest.raises(ValueError, match="must cover"):
        BackupSet(uid(0x20), uid(1), NOW, NOW, partial)
    assert BackupSet(uid(0x20), uid(1), NOW, NOW, partial, "FAILED").status == "FAILED"


def test_backup_validation() -> None:
    with pytest.raises(ValueError, match="sha256"):
        CoverageItem("database", "s3://x/y", "zz", 1)
    with pytest.raises(ValueError, match="kind"):
        CoverageItem("logs", "s3://x/y", "a" * 64, 1)
    with pytest.raises(ValueError, match="UUIDv7"):
        BackupSet(UUID(int=1), uid(1), NOW, NOW, full_backup().coverage)
    with pytest.raises(ValueError, match="precede"):
        BackupSet(uid(0x20), uid(1), NOW, NOW.replace(year=2025), full_backup().coverage)


def test_restore_requires_verification_and_same_tenant() -> None:
    rp = plan_restore(full_backup(), uid(0x30), NOW)
    assert rp.status == "REQUESTED" and rp.tenant_id == full_backup().tenant_id
    with pytest.raises(RestoreRefusedError):
        RestorePoint(uid(0x30), uid(0x20), uid(1), "RESTORED", Verification(), NOW, NOW)
    ok = RestorePoint(uid(0x30), uid(0x20), uid(1), "RESTORED", Verification(*[True] * 5), NOW, NOW)
    assert ok.verification.complete
    with pytest.raises(ValueError, match="restored_at"):
        RestorePoint(uid(0x30), uid(0x20), uid(1), "RESTORED", Verification(*[True] * 5), NOW)


def test_failed_backup_not_restorable() -> None:
    partial = BackupSet(uid(0x20), uid(1), NOW, NOW, full_backup().coverage[:2], "FAILED")
    with pytest.raises(RestoreRefusedError):
        plan_restore(partial, uid(0x30), NOW)
