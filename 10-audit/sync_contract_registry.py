#!/usr/bin/env python3
"""Validate and synchronize the manifest-governed public contract registry."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import cast

type JsonObject = dict[str, object]
ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "platform/contracts-kernel/contracts-manifest.json"
PROJECTION_ROOT = "05-contracts"
OWNERS = {
    "PLATFORM": "platform/contracts-kernel/contracts-public",
    "AI": "contexts/ai/contracts-public",
    "Analysis": "contexts/analysis/contracts-public",
    "Catalog": "contexts/catalog/contracts-public",
    "Editing": "contexts/editing/contracts-public",
    "Identity": "contexts/identity/contracts-public",
    "Processing": "contexts/processing/contracts-public",
    "Projects": "contexts/projects/contracts-public",
    "Raster": "contexts/raster/contracts-public",
    "Segmentation": "contexts/segmentation/contracts-public",
    "Storage": "contexts/storage/contracts-public",
}
ENTRY_FIELDS = {
    "artifact_mode",
    "category",
    "consumers",
    "format",
    "id",
    "integrity",
    "owner",
    "projection",
    "source",
    "status",
    "version",
}
TOP_FIELDS = {"entries", "schema_version"}
CATEGORIES = {"conformance", "document", "example", "reference", "schema"}
FORMATS = {"json", "markdown", "python", "yaml"}
SEMVER = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
SUPPLEMENTAL_PREFIXES = (
    "examples/conformance/",
    "examples/scenarios/",
    "examples/yaml/",
    "reference/",
)


@dataclass(frozen=True)
class Entry:
    identifier: str
    owner: str
    source: str
    projection: str


def add_error(errors: list[str], message: str) -> None:
    if message not in errors:
        errors.append(message)


def relative_file(path: str) -> Path:
    return ROOT.joinpath(*PurePosixPath(path).parts)


def path_error(value: object, field: str) -> str | None:
    if not isinstance(value, str) or not value:
        return f"{field} must be a non-empty string"
    if "\\" in value or PurePosixPath(value).is_absolute() or re.match(r"^[A-Za-z]:", value):
        return f"{field} must be a relative POSIX path: {value!r}"
    if any(part in {"", ".", ".."} for part in value.split("/")):
        return f"{field} is not normalized: {value!r}"
    try:
        relative_file(value).resolve().relative_to(ROOT.resolve())
    except ValueError:
        return f"{field} escapes repository root: {value!r}"
    return None


def eligible_relative_paths(owner_root: str) -> set[str]:
    base = relative_file(owner_root)
    schemas = {
        path.name.removesuffix(".schema.json") for path in (base / "schemas").glob("*.schema.json")
    }
    eligible: set[str] = set()
    for path in base.rglob("*"):
        if not path.is_file() or "__pycache__" in path.parts or path.suffix == ".pyc":
            continue
        relative = path.relative_to(base).as_posix()
        is_fixture = (
            relative.startswith(("examples/valid/", "examples/invalid/")) and path.stem in schemas
        )
        if (
            (path.parent == base and path.name != "README.md")
            or relative.startswith("schemas/")
            or any(relative.startswith(prefix) for prefix in SUPPLEMENTAL_PREFIXES)
            or is_fixture
        ):
            eligible.add(relative)
    return eligible


def discover_sources() -> set[str]:
    return {
        f"{root}/{relative}"
        for root in OWNERS.values()
        for relative in eligible_relative_paths(root)
    }


def parse_manifest(errors: list[str]) -> JsonObject | None:
    try:
        decoded = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except FileNotFoundError:
        add_error(errors, "manifest missing: platform/contracts-kernel/contracts-manifest.json")
        return None
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        add_error(errors, f"manifest unreadable or invalid JSON: {exc}")
        return None
    if not isinstance(decoded, dict):
        add_error(errors, "manifest root must be an object")
        return None
    return cast(JsonObject, decoded)


def validate_top(payload: JsonObject, errors: list[str]) -> list[object]:
    if set(payload) != TOP_FIELDS:
        add_error(errors, f"manifest fields must be {sorted(TOP_FIELDS)}")
    if payload.get("schema_version") != "1.0.0":
        add_error(errors, "manifest schema_version must be 1.0.0")
    entries = payload.get("entries")
    if not isinstance(entries, list):
        add_error(errors, "manifest entries must be an array")
        return []
    return cast(list[object], entries)


def validate_scalar_fields(raw: JsonObject, index: int, errors: list[str]) -> None:
    prefix = f"entry[{index}]"
    for field in ("id", "owner", "source", "projection", "version", "category", "format", "status"):
        if not isinstance(raw.get(field), str) or not raw[field]:
            add_error(errors, f"{prefix}.{field} must be a non-empty string")
    if raw.get("category") not in CATEGORIES:
        add_error(errors, f"{prefix}.category is invalid: {raw.get('category')!r}")
    if raw.get("format") not in FORMATS:
        add_error(errors, f"{prefix}.format is invalid: {raw.get('format')!r}")
    if (
        not isinstance(raw.get("version"), str)
        or SEMVER.fullmatch(cast(str, raw.get("version", ""))) is None
    ):
        add_error(errors, f"{prefix}.version must be SemVer")
    if raw.get("status") != "APPROVED":
        add_error(errors, f"{prefix}.status must be APPROVED")


def validate_policy_fields(raw: JsonObject, index: int, errors: list[str]) -> None:
    prefix = f"entry[{index}]"
    consumers = raw.get("consumers")
    if consumers != ["PUBLIC_CONTRACT_CONSUMERS"]:
        add_error(errors, f"{prefix}.consumers is invalid")
    if raw.get("artifact_mode") != "MANUAL_SOURCE_DERIVED_PROJECTION":
        add_error(errors, f"{prefix}.artifact_mode is invalid")
    if raw.get("integrity") != "SHA256_BYTE_EQUAL":
        add_error(errors, f"{prefix}.integrity is invalid")


def validate_direction(raw: JsonObject, index: int, errors: list[str]) -> None:
    owner, source, projection = raw.get("owner"), raw.get("source"), raw.get("projection")
    prefix = f"entry[{index}]"
    if not isinstance(owner, str) or owner not in OWNERS:
        add_error(errors, f"{prefix}.owner is invalid: {owner!r}")
    elif isinstance(source, str) and not source.startswith(f"{OWNERS[owner]}/"):
        add_error(errors, f"{prefix}.source does not belong to owner {owner}")
    if isinstance(source, str) and source.startswith(f"{PROJECTION_ROOT}/"):
        add_error(errors, f"{prefix}.source is in derived area")
    if isinstance(projection, str) and not projection.startswith(f"{PROJECTION_ROOT}/"):
        add_error(errors, f"{prefix}.projection is outside derived area")
    if isinstance(projection, str) and any(
        projection.startswith(f"{root}/") for root in OWNERS.values()
    ):
        add_error(errors, f"{prefix}.projection is producer-owned")


def build_entry(raw_value: object, index: int, errors: list[str]) -> Entry | None:
    if not isinstance(raw_value, dict):
        add_error(errors, f"entry[{index}] must be an object")
        return None
    raw = cast(JsonObject, raw_value)
    if set(raw) != ENTRY_FIELDS:
        add_error(errors, f"entry[{index}] fields must be {sorted(ENTRY_FIELDS)}")
    validate_scalar_fields(raw, index, errors)
    validate_policy_fields(raw, index, errors)
    for field in ("source", "projection"):
        message = path_error(raw.get(field), f"entry[{index}].{field}")
        if message:
            add_error(errors, message)
    validate_direction(raw, index, errors)
    values = (raw.get("id"), raw.get("owner"), raw.get("source"), raw.get("projection"))
    if not all(isinstance(value, str) for value in values):
        return None
    return Entry(*cast(tuple[str, str, str, str], values))


def duplicate_errors(entries: list[Entry], errors: list[str]) -> None:
    for field in ("identifier", "source", "projection"):
        values = [getattr(entry, field) for entry in entries]
        for value in sorted({item for item in values if values.count(item) > 1}):
            add_error(errors, f"duplicate {field}: {value}")


def validate_coverage(entries: list[Entry], errors: list[str]) -> set[str]:
    eligible = discover_sources()
    registered = {entry.source for entry in entries}
    for source in sorted(eligible - registered):
        add_error(errors, f"eligible public contract missing from manifest: {source}")
    for source in sorted(registered - eligible):
        add_error(errors, f"manifest entry is not an eligible public contract: {source}")
    return eligible


def validate_files(entries: list[Entry], check: bool, errors: list[str]) -> int:
    synchronized = 0
    for entry in entries:
        source, projection = relative_file(entry.source), relative_file(entry.projection)
        if not source.is_file():
            add_error(errors, f"missing source: {entry.source}")
            continue
        if not projection.is_file():
            if check:
                add_error(errors, f"missing projection: {entry.projection}")
            continue
        if (
            hashlib.sha256(source.read_bytes()).digest()
            != hashlib.sha256(projection.read_bytes()).digest()
        ):
            add_error(errors, f"projection drift: {entry.source} -> {entry.projection}")
        else:
            synchronized += 1
    return synchronized


def validate_order(payload: JsonObject, entries: list[Entry], errors: list[str]) -> None:
    identifiers = [entry.identifier for entry in entries]
    if identifiers != sorted(identifiers):
        add_error(errors, "manifest entries are not sorted by id")
    canonical = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode()
    try:
        actual = MANIFEST.read_bytes()
    except OSError:
        return
    if actual != canonical or b"\r\n" in actual:
        add_error(errors, "manifest serialization is not canonical UTF-8 LF JSON")


def atomic_copy(source: Path, projection: Path) -> None:
    projection.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{projection.name}.", dir=projection.parent
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(source.read_bytes())
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, projection)
    finally:
        temporary.unlink(missing_ok=True)


def update_projections(entries: list[Entry], errors: list[str]) -> int:
    updated = 0
    for entry in entries:
        source, projection = relative_file(entry.source), relative_file(entry.projection)
        if not source.is_file():
            add_error(errors, f"missing source: {entry.source}")
            continue
        try:
            atomic_copy(source, projection)
            updated += 1
        except OSError as exc:
            add_error(errors, f"failed to update {entry.projection}: {exc}")
    return updated


def run_registry(check: bool = True) -> JsonObject:
    errors: list[str] = []
    payload = parse_manifest(errors)
    if payload is None:
        return {
            "status": "FAIL",
            "errors": sorted(errors),
            "counts": {
                "entries": 0,
                "sources": 0,
                "projections": 0,
                "synchronized": 0,
                "updated": 0,
            },
        }
    raw_entries = validate_top(payload, errors)
    entries = [
        entry for index, raw in enumerate(raw_entries) if (entry := build_entry(raw, index, errors))
    ]
    duplicate_errors(entries, errors)
    sources = validate_coverage(entries, errors)
    validate_order(payload, entries, errors)
    updated = 0 if check or errors else update_projections(entries, errors)
    synchronized = validate_files(entries, True, errors)
    counts = {
        "entries": len(entries),
        "sources": len(sources),
        "projections": len({entry.projection for entry in entries}),
        "synchronized": synchronized,
        "updated": updated,
    }
    return {"status": "PASS" if not errors else "FAIL", "errors": sorted(errors), "counts": counts}


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate without writes")
    options = parser.parse_args(arguments)
    result = run_registry(check=options.check)
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
