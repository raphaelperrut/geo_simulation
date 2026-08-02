from __future__ import annotations

import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path
from typing import cast
from unittest import mock

AUDIT_DIR = Path(__file__).resolve().parents[1]
ROOT = AUDIT_DIR.parent
sys.path.insert(0, str(AUDIT_DIR))

import sync_contract_registry as registry  # noqa: E402

type JsonObject = dict[str, object]
type Mutation = Callable[[JsonObject], None]


class RealRegistryTests(unittest.TestCase):
    def test_real_manifest_is_complete_stable_and_synchronized(self) -> None:
        first = registry.run_registry(check=True)
        second = registry.run_registry(check=True)

        self.assertEqual(first, second)
        self.assertEqual(first["status"], "PASS")
        self.assertEqual(first["errors"], [])
        counts = cast(dict[str, int], first["counts"])
        self.assertEqual(counts["entries"], counts["sources"])
        self.assertEqual(counts["sources"], counts["projections"])
        self.assertEqual(counts["projections"], counts["synchronized"])
        self.assertGreaterEqual(counts["entries"], 100)

    def test_real_manifest_has_valid_owners_order_and_paths(self) -> None:
        payload = json.loads(registry.MANIFEST.read_text(encoding="utf-8"))
        entries = payload["entries"]
        identifiers = [entry["id"] for entry in entries]

        self.assertEqual(identifiers, sorted(identifiers))
        self.assertEqual(len(identifiers), len(set(identifiers)))
        for entry in entries:
            self.assertIn(entry["owner"], registry.OWNERS)
            self.assertNotIn("\\", entry["source"])
            self.assertNotIn("..", entry["source"].split("/"))
            self.assertTrue(entry["projection"].startswith("05-contracts/"))

    def test_cli_output_is_structured_and_repeatable(self) -> None:
        outputs: list[str] = []
        for _ in range(2):
            stream = io.StringIO()
            with contextlib.redirect_stdout(stream):
                self.assertEqual(registry.main(["--check"]), 0)
            outputs.append(stream.getvalue())

        self.assertEqual(outputs[0], outputs[1])
        self.assertEqual(json.loads(outputs[0])["status"], "PASS")


class RegistryFixtureTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name) / "repository"
        self.source = self.root / "platform/contracts-kernel/contracts-public/API.md"
        self.projection = self.root / "05-contracts/API.md"
        self.manifest = self.root / "platform/contracts-kernel/contracts-manifest.json"
        self.source.parent.mkdir(parents=True)
        self.projection.parent.mkdir(parents=True)
        self.source.write_bytes(b"contract\n")
        self.projection.write_bytes(b"contract\n")
        self.payload: JsonObject = {"schema_version": "1.0.0", "entries": [self.entry()]}
        self.write_manifest(self.payload)
        previous_root, previous_manifest = registry.ROOT, registry.MANIFEST
        registry.ROOT, registry.MANIFEST = self.root, self.manifest
        self.addCleanup(self.restore_registry, previous_root, previous_manifest)

    def restore_registry(self, root: Path, manifest: Path) -> None:
        registry.ROOT, registry.MANIFEST = root, manifest

    def entry(self, **changes: object) -> JsonObject:
        value: JsonObject = {
            "id": "platform-api-document",
            "category": "document",
            "owner": "PLATFORM",
            "source": "platform/contracts-kernel/contracts-public/API.md",
            "projection": "05-contracts/API.md",
            "version": "1.0.0",
            "format": "markdown",
            "status": "APPROVED",
            "consumers": ["PUBLIC_CONTRACT_CONSUMERS"],
            "artifact_mode": "MANUAL_SOURCE_DERIVED_PROJECTION",
            "integrity": "SHA256_BYTE_EQUAL",
        }
        value.update(changes)
        return value

    def write_manifest(self, payload: JsonObject) -> None:
        self.manifest.parent.mkdir(parents=True, exist_ok=True)
        self.manifest.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )

    def entries(self, payload: JsonObject | None = None) -> list[JsonObject]:
        target = self.payload if payload is None else payload
        return cast(list[JsonObject], target["entries"])

    def assert_failure(self, fragment: str) -> JsonObject:
        result = registry.run_registry(check=True)
        self.assertEqual(result["status"], "FAIL")
        errors = cast(list[str], result["errors"])
        self.assertTrue(any(fragment in error for error in errors))
        return result

    def guarded_read_bytes(self) -> tuple[list[Path], Callable[[Path], bytes]]:
        repository_root = self.root.resolve()
        external_reads: list[Path] = []
        original = Path.read_bytes

        def read_bytes(path: Path) -> bytes:
            resolved = path.resolve()
            if not resolved.is_relative_to(repository_root):
                external_reads.append(resolved)
                raise AssertionError(f"external read attempted: {resolved}")
            return original(path)

        return external_reads, read_bytes

    def mutate(self, mutation: Mutation) -> None:
        payload = copy.deepcopy(self.payload)
        mutation(payload)
        self.write_manifest(payload)

    def test_check_is_read_only(self) -> None:
        paths = (self.source, self.projection, self.manifest)
        before = [(path.read_bytes(), path.stat().st_mtime_ns) for path in paths]

        self.assertEqual(registry.run_registry(check=True)["status"], "PASS")

        after = [(path.read_bytes(), path.stat().st_mtime_ns) for path in paths]
        self.assertEqual(after, before)

    def test_update_atomically_repairs_only_listed_projection(self) -> None:
        manifest_before = self.manifest.read_bytes()
        self.projection.write_bytes(b"manual drift\n")

        result = registry.run_registry(check=False)

        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["counts"]["updated"], 1)  # type: ignore[index]
        self.assertEqual(self.projection.read_bytes(), self.source.read_bytes())
        self.assertEqual(self.manifest.read_bytes(), manifest_before)

    def test_missing_and_invalid_manifest_fail_closed(self) -> None:
        self.manifest.unlink()
        self.assert_failure("manifest missing")
        self.manifest.write_text("{invalid", encoding="utf-8")
        self.assert_failure("invalid JSON")

    def test_invalid_root_structure_fails_closed(self) -> None:
        cases: tuple[tuple[JsonObject, str], ...] = (
            ({"schema_version": "1.0.0"}, "manifest fields"),
            ({"schema_version": "2.0.0", "entries": []}, "schema_version"),
            ({"schema_version": "1.0.0", "entries": {}}, "entries must be an array"),
        )
        for payload, fragment in cases:
            with self.subTest(fragment=fragment):
                self.write_manifest(payload)
                self.assert_failure(fragment)

    def test_required_unknown_and_enum_fields_fail_closed(self) -> None:
        def missing(payload: JsonObject) -> None:
            del self.entries(payload)[0]["owner"]

        def unknown(payload: JsonObject) -> None:
            self.entries(payload)[0]["unexpected"] = True

        def invalid_enum(payload: JsonObject) -> None:
            self.entries(payload)[0]["category"] = "private"

        for mutation, fragment in (
            (missing, "fields must be"),
            (unknown, "fields must be"),
            (invalid_enum, "category is invalid"),
        ):
            with self.subTest(fragment=fragment):
                self.mutate(mutation)
                self.assert_failure(fragment)

    def test_duplicate_identifiers_and_paths_fail_closed(self) -> None:
        fields = ("id", "source", "projection")
        fragments = ("duplicate identifier", "duplicate source", "duplicate projection")
        for field, fragment in zip(fields, fragments, strict=True):
            with self.subTest(field=field):
                payload = copy.deepcopy(self.payload)
                duplicate = self.entry(id="z-second")
                duplicate[field] = self.entries(payload)[0][field]
                self.entries(payload).append(duplicate)
                self.write_manifest(payload)
                self.assert_failure(fragment)

    def test_invalid_owner_and_missing_files_fail_closed(self) -> None:
        self.mutate(lambda payload: self.entries(payload)[0].update({"owner": "Unknown"}))
        self.assert_failure("owner is invalid")
        self.write_manifest(self.payload)
        self.source.unlink()
        self.assert_failure("missing source")
        self.source.write_bytes(b"contract\n")
        self.projection.unlink()
        self.assert_failure("missing projection")

    def test_unsafe_paths_fail_closed(self) -> None:
        cases = (
            ("source", "C:/absolute.md", "relative POSIX path"),
            ("source", "../escape.md", "not normalized"),
            ("source", "/absolute.md", "relative POSIX path"),
            ("projection", "05-contracts/../escape.md", "not normalized"),
            ("projection", "05-contracts\\API.md", "relative POSIX path"),
        )
        for field, value, fragment in cases:
            with self.subTest(value=value):
                self.write_manifest(
                    {"schema_version": "1.0.0", "entries": [self.entry(**{field: value})]}
                )
                self.assert_failure(fragment)

    def test_traversal_and_absolute_paths_never_read_outside_repository(self) -> None:
        outside = self.root.parent / "outside-secret"
        outside.write_bytes(b"secret\n")
        cases = (
            ("source", "../outside-secret", "source is not normalized"),
            ("projection", "../outside-secret", "projection is not normalized"),
            ("source", outside.as_posix(), "source must be a relative POSIX path"),
            ("projection", outside.as_posix(), "projection must be a relative POSIX path"),
        )
        for field, value, fragment in cases:
            with self.subTest(field=field, value=value):
                self.write_manifest(
                    {"schema_version": "1.0.0", "entries": [self.entry(**{field: value})]}
                )
                external_reads, guarded = self.guarded_read_bytes()
                with mock.patch.object(Path, "read_bytes", guarded):
                    self.assert_failure(fragment)
                self.assertEqual(external_reads, [])

    def test_symlink_escape_never_reads_outside_repository(self) -> None:
        outside = self.root.parent / "outside-secret"
        outside.write_bytes(b"secret\n")
        try:
            self.source.unlink()
            self.source.symlink_to(outside)
        except OSError as exc:
            self.skipTest(f"file symlinks are not supported: {exc}")

        for field, path in (("source", self.source), ("projection", self.projection)):
            with self.subTest(field=field):
                if not path.is_symlink():
                    path.unlink()
                    path.symlink_to(outside)
                self.write_manifest(self.payload)
                external_reads, guarded = self.guarded_read_bytes()
                with mock.patch.object(Path, "read_bytes", guarded):
                    self.assert_failure(f"entry[0].{field} escapes repository root")
                self.assertEqual(external_reads, [])
                path.unlink()
                path.write_bytes(b"contract\n")

    def test_source_projection_inversion_fails_closed(self) -> None:
        cases = (
            (self.entry(source="05-contracts/API.md"), "source is in derived area"),
            (
                self.entry(projection="contexts/ai/contracts-public/API.md"),
                "projection is outside derived area",
            ),
            (self.entry(owner="AI"), "source does not belong to owner"),
        )
        for entry, fragment in cases:
            with self.subTest(fragment=fragment):
                self.write_manifest({"schema_version": "1.0.0", "entries": [entry]})
                self.assert_failure(fragment)

    def test_drift_and_manual_projection_edit_fail_closed(self) -> None:
        self.projection.write_bytes(b"changed manually\n")
        result = self.assert_failure("projection drift")
        self.assertEqual(result["counts"]["synchronized"], 0)  # type: ignore[index]

    def test_unregistered_eligible_contract_fails_closed(self) -> None:
        (self.source.parent / "ERRORS.md").write_bytes(b"errors\n")
        self.assert_failure("eligible public contract missing from manifest")

    def test_unregistered_eligible_projection_fails_closed(self) -> None:
        (self.projection.parent / "SHADOW.md").write_bytes(b"shadow\n")
        self.assert_failure("eligible projection missing from manifest: 05-contracts/SHADOW.md")

    def test_orphan_and_private_entries_fail_closed(self) -> None:
        readme = self.source.parent / "README.md"
        readme.write_bytes(b"private metadata\n")
        orphan = self.entry(source="platform/contracts-kernel/contracts-public/README.md")
        self.write_manifest({"schema_version": "1.0.0", "entries": [orphan]})
        self.assert_failure("not an eligible public contract")

        private = self.root / "contexts/ai/contracts-private/secret.json"
        private.parent.mkdir(parents=True)
        private.write_bytes(b"{}\n")
        private_entry = self.entry(owner="AI", source="contexts/ai/contracts-private/secret.json")
        self.write_manifest({"schema_version": "1.0.0", "entries": [private_entry]})
        self.assert_failure("source does not belong to owner")

    def test_unstable_order_and_serialization_fail_closed(self) -> None:
        second_source = self.source.parent / "ERRORS.md"
        second_projection = self.projection.parent / "ERRORS.md"
        second_source.write_bytes(b"errors\n")
        second_projection.write_bytes(b"errors\n")
        second = self.entry(
            id="a-errors",
            source="platform/contracts-kernel/contracts-public/ERRORS.md",
            projection="05-contracts/ERRORS.md",
        )
        self.write_manifest(
            {"schema_version": "1.0.0", "entries": [self.entry(id="z-api"), second]}
        )
        self.assert_failure("not sorted by id")
        canonical = self.manifest.read_text(encoding="utf-8").replace("\n", "\r\n")
        self.manifest.write_bytes(canonical.encode())
        self.assert_failure("canonical UTF-8 LF JSON")

    def test_invalid_update_does_not_write_and_unexpected_errors_surface(self) -> None:
        before = self.projection.read_bytes()
        self.mutate(lambda payload: self.entries(payload)[0].update({"owner": "Unknown"}))
        self.assertEqual(registry.run_registry(check=False)["status"], "FAIL")
        self.assertEqual(self.projection.read_bytes(), before)

        original = registry.MANIFEST
        registry.MANIFEST = object()  # type: ignore[assignment]
        try:
            with self.assertRaises(AttributeError):
                registry.run_registry(check=True)
        finally:
            registry.MANIFEST = original


if __name__ == "__main__":
    unittest.main()
