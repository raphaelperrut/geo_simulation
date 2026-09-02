"""Focused positive and negative tests for migration ownership governance."""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable, Iterator

ROOT = Path(__file__).resolve().parents[3]
CHECKER = ROOT / "tools/architecture/check_migration_ownership.py"
POLICY = ROOT / "platform/architecture/policies/migration-ownership.json"
SCHEMA = ROOT / "platform/architecture/policies/migration-ownership.schema.json"
SPEC = importlib.util.spec_from_file_location("check_migration_ownership", CHECKER)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError(f"cannot load checker: {CHECKER}")
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)

Mutation = Callable[[dict[str, Any]], None]


class MigrationOwnershipTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.policy = json.loads(POLICY.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    @contextmanager
    def fixture(
        self,
        mutation: Mutation | None = None,
        *,
        policy_text: str | None = None,
        include_policy: bool = True,
        include_schema: bool = True,
    ) -> Iterator[Path]:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            policy = copy.deepcopy(self.policy)
            if mutation is not None:
                mutation(policy)
            policy_path = root / CHECK.POLICY_REL
            schema_path = root / CHECK.SCHEMA_REL
            policy_path.parent.mkdir(parents=True)
            if include_policy:
                rendered = policy_text if policy_text is not None else json.dumps(policy)
                policy_path.write_text(rendered, encoding="utf-8")
            if include_schema:
                schema_path.write_text(json.dumps(self.schema), encoding="utf-8")
            for context in self.policy["contexts"]:
                (root / context["migration_path"]).mkdir(parents=True)
            yield root

    def assert_invalid(self, mutation: Mutation, needle: str | None = None) -> None:
        with self.fixture(mutation) as root:
            errors = CHECK.check_root(root)
        self.assertTrue(errors)
        if needle is not None:
            self.assertIn(needle, "\n".join(errors))

    def test_real_policy_is_valid(self) -> None:
        self.assertEqual([], CHECK.check_root(ROOT))

    def test_real_cli_returns_zero(self) -> None:
        result = subprocess.run(
            [sys.executable, str(CHECKER), "--root", str(ROOT)],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual("migration-ownership: PASS contexts=10 revisions=0 heads=0", result.stdout.strip())

    def test_missing_policy_file(self) -> None:
        with self.fixture(include_policy=False) as root:
            errors = CHECK.check_root(root)
        self.assertIn("CONFIG missing file", errors[0])

    def test_invalid_json(self) -> None:
        with self.fixture(policy_text="{") as root:
            errors = CHECK.check_root(root)
        self.assertIn("CONFIG invalid JSON", errors[0])

    def test_unknown_property(self) -> None:
        self.assert_invalid(lambda policy: policy.update({"unknown": True}), "unknown property")

    def test_missing_context(self) -> None:
        self.assert_invalid(lambda policy: policy["contexts"].pop(), "canonical set mismatch")

    def test_extra_context(self) -> None:
        def mutate(policy: dict[str, Any]) -> None:
            item = copy.deepcopy(policy["contexts"][0])
            item.update({"id": "common", "schema": "common", "semantic_owner": "common", "migration_path": "migrations/common"})
            policy["contexts"].append(item)

        self.assert_invalid(mutate, "generic owner is prohibited")

    def test_duplicate_context(self) -> None:
        self.assert_invalid(lambda policy: policy["contexts"][1].update({"id": "identity"}), "duplicate context")

    def test_duplicate_schema(self) -> None:
        self.assert_invalid(lambda policy: policy["contexts"][1].update({"schema": "identity"}), "duplicate schema")

    def test_missing_object_owner(self) -> None:
        self.assert_invalid(lambda policy: policy["contexts"][0].pop("database_object_owner"), "missing required property")

    def test_nonexistent_migration_path(self) -> None:
        self.assert_invalid(lambda policy: policy["contexts"][0].update({"migration_path": "migrations/missing"}), "does not exist")

    def test_missing_required_role(self) -> None:
        self.assert_invalid(lambda policy: policy["roles"].pop(), "SET roles")

    def test_role_effective_owner_must_match_authority(self) -> None:
        self.assert_invalid(
            lambda policy: policy["roles"][0].update({"effective_human_owner": "@other"}),
            "effective owner differs from policy authority",
        )

    def test_single_writer_disabled(self) -> None:
        self.assert_invalid(lambda policy: policy["graph"].update({"single_writer": False}), "single-writer")

    def test_multiple_heads_allowed(self) -> None:
        self.assert_invalid(lambda policy: policy["graph"].update({"multiple_heads": "ALLOW"}), "multiple heads")

    def test_missing_required_metadata(self) -> None:
        self.assert_invalid(lambda policy: policy["revision_conventions"]["required_metadata"].pop(), "revision metadata")

    def test_missing_migration_class(self) -> None:
        self.assert_invalid(lambda policy: policy["migration_classes"].pop(), "migration classes")

    def test_destructive_class_rejects_compatible_downgrade_and_owner_review(self) -> None:
        def mutate(policy: dict[str, Any]) -> None:
            destructive = next(item for item in policy["migration_classes"] if item["id"] == "DESTRUCTIVE")
            destructive.update({"minimum_gates": ["OWNER_REVIEW"], "recovery_strategy": "COMPATIBLE_DOWNGRADE"})

        self.assert_invalid(mutate, "semantic variant")

    def test_missing_immutability_state(self) -> None:
        self.assert_invalid(lambda policy: policy["immutability"]["states"].pop(), "immutability states")

    def test_cross_schema_write_allowed(self) -> None:
        self.assert_invalid(lambda policy: policy["cross_context"].update({"cross_schema_write_default": "ALLOWED"}), "cross-schema writes")

    def test_cross_context_foreign_key_allowed(self) -> None:
        self.assert_invalid(lambda policy: policy["cross_context"].update({"cross_context_fk_default": "ALLOWED"}), "foreign keys")

    def test_cross_context_owner_decision_cannot_replace_successor_adr(self) -> None:
        self.assert_invalid(
            lambda policy: policy["cross_context"].update(
                {"exception_requires": "EXPLICIT_OWNER_DECISION", "owner_decision_alone": "SUFFICIENT"}
            ),
            "successor ADR",
        )

    def test_rls_without_elevated_gate(self) -> None:
        self.assert_invalid(lambda policy: policy["security"]["controls"][0].update({"elevated_gate": False}), "security.RLS")

    def test_rls_rejects_fictitious_required_gates(self) -> None:
        self.assert_invalid(
            lambda policy: policy["security"]["controls"][0].update({"required_gates": ["FICTIONAL_A", "FICTIONAL_B"]}),
            "semantic variant",
        )

    def test_postgis_without_elevated_gate(self) -> None:
        self.assert_invalid(lambda policy: policy["geospatial"]["controls"][0].update({"elevated_gate": False}), "geospatial.POSTGIS_EXTENSION")

    def test_large_backfill_inside_migration(self) -> None:
        self.assert_invalid(lambda policy: policy["data_changes"].update({"large_backfill_inside_deploy_migration": True}), "large backfills")

    def test_generic_context_owner(self) -> None:
        def mutate(policy: dict[str, Any]) -> None:
            policy["contexts"][0].update({"id": "utils", "schema": "utils", "semantic_owner": "utils", "migration_path": "migrations/utils"})

        self.assert_invalid(mutate, "generic owner is prohibited")

    def test_cli_diagnostic_and_nonzero_exit(self) -> None:
        with self.fixture(lambda policy: policy["graph"].update({"single_writer": False})) as root:
            result = subprocess.run(
                [sys.executable, str(CHECKER), "--root", str(root)],
                check=False,
                capture_output=True,
                text=True,
            )
        self.assertEqual(1, result.returncode)
        self.assertTrue(result.stdout.startswith("migration-ownership: FAIL\nERROR "))
        self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_checker_does_not_modify_tree(self) -> None:
        tracked = [POLICY, SCHEMA, *sorted((ROOT / "migrations").glob("*/README.md"))]

        def snapshot() -> dict[str, str]:
            return {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in tracked}

        before = snapshot()
        self.assertEqual([], CHECK.check_root(ROOT))
        self.assertEqual(before, snapshot())


if __name__ == "__main__":
    unittest.main()
