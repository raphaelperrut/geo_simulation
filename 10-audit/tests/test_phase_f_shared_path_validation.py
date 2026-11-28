from __future__ import annotations

import copy
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from typing import Callable


ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "10-audit"
VALIDATOR = Path("10-audit") / "validate_phase_f.py"
FILE_MATRIX = Path("10-audit") / "PHASE_F_FILE_PLAN_MATRIX.csv"
COLLISION_REGISTER = Path("10-audit") / "PHASE_F_FILE_COLLISION_REGISTER.csv"
OCCURRENCE_MATRIX = Path("10-audit") / "PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv"
ISSUE_MATRIX = Path("10-audit") / "PHASE_F_ISSUE_REVIEW_MATRIX.csv"
SPRINT_MATRIX = Path("10-audit") / "PHASE_F_SPRINT_REVIEW_MATRIX.csv"
SURFACE_MATRIX = Path("10-audit") / "PHASE_F_TECHNICAL_SURFACE_MATRIX.csv"
CRITERIA_MATRIX = Path("10-audit") / "PHASE_F_CRITERIA_TEST_MATRIX.csv"
PHASE_B_DEPENDENCY_MATRIX = (
    Path("10-audit") / "PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv"
)
DEPENDENCY_MATRIX = Path("10-audit") / "PHASE_F_DEPENDENCY_MATRIX.csv"
PROJECTION = Path("10-audit") / "phase-f-validation.json"
NORMATIVE_MATRICES = (
    FILE_MATRIX,
    COLLISION_REGISTER,
    OCCURRENCE_MATRIX,
    ISSUE_MATRIX,
    SPRINT_MATRIX,
    SURFACE_MATRIX,
    CRITERIA_MATRIX,
    PHASE_B_DEPENDENCY_MATRIX,
    DEPENDENCY_MATRIX,
)
sys.path.insert(0, str(AUDIT))

from validate_phase_f import (
    ValidationError,
    canonical_path_key,
    collision_row_is_valid,
    file_existence_is_valid,
    planned_row_is_exact_participant,
    shared_planned_path_may_exist,
    sprint_precedes,
)


def file_row(
    occurrence_id: str,
    issue_id: str,
    sprint: str,
    existence_state: object,
    path: str = "/shared.txt",
) -> dict[str, object]:
    return {
        "occurrence_id": occurrence_id,
        "issue_id": issue_id,
        "sprint": sprint,
        "operation": "CREATE_OR_MODIFY",
        "path": path,
        "owner": "Platform",
        "existence_state": existence_state,
        "plan_category": "DELIVERY",
        "runtime_claim": "NO",
    }


def collision_row(
    path_rows: list[dict[str, object]],
    path: str = "/shared.txt",
    classification: str = "SERIALIZED_SAME_SPRINT",
    dependency_evidence: str = "TEST-0002->TEST-0001[PHASE_F_DERIVED_EXECUTION]",
) -> dict[str, str]:
    issues = list(dict.fromkeys(str(row["issue_id"]) for row in path_rows))
    sprints = list(dict.fromkeys(str(row["sprint"]) for row in path_rows))
    same_sprint_pairs: list[str] = []
    for left_index, left in enumerate(path_rows):
        for right in path_rows[left_index + 1 :]:
            if left["sprint"] == right["sprint"]:
                same_sprint_pairs.append(
                    f"{left['sprint']}:{left['issue_id']}<->{right['issue_id']}"
                )
    return {
        "collision_id": "FCR-TEST",
        "path": path,
        "occurrence_ids": ";".join(str(row["occurrence_id"]) for row in path_rows),
        "issue_ids": ";".join(issues),
        "sprints": ";".join(sprints),
        "classification": classification,
        "same_sprint_pairs": ";".join(same_sprint_pairs),
        "dependency_evidence": dependency_evidence,
        "serialization_owner": "Tech Lead",
        "resolution": "Serialized test fixture.",
        "status": "RESOLVED",
    }


class PhaseFCanonicalPathTests(unittest.TestCase):
    def test_codeowners_is_canonical(self) -> None:
        self.assertEqual(canonical_path_key("/CODEOWNERS"), "/codeowners")

    def test_noncanonical_paths_fail_closed(self) -> None:
        invalid_paths = (
            "CODEOWNERS",
            "\\CODEOWNERS",
            "/dir\\file",
            "/./CODEOWNERS",
            "/a/../CODEOWNERS",
            "//CODEOWNERS",
            "/a//b",
            "/CODEOWNERS/",
            "/unsafe.",
            "/unsafe ",
            "/CON",
            "/CON.txt",
            "/aux",
            "/aux.txt",
            "/COM1",
            "/LPT9.log",
            "/a:b",
            "/a?b",
            "/a*b",
            "/a|b",
            '/a"b',
            "/a\x1fb",
            "",
            None,
        )
        for path in invalid_paths:
            with self.subTest(path=path):
                with self.assertRaises(ValidationError):
                    canonical_path_key(path)

    def test_cross_platform_safe_equivalents_remain_canonical(self) -> None:
        valid_paths = (
            "/unsafe",
            "/unsafe_name.txt",
            "/context.txt",
            "/auxiliary.json",
            "/com10",
            "/lpt10.log",
            "/nested/safe-file_01.txt",
        )
        for path in valid_paths:
            with self.subTest(path=path):
                self.assertEqual(canonical_path_key(path), path.casefold())


class PhaseFSprintPrecedenceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.graph = {
            "A0.1": set(),
            "A0.2": {"A0.1"},
            "A0.3": {"A0.1"},
            "A0.4": {"A0.2", "A0.3"},
            "0.1": {"A0.4"},
            "0.2": {"0.1"},
        }

    def test_transitive_precedence_is_accepted(self) -> None:
        self.assertTrue(sprint_precedes("A0.1", "0.2", self.graph))

    def test_no_path_is_not_precedence(self) -> None:
        self.assertFalse(sprint_precedes("A0.2", "A0.3", self.graph))

    def test_equal_sprints_are_not_precedence(self) -> None:
        self.assertFalse(sprint_precedes("A0.1", "A0.1", self.graph))

    def test_lexical_order_is_not_precedence(self) -> None:
        self.assertFalse(sprint_precedes("A0.2", "A0.3", self.graph))
        self.assertFalse(sprint_precedes("A0.3", "A0.2", self.graph))

    def test_reverse_dependency_direction_is_rejected(self) -> None:
        self.assertFalse(sprint_precedes("0.2", "A0.1", self.graph))


class PhaseFSharedPathDecisionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.materializer = file_row(
            "TEST-0001@A0.1",
            "TEST-0001",
            "A0.1",
            "EXISTS",
        )
        self.future = file_row(
            "TEST-0002@A0.1",
            "TEST-0002",
            "A0.1",
            "PLANNED_NOT_CREATED",
        )
        self.path_rows = [self.materializer, self.future]
        self.collision = collision_row(self.path_rows)
        self.statuses = {
            "TEST-0001@A0.1": "NOT_STARTED",
            "TEST-0002@A0.1": "NOT_STARTED",
        }
        self.occurrences = {
            "TEST-0001@A0.1": ("TEST-0001", "A0.1"),
            "TEST-0002@A0.1": ("TEST-0002", "A0.1"),
        }
        self.dependency_edges = {
            ("TEST-0002", "TEST-0001"): "PHASE_F_DERIVED_EXECUTION"
        }
        self.sprint_dependencies = {"A0.1": set()}

    def decide(
        self,
        row: dict[str, object],
        target_exists: bool,
        path_rows: list[dict[str, object]],
        collision: dict[str, str] | None,
        *,
        statuses: dict[str, str] | None = None,
        occurrences: dict[str, tuple[str, str]] | None = None,
        dependency_edges: dict[tuple[str, str], str] | None = None,
        sprint_dependencies: dict[str, set[str]] | None = None,
    ) -> bool:
        return file_existence_is_valid(
            row,
            target_exists,
            path_rows,  # type: ignore[arg-type]
            collision,
            self.statuses if statuses is None else statuses,
            self.occurrences if occurrences is None else occurrences,
            self.dependency_edges if dependency_edges is None else dependency_edges,
            (
                self.sprint_dependencies
                if sprint_dependencies is None
                else sprint_dependencies
            ),
        )

    def test_existing_exclusive_planned_path_fails(self) -> None:
        self.assertFalse(self.decide(self.future, True, [self.future], None))

    def test_prior_materializer_allows_serialized_future_path(self) -> None:
        self.assertTrue(self.decide(self.future, True, self.path_rows, self.collision))

    def test_prior_sprint_materializer_allows_sequential_reuse(self) -> None:
        future = file_row(
            "TEST-0002@0.1",
            "TEST-0002",
            "0.1",
            "PLANNED_NOT_CREATED",
        )
        path_rows = [self.materializer, future]
        collision = collision_row(
            path_rows,
            classification="SEQUENTIAL_REUSE",
            dependency_evidence="",
        )
        collision["same_sprint_pairs"] = ""

        self.assertTrue(
            self.decide(
                future,
                True,
                path_rows,
                collision,
                statuses={
                    "TEST-0001@A0.1": "NOT_STARTED",
                    "TEST-0002@0.1": "NOT_STARTED",
                },
                occurrences={
                    "TEST-0001@A0.1": ("TEST-0001", "A0.1"),
                    "TEST-0002@0.1": ("TEST-0002", "0.1"),
                },
                dependency_edges={},
                sprint_dependencies={
                    "A0.1": set(),
                    "A0.4": {"A0.1"},
                    "0.1": {"A0.4"},
                },
            )
        )

    def test_later_materializer_does_not_authorize_earlier_occurrence(self) -> None:
        earlier = file_row(
            "TEST-0001@0.1",
            "TEST-0001",
            "0.1",
            "PLANNED_NOT_CREATED",
        )
        later = file_row("TEST-0002@0.2", "TEST-0002", "0.2", "EXISTS")
        path_rows = [earlier, later]
        collision = collision_row(
            path_rows,
            classification="SEQUENTIAL_REUSE",
            dependency_evidence="",
        )
        collision["same_sprint_pairs"] = ""

        self.assertFalse(
            self.decide(
                earlier,
                True,
                path_rows,
                collision,
                statuses={
                    "TEST-0001@0.1": "NOT_STARTED",
                    "TEST-0002@0.2": "NOT_STARTED",
                },
                occurrences={
                    "TEST-0001@0.1": ("TEST-0001", "0.1"),
                    "TEST-0002@0.2": ("TEST-0002", "0.2"),
                },
                dependency_edges={},
                sprint_dependencies={"0.1": set(), "0.2": {"0.1"}},
            )
        )

    def test_unknown_or_noncanonical_states_fail_closed(self) -> None:
        for state in ("", "UNKNOWN", "ALIEN", None, "EXPECTED_FROM_PREDECESSOR"):
            with self.subTest(state=state):
                row = dict(self.future)
                row["existence_state"] = state
                self.assertFalse(
                    self.decide(row, False, self.path_rows, self.collision)
                )

    def test_missing_state_fails_closed(self) -> None:
        row = dict(self.future)
        del row["existence_state"]
        self.assertFalse(self.decide(row, False, self.path_rows, self.collision))

    def test_exists_and_planned_states_have_explicit_branches(self) -> None:
        self.assertTrue(
            self.decide(self.materializer, True, self.path_rows, self.collision)
        )
        self.assertFalse(
            self.decide(self.materializer, False, self.path_rows, self.collision)
        )
        self.assertTrue(
            self.decide(self.future, False, self.path_rows, self.collision)
        )

    def test_executed_future_occurrence_is_not_implicitly_accepted(self) -> None:
        statuses = dict(self.statuses)
        statuses[str(self.future["occurrence_id"])] = "DONE"
        self.assertFalse(
            self.decide(
                self.future,
                True,
                self.path_rows,
                self.collision,
                statuses=statuses,
            )
        )

    def test_collision_for_other_path_does_not_authorize_path(self) -> None:
        other_collision = collision_row(self.path_rows, path="/other.txt")
        self.assertFalse(
            self.decide(
                self.future,
                True,
                self.path_rows,
                other_collision,
            )
        )

    def test_decision_does_not_mutate_historical_inputs(self) -> None:
        inputs = (
            self.path_rows,
            self.collision,
            self.statuses,
            self.occurrences,
            self.dependency_edges,
            self.sprint_dependencies,
        )
        before = copy.deepcopy(inputs)
        self.assertTrue(self.decide(self.future, True, self.path_rows, self.collision))
        self.assertEqual(inputs, before)

    def test_malformed_collision_lists_fail_closed(self) -> None:
        mutations = {
            "duplicate occurrence": ("occurrence_ids", "TEST-0001@A0.1;TEST-0002@A0.1;TEST-0001@A0.1"),
            "duplicate issue": ("issue_ids", "TEST-0001;TEST-0002;TEST-0001"),
            "duplicate sprint": ("sprints", "A0.1;A0.1"),
            "empty participant": ("occurrence_ids", "TEST-0001@A0.1;;TEST-0002@A0.1"),
            "partial participant": ("issue_ids", "TEST-0001"),
            "unknown occurrence": ("occurrence_ids", "TEST-0001@A0.1;ALIEN@A0.1"),
        }
        for name, (field, value) in mutations.items():
            with self.subTest(name=name):
                candidate = dict(self.collision)
                candidate[field] = value
                self.assertFalse(
                    collision_row_is_valid(
                        candidate,
                        self.path_rows,  # type: ignore[arg-type]
                        self.occurrences,
                        self.dependency_edges,
                        self.sprint_dependencies,
                    )
                )

    def test_planned_row_must_be_the_exact_canonical_participant(self) -> None:
        self.assertTrue(
            planned_row_is_exact_participant(
                self.future,  # type: ignore[arg-type]
                self.path_rows,  # type: ignore[arg-type]
                self.collision,
                self.occurrences,
            )
        )

        external_copy = dict(self.future)
        self.assertFalse(
            planned_row_is_exact_participant(
                external_copy,  # type: ignore[arg-type]
                self.path_rows,  # type: ignore[arg-type]
                self.collision,
                self.occurrences,
            )
        )
        self.assertFalse(
            planned_row_is_exact_participant(
                self.future,  # type: ignore[arg-type]
                [self.materializer],  # type: ignore[list-item]
                self.collision,
                self.occurrences,
            )
        )
        self.assertFalse(
            planned_row_is_exact_participant(
                self.future,  # type: ignore[arg-type]
                [self.materializer, self.future, self.future],  # type: ignore[list-item]
                self.collision,
                self.occurrences,
            )
        )

        mutations = {
            "occurrence": ("occurrence_id", "ALIEN@A0.1"),
            "issue": ("issue_id", "TEST-9999"),
            "sprint": ("sprint", "0.1"),
            "path": ("path", "/other.txt"),
            "state": ("existence_state", "EXISTS"),
        }
        for name, (field, value) in mutations.items():
            with self.subTest(name=name):
                candidate = dict(self.future)
                candidate[field] = value
                self.assertFalse(
                    shared_planned_path_may_exist(
                        candidate,  # type: ignore[arg-type]
                        self.path_rows,  # type: ignore[arg-type]
                        self.collision,
                        self.statuses,
                        self.occurrences,
                        self.dependency_edges,
                        self.sprint_dependencies,
                    )
                )

    def test_multiple_materializers_fail_closed(self) -> None:
        first = file_row("TEST-0001@A0.1", "TEST-0001", "A0.1", "EXISTS")
        second = file_row("TEST-0002@A0.2", "TEST-0002", "A0.2", "EXISTS")
        future = file_row(
            "TEST-0003@0.1",
            "TEST-0003",
            "0.1",
            "PLANNED_NOT_CREATED",
        )
        path_rows = [first, second, future]
        collision = collision_row(
            path_rows,
            classification="SEQUENTIAL_REUSE",
            dependency_evidence="",
        )
        statuses = {
            "TEST-0001@A0.1": "NOT_STARTED",
            "TEST-0002@A0.2": "NOT_STARTED",
            "TEST-0003@0.1": "NOT_STARTED",
        }
        occurrences = {
            "TEST-0001@A0.1": ("TEST-0001", "A0.1"),
            "TEST-0002@A0.2": ("TEST-0002", "A0.2"),
            "TEST-0003@0.1": ("TEST-0003", "0.1"),
        }
        self.assertFalse(
            shared_planned_path_may_exist(
                future,  # type: ignore[arg-type]
                path_rows,  # type: ignore[arg-type]
                collision,
                statuses,
                occurrences,
                {},
                {
                    "A0.1": set(),
                    "A0.2": {"A0.1"},
                    "A0.4": {"A0.2"},
                    "0.1": {"A0.4"},
                },
            )
        )


CsvTransform = Callable[[list[dict[str, str]], list[str]], None]
RepositoryTransform = Callable[[Path], None]


class PhaseFFullValidatorMutationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.real_matrix_bytes = {
            relative: (ROOT / relative).read_bytes()
            for relative in NORMATIVE_MATRICES
        }
        cls.real_projection_bytes = (ROOT / PROJECTION).read_bytes()
        cls.template_temporary = tempfile.TemporaryDirectory()
        cls.template_root = Path(cls.template_temporary.name) / "repository"
        shutil.copytree(
            ROOT,
            cls.template_root,
            ignore=shutil.ignore_patterns(
                ".git",
                ".venv",
                "node_modules",
                "__pycache__",
                "*.pyc",
            ),
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.template_temporary.cleanup()
        for relative, expected in cls.real_matrix_bytes.items():
            if (ROOT / relative).read_bytes() != expected:
                raise AssertionError(f"real matrix changed: {relative}")
        if (ROOT / PROJECTION).read_bytes() != cls.real_projection_bytes:
            raise AssertionError("real Phase F projection changed")

    @staticmethod
    def detach(path: Path) -> None:
        content = path.read_bytes()
        path.unlink()
        path.write_bytes(content)

    @staticmethod
    def read_csv(path: Path) -> tuple[list[dict[str, str]], list[str]]:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            data = list(reader)
            if reader.fieldnames is None:
                raise AssertionError(f"missing CSV header: {path}")
            return data, list(reader.fieldnames)

    @staticmethod
    def write_csv(
        path: Path,
        data: list[dict[str, str]],
        fieldnames: list[str],
    ) -> None:
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(
                stream,
                fieldnames=fieldnames,
                lineterminator="\n",
            )
            writer.writeheader()
            writer.writerows(data)

    def csv_transform(
        self,
        relative: Path,
        transform: CsvTransform,
    ) -> RepositoryTransform:
        def apply(root: Path) -> None:
            path = root / relative
            self.detach(path)
            data, fieldnames = self.read_csv(path)
            transform(data, fieldnames)
            self.write_csv(path, data, fieldnames)

        return apply

    def transform_csv_at_root(
        self,
        root: Path,
        relative: Path,
        transform: CsvTransform,
    ) -> None:
        path = root / relative
        self.detach(path)
        data, fieldnames = self.read_csv(path)
        transform(data, fieldnames)
        self.write_csv(path, data, fieldnames)

    def run_repository(
        self,
        transform: RepositoryTransform | None = None,
    ) -> tuple[subprocess.CompletedProcess[str], bool]:
        temporary_parent: Path
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_parent = Path(temporary_directory)
            temporary_root = temporary_parent / "repository"
            shutil.copytree(
                self.template_root,
                temporary_root,
                copy_function=os.link,
            )
            self.detach(temporary_root / PROJECTION)
            if transform is not None:
                transform(temporary_root)
            completed = subprocess.run(
                [sys.executable, str(temporary_root / VALIDATOR)],
                cwd=temporary_root,
                capture_output=True,
                text=True,
                timeout=120,
            )
        return completed, not temporary_parent.exists()

    def assert_real_artifacts_unchanged(self) -> None:
        for relative, expected in self.real_matrix_bytes.items():
            self.assertEqual(
                (ROOT / relative).read_bytes(),
                expected,
                f"real matrix changed: {relative}",
            )
        self.assertEqual((ROOT / PROJECTION).read_bytes(), self.real_projection_bytes)

    def assert_mutation_fails(
        self,
        relative: Path,
        transform: CsvTransform,
        diagnostic: str,
    ) -> None:
        completed, removed = self.run_repository(
            self.csv_transform(relative, transform)
        )
        output = completed.stdout + completed.stderr
        self.assertEqual(completed.returncode, 1, output)
        self.assertIn(diagnostic, output)
        self.assertTrue(removed)
        self.assert_real_artifacts_unchanged()

    def assert_repository_transform_fails(
        self,
        transform: RepositoryTransform,
        diagnostic: str,
    ) -> None:
        completed, removed = self.run_repository(transform)
        output = completed.stdout + completed.stderr
        self.assertEqual(completed.returncode, 1, output)
        self.assertIn(diagnostic, output)
        self.assertTrue(removed)
        self.assert_real_artifacts_unchanged()

    @staticmethod
    def collision_for(
        data: list[dict[str, str]],
        path: str,
    ) -> dict[str, str]:
        return next(row for row in data if row["path"] == path)

    @staticmethod
    def file_rows_for(
        data: list[dict[str, str]],
        path: str,
    ) -> list[dict[str, str]]:
        return [row for row in data if row["path"] == path]

    @staticmethod
    def unique_delivery_row(data: list[dict[str, str]]) -> dict[str, str]:
        path_counts = Counter(
            row["path"] for row in data if row["plan_category"] == "DELIVERY"
        )
        return next(
            row
            for row in data
            if row["plan_category"] == "DELIVERY"
            and path_counts[row["path"]] == 1
            and row["existence_state"] == "PLANNED_NOT_CREATED"
        )

    def test_baseline_and_original_false_positive_regression_pass(self) -> None:
        completed, removed = self.run_repository()
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        payload = json.loads(completed.stdout)
        self.assertEqual(payload["status"], "PASS")
        self.assertEqual(payload["physical_file_plans"], 231)
        self.assertEqual(payload["canonical_file_plans"], 230)
        self.assertEqual(payload["supplemental_plans"], 1)
        self.assertEqual(payload["dependency_model"]["combined_cyclic_components"], 0)
        self.assertTrue(removed)
        phase_b_rows, _ = self.read_csv(ROOT / PHASE_B_DEPENDENCY_MATRIX)
        dependency_rows, _ = self.read_csv(ROOT / DEPENDENCY_MATRIX)
        expected_edges = {
            (row["issue_id"], dependency)
            for row in phase_b_rows
            for dependency in row["explicit_issue_dependencies"].split(";")
            if dependency
        }
        actual_edges = [
            (row["issue_id"], row["depends_on"])
            for row in dependency_rows
            if row["dependency_type"] == "PHASE_B_NORMATIVE"
        ]
        self.assertEqual(set(actual_edges), expected_edges)
        self.assertEqual(len(actual_edges), len(expected_edges))

        def materialized_codeowners(root: Path) -> None:
            matrix_path = root / FILE_MATRIX
            self.detach(matrix_path)
            data, fieldnames = self.read_csv(matrix_path)
            for row in data:
                if (
                    row["occurrence_id"] == "FOUND-0001@A0.1"
                    and row["path"] == "/CODEOWNERS"
                ):
                    row["existence_state"] = "EXISTS"
            self.write_csv(matrix_path, data, fieldnames)
            (root / "CODEOWNERS").write_text("* @platform-owner\n", encoding="utf-8")

        completed, removed = self.run_repository(materialized_codeowners)
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertTrue(removed)
        self.assert_real_artifacts_unchanged()

    def test_phase_b_normative_source_rows_fail_closed(self) -> None:
        def target(data: list[dict[str, str]]) -> dict[str, str]:
            return next(row for row in data if row["issue_id"] == "FOUND-0008")

        mutations: tuple[tuple[str, CsvTransform, str], ...] = (
            (
                "empty-issue",
                lambda data, fields: target(data).update({"issue_id": ""}),
                "Phase B dependency issue_id is empty",
            ),
            (
                "unknown-issue",
                lambda data, fields: target(data).update(
                    {"issue_id": "ALIEN-9999"}
                ),
                "Phase B dependency references unknown issue",
            ),
            (
                "empty-required-field",
                lambda data, fields: target(data).update({"sprints": ""}),
                "Phase B dependency FOUND-0008 sprints is empty",
            ),
            (
                "unknown-predecessor",
                lambda data, fields: target(data).update(
                    {"explicit_issue_dependencies": "ALIEN-9999"}
                ),
                "FOUND-0008->ALIEN-9999 references unknown issue",
            ),
            (
                "self-dependency",
                lambda data, fields: target(data).update(
                    {"explicit_issue_dependencies": "FOUND-0008"}
                ),
                "Phase B self dependency FOUND-0008",
            ),
            (
                "dependency-count",
                lambda data, fields: target(data).update(
                    {"explicit_dependency_count": "2"}
                ),
                "Phase B dependency count mismatch for FOUND-0008",
            ),
            (
                "dependency-basis",
                lambda data, fields: target(data).update(
                    {"dependency_basis": "SPRINT_GATE"}
                ),
                "Phase B dependency basis invalid for FOUND-0008",
            ),
            (
                "unknown-status",
                lambda data, fields: target(data).update(
                    {"unknown_dependency": "YES"}
                ),
                "Phase B unknown_dependency invalid for FOUND-0008",
            ),
            (
                "cycle-status",
                lambda data, fields: target(data).update(
                    {"cycle_status": "YES"}
                ),
                "Phase B cycle_status invalid for FOUND-0008",
            ),
        )
        for name, transform, diagnostic in mutations:
            with self.subTest(name=name):
                self.assert_mutation_fails(
                    PHASE_B_DEPENDENCY_MATRIX,
                    transform,
                    diagnostic,
                )

    def test_phase_b_normative_duplicate_and_conflicting_rows_fail(self) -> None:
        def target(data: list[dict[str, str]]) -> dict[str, str]:
            return next(row for row in data if row["issue_id"] == "FOUND-0008")

        def duplicate_identical(
            data: list[dict[str, str]], _: list[str]
        ) -> None:
            data.append(dict(target(data)))

        self.assert_mutation_fails(
            PHASE_B_DEPENDENCY_MATRIX,
            duplicate_identical,
            "duplicate Phase B dependency row identical",
        )

        def duplicate_conflicting(
            data: list[dict[str, str]], _: list[str]
        ) -> None:
            duplicate = dict(target(data))
            duplicate["explicit_issue_dependencies"] = "FOUND-0003"
            data.append(duplicate)

        self.assert_mutation_fails(
            PHASE_B_DEPENDENCY_MATRIX,
            duplicate_conflicting,
            "duplicate Phase B dependency row conflicting",
        )

    def test_normative_dependency_absent_from_phase_f_fails(self) -> None:
        def remove_normative_projection(root: Path) -> None:
            def issue_transform(
                data: list[dict[str, str]], _: list[str]
            ) -> None:
                next(
                    row for row in data if row["issue_id"] == "FOUND-0008"
                )["phase_b_explicit_dependencies"] = ""

            def occurrence_transform(
                data: list[dict[str, str]], _: list[str]
            ) -> None:
                next(
                    row
                    for row in data
                    if row["occurrence_id"] == "FOUND-0008@A0.1"
                )["phase_b_explicit_dependencies"] = ""

            def dependency_transform(
                data: list[dict[str, str]], _: list[str]
            ) -> None:
                data[:] = [
                    row
                    for row in data
                    if not (
                        row["issue_id"] == "FOUND-0008"
                        and row["depends_on"] == "FOUND-0001"
                    )
                ]

            self.transform_csv_at_root(root, ISSUE_MATRIX, issue_transform)
            self.transform_csv_at_root(
                root,
                OCCURRENCE_MATRIX,
                occurrence_transform,
            )
            self.transform_csv_at_root(
                root,
                DEPENDENCY_MATRIX,
                dependency_transform,
            )

        self.assert_repository_transform_fails(
            remove_normative_projection,
            (
                "Phase F issue projection diverges from Phase B normative "
                "dependency FOUND-0008->FOUND-0001"
            ),
        )

    def test_normative_dependency_reclassified_as_derived_fails(self) -> None:
        def reclassify_normative_projection(root: Path) -> None:
            def projection_transform(
                data: list[dict[str, str]], _: list[str]
            ) -> None:
                row = next(
                    item for item in data if item["issue_id"] == "FOUND-0008"
                )
                row["phase_b_explicit_dependencies"] = ""
                row["phase_f_derived_dependencies"] = "FOUND-0001"

            def dependency_transform(
                data: list[dict[str, str]], _: list[str]
            ) -> None:
                row = next(
                    item
                    for item in data
                    if item["issue_id"] == "FOUND-0008"
                    and item["depends_on"] == "FOUND-0001"
                )
                row["dependency_type"] = "PHASE_F_DERIVED_EXECUTION"
                row["basis"] = "reclassification mutation"

            self.transform_csv_at_root(root, ISSUE_MATRIX, projection_transform)
            self.transform_csv_at_root(
                root,
                OCCURRENCE_MATRIX,
                projection_transform,
            )
            self.transform_csv_at_root(
                root,
                DEPENDENCY_MATRIX,
                dependency_transform,
            )

        self.assert_repository_transform_fails(
            reclassify_normative_projection,
            (
                "Phase F derived dependency FOUND-0008->FOUND-0001 "
                "reclassifies or masks a Phase B normative dependency"
            ),
        )

    def test_normative_dependency_blocking_change_fails(self) -> None:
        def change_blocking(
            data: list[dict[str, str]], _: list[str]
        ) -> None:
            row = next(
                item
                for item in data
                if item["issue_id"] == "FOUND-0008"
                and item["depends_on"] == "FOUND-0001"
            )
            row["blocking"] = "NO"

        self.assert_mutation_fails(
            DEPENDENCY_MATRIX,
            change_blocking,
            "invalid dependency blocking 'NO'",
        )

    def test_incomplete_phase_f_dependency_projection_fails(self) -> None:
        cases = (
            (
                ISSUE_MATRIX,
                lambda data, fields: next(
                    row for row in data if row["issue_id"] == "FOUND-0008"
                ).update({"phase_b_explicit_dependencies": ""}),
                "Phase F issue projection diverges from Phase B normative dependency",
            ),
            (
                OCCURRENCE_MATRIX,
                lambda data, fields: next(
                    row
                    for row in data
                    if row["occurrence_id"] == "FOUND-0008@A0.1"
                ).update({"phase_b_explicit_dependencies": ""}),
                (
                    "Phase F occurrence projection diverges from Phase B "
                    "normative dependency"
                ),
            ),
            (
                DEPENDENCY_MATRIX,
                lambda data, fields: data.__setitem__(
                    slice(None),
                    [
                        row
                        for row in data
                        if not (
                            row["issue_id"] == "FOUND-0008"
                            and row["depends_on"] == "FOUND-0001"
                        )
                    ],
                ),
                "dependency matrix cardinality mismatch",
            ),
        )
        for relative, transform, diagnostic in cases:
            with self.subTest(relative=relative):
                self.assert_mutation_fails(relative, transform, diagnostic)

    def test_additional_nonconflicting_derived_dependency_passes(self) -> None:
        def add_derived_dependency(root: Path) -> None:
            edges, _ = self.read_csv(root / DEPENDENCY_MATRIX)
            donor = next(row for row in edges if row["issue_id"] == "FOUND-0011"
                         and row["depends_on"] == "FOUND-0001")
            requirements = json.loads(donor["requirements"])
            for binding in requirements:
                binding["blocked_occurrence"] = "FOUND-0012@A0.1"
            encoded = json.dumps(requirements, ensure_ascii=False, separators=(",", ":"))

            def projection_transform(
                data: list[dict[str, str]], _: list[str]
            ) -> None:
                row = next(row for row in data if row["issue_id"] == "FOUND-0012")
                row["phase_f_derived_dependencies"] = "FOUND-0001"
                if "derived_dependency_requirements" in row:
                    row["derived_dependency_requirements"] = encoded
                else:
                    previous = json.loads(row["dependency_requirements"])
                    row["dependency_requirements"] = json.dumps(
                        previous + requirements, ensure_ascii=False, separators=(",", ":")
                    )

            def dependency_transform(
                data: list[dict[str, str]], _: list[str]
            ) -> None:
                data.append({
                    "issue_id": "FOUND-0012", "depends_on": "FOUND-0001",
                    "dependency_type": "PHASE_F_DERIVED_EXECUTION",
                    "basis": "additional non-conflicting test edge", "blocking": "YES",
                    "requirements": encoded, "native_projectable": "YES",
                })

            self.transform_csv_at_root(root, ISSUE_MATRIX, projection_transform)
            self.transform_csv_at_root(root, OCCURRENCE_MATRIX, projection_transform)
            self.transform_csv_at_root(root, DEPENDENCY_MATRIX, dependency_transform)
            manifest_path = root / "manifest.json"
            self.detach(manifest_path)
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            for key in ("phase_f_derived_dependency_edges", "phase_f_dependency_edges",
                        "dependency_total_bindings"):
                manifest[key] += 1
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

        completed, removed = self.run_repository(add_derived_dependency)
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertEqual(json.loads(completed.stdout)["status"], "PASS")
        self.assertTrue(removed)
        self.assert_real_artifacts_unchanged()

    def test_normative_inversion_false_green_is_rejected_and_cascades(
        self,
    ) -> None:
        temporary_parent: Path
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_parent = Path(temporary_directory)
            temporary_root = temporary_parent / "repository"
            shutil.copytree(
                self.template_root,
                temporary_root,
                copy_function=os.link,
            )
            for projection in (
                PROJECTION,
                Path("10-audit") / "phase-g-validation.json",
                Path("10-audit") / "final-readiness-validation.json",
            ):
                self.detach(temporary_root / projection)

            def occurrence_inversion(
                data: list[dict[str, str]], _: list[str]
            ) -> None:
                next(
                    row
                    for row in data
                    if row["occurrence_id"] == "FOUND-0008@A0.1"
                )["phase_b_explicit_dependencies"] = ""
                next(
                    row
                    for row in data
                    if row["occurrence_id"] == "FOUND-0001@A0.1"
                )["phase_f_derived_dependencies"] = "FOUND-0008"

            def dependency_inversion(
                data: list[dict[str, str]], _: list[str]
            ) -> None:
                row = next(
                    item
                    for item in data
                    if item["issue_id"] == "FOUND-0008"
                    and item["depends_on"] == "FOUND-0001"
                )
                row.update(
                    {
                        "issue_id": "FOUND-0001",
                        "depends_on": "FOUND-0008",
                        "dependency_type": "PHASE_F_DERIVED_EXECUTION",
                        "basis": "reviewer inversion mutation",
                        "blocking": "YES",
                    }
                )

            def collision_inversion(
                data: list[dict[str, str]], _: list[str]
            ) -> None:
                old = "FOUND-0008->FOUND-0001[PHASE_B_NORMATIVE]"
                new = (
                    "FOUND-0001->FOUND-0008"
                    "[PHASE_F_DERIVED_EXECUTION]"
                )
                for path in ("/Makefile", "/pyproject.toml"):
                    row = self.collision_for(data, path)
                    row["dependency_evidence"] = row[
                        "dependency_evidence"
                    ].replace(old, new)

            self.transform_csv_at_root(
                temporary_root,
                OCCURRENCE_MATRIX,
                occurrence_inversion,
            )
            self.transform_csv_at_root(
                temporary_root,
                DEPENDENCY_MATRIX,
                dependency_inversion,
            )
            self.transform_csv_at_root(
                temporary_root,
                COLLISION_REGISTER,
                collision_inversion,
            )

            commands = (
                ("phase-f", VALIDATOR, ()),
                (
                    "phase-g",
                    Path("10-audit") / "validate_phase_g.py",
                    (),
                ),
                (
                    "readiness",
                    Path("10-audit") / "validate_final_readiness.py",
                    ("--check",),
                ),
            )
            results: dict[str, subprocess.CompletedProcess[str]] = {}
            for name, script, arguments in commands:
                results[name] = subprocess.run(
                    [
                        sys.executable,
                        str(temporary_root / script),
                        *arguments,
                    ],
                    cwd=temporary_root,
                    capture_output=True,
                    text=True,
                    timeout=240,
                )

            phase_f_output = (
                results["phase-f"].stdout + results["phase-f"].stderr
            )
            self.assertEqual(results["phase-f"].returncode, 1, phase_f_output)
            self.assertIn(
                (
                    "Phase F occurrence projection diverges from Phase B "
                    "normative dependency FOUND-0008->FOUND-0001"
                ),
                phase_f_output,
            )
            self.assertIn(
                (
                    "derived dependency FOUND-0001->FOUND-0008 conflicts "
                    "with Phase B normative dependency "
                    "FOUND-0008->FOUND-0001"
                ),
                phase_f_output,
            )
            self.assertEqual(results["phase-g"].returncode, 1)
            self.assertIn(
                "legacy validate_phase_f.py failed",
                results["phase-g"].stdout + results["phase-g"].stderr,
            )
            self.assertEqual(results["readiness"].returncode, 1)
            self.assertIn(
                "phase F is not clean PASS",
                results["readiness"].stdout + results["readiness"].stderr,
            )
        self.assertFalse(temporary_parent.exists())
        self.assert_real_artifacts_unchanged()

    def test_duplicate_collision_rows_and_ids_fail(self) -> None:
        cases: list[tuple[str, CsvTransform, str]] = []

        def identical(data: list[dict[str, str]], _: list[str]) -> None:
            data.append(dict(data[0]))

        cases.append(("identical", identical, "duplicate collision_id"))

        def conflicting(data: list[dict[str, str]], _: list[str]) -> None:
            duplicate = dict(data[0])
            duplicate["collision_id"] = "FCR-999"
            duplicate["classification"] = "OTHER"
            data.append(duplicate)

        cases.append(("conflicting", conflicting, "duplicate collision path"))

        def repeated_id_different_path(
            data: list[dict[str, str]], _: list[str]
        ) -> None:
            data[1]["collision_id"] = data[0]["collision_id"]

        cases.append(
            (
                "id-different-path",
                repeated_id_different_path,
                "duplicate collision_id",
            )
        )

        for name, transform, diagnostic in cases:
            with self.subTest(name=name):
                self.assert_mutation_fails(
                    COLLISION_REGISTER,
                    transform,
                    diagnostic,
                )

    def test_participant_duplicates_empty_and_partial_fail(self) -> None:
        cases = (
            ("occurrence_ids", "FOUND-0001@A0.1", "contains duplicates"),
            ("issue_ids", "FOUND-0001", "contains duplicates"),
            ("sprints", "A0.1", "contains duplicates"),
        )
        for field, token, diagnostic in cases:
            with self.subTest(field=field):
                def duplicate(
                    data: list[dict[str, str]],
                    _: list[str],
                    field: str = field,
                    token: str = token,
                ) -> None:
                    row = self.collision_for(data, "/CODEOWNERS")
                    row[field] = f"{row[field]};{token}"

                self.assert_mutation_fails(
                    COLLISION_REGISTER,
                    duplicate,
                    diagnostic,
                )

        def empty_participant(data: list[dict[str, str]], _: list[str]) -> None:
            row = self.collision_for(data, "/CODEOWNERS")
            row["occurrence_ids"] += ";"

        self.assert_mutation_fails(
            COLLISION_REGISTER,
            empty_participant,
            "contains empty participant",
        )

        def partial_duplicate(data: list[dict[str, str]], _: list[str]) -> None:
            row = self.collision_for(data, "/CODEOWNERS")
            row["occurrence_ids"] += ";FOUND-0001@A0.1"

        self.assert_mutation_fails(
            COLLISION_REGISTER,
            partial_duplicate,
            "contains duplicates",
        )

        def incompatible_cardinality(
            data: list[dict[str, str]], _: list[str]
        ) -> None:
            row = self.collision_for(data, "/CODEOWNERS")
            row["issue_ids"] = "FOUND-0001"

        self.assert_mutation_fails(
            COLLISION_REGISTER,
            incompatible_cardinality,
            "issue participants are not complete and exact",
        )

    def test_occurrence_issue_sprint_associations_fail(self) -> None:
        def select_occurrences(
            data: list[dict[str, str]],
            path: str,
            occurrence_ids: tuple[str, ...],
        ) -> dict[str, dict[str, str]]:
            rows = self.file_rows_for(data, path)
            selected: dict[str, dict[str, str]] = {}
            for occurrence_id in occurrence_ids:
                matches = [
                    row for row in rows if row["occurrence_id"] == occurrence_id
                ]
                self.assertEqual(
                    len(matches),
                    1,
                    f"expected one normative {path} row for {occurrence_id}",
                )
                selected[occurrence_id] = matches[0]
            return selected

        def unknown_occurrence(data: list[dict[str, str]], _: list[str]) -> None:
            selected = select_occurrences(
                data,
                "/CODEOWNERS",
                ("FOUND-0001@A0.1",),
            )
            selected["FOUND-0001@A0.1"]["occurrence_id"] = "ALIEN@A0.1"

        self.assert_mutation_fails(
            FILE_MATRIX,
            unknown_occurrence,
            "unknown occurrence",
        )

        def swapped_occurrences(data: list[dict[str, str]], _: list[str]) -> None:
            occurrence_ids = ("FOUND-0001@A0.1", "FOUND-0011@A0.1")
            selected = select_occurrences(data, "/CODEOWNERS", occurrence_ids)
            first = selected[occurrence_ids[0]]
            second = selected[occurrence_ids[1]]
            first["occurrence_id"], second["occurrence_id"] = (
                second["occurrence_id"],
                first["occurrence_id"],
            )

        self.assert_mutation_fails(
            FILE_MATRIX,
            swapped_occurrences,
            "issue mismatch",
        )

        def swapped_issues(data: list[dict[str, str]], _: list[str]) -> None:
            occurrence_ids = ("FOUND-0001@A0.1", "FOUND-0011@A0.1")
            selected = select_occurrences(data, "/CODEOWNERS", occurrence_ids)
            first = selected[occurrence_ids[0]]
            second = selected[occurrence_ids[1]]
            first["issue_id"], second["issue_id"] = (
                second["issue_id"],
                first["issue_id"],
            )

        self.assert_mutation_fails(FILE_MATRIX, swapped_issues, "issue mismatch")

        expected_occurrences = ("FOUND-0008@A0.1", "GEO-0001@0.1")

        def swap_known_sprints(
            data: list[dict[str, str]],
            _: list[str],
            *,
            reorder: bool,
        ) -> None:
            if reorder:
                data.reverse()
            selected = select_occurrences(data, "/package.json", expected_occurrences)
            first = selected[expected_occurrences[0]]
            second = selected[expected_occurrences[1]]
            original = (first["sprint"], second["sprint"])
            self.assertNotEqual(
                original[0],
                original[1],
                "selected normative occurrences must have distinct sprints",
            )
            first["sprint"], second["sprint"] = original[1], original[0]
            modified = (first["sprint"], second["sprint"])
            self.assertNotEqual(
                modified,
                original,
                "sprint mutation must modify the payload before validation",
            )

        for reordered in (False, True):
            with self.subTest(reordered=reordered):
                self.assert_mutation_fails(
                    FILE_MATRIX,
                    lambda data, fieldnames, reordered=reordered: swap_known_sprints(
                        data,
                        fieldnames,
                        reorder=reordered,
                    ),
                    "sprint mismatch",
                )

        collision_cases = (
            (
                "missing",
                "FOUND-0001@A0.1",
                "occurrence participants are not complete and exact",
            ),
            (
                "additional",
                "FOUND-0001@A0.1;FOUND-0011@A0.1;FOUND-0008@A0.1",
                "occurrence participants are not complete and exact",
            ),
        )
        for name, occurrence_ids, diagnostic in collision_cases:
            with self.subTest(name=name):
                def participants(
                    data: list[dict[str, str]],
                    _: list[str],
                    occurrence_ids: str = occurrence_ids,
                ) -> None:
                    row = self.collision_for(data, "/CODEOWNERS")
                    row["occurrence_ids"] = occurrence_ids

                self.assert_mutation_fails(
                    COLLISION_REGISTER,
                    participants,
                    diagnostic,
                )

    def test_sprint_dag_invalid_mutations_fail(self) -> None:
        def set_dependency(
            sprint: str,
            dependency: str,
        ) -> CsvTransform:
            def transform(data: list[dict[str, str]], _: list[str]) -> None:
                next(row for row in data if row["sprint"] == sprint)[
                    "depends_on"
                ] = dependency

            return transform

        def three_node_cycle(
            data: list[dict[str, str]], _: list[str]
        ) -> None:
            dependencies = {
                "A0.1": "A0.2",
                "A0.2": "A0.3",
                "A0.3": "A0.1",
            }
            for row in data:
                if row["sprint"] in dependencies:
                    row["depends_on"] = dependencies[row["sprint"]]

        cases = (
            (
                "simple-cycle",
                set_dependency("A0.1", "A0.2"),
                "sprint dependency cycle",
            ),
            (
                "three-node-cycle",
                three_node_cycle,
                "sprint dependency cycle",
            ),
            (
                "self-edge",
                set_dependency("A0.1", "A0.1"),
                "sprint self-edge",
            ),
            (
                "unknown-dependency",
                set_dependency("A0.1", "9.9"),
                "depends on unknown sprint",
            ),
            (
                "malformed-dependency",
                set_dependency("A0.1", "A0.2;"),
                "contains empty participant",
            ),
        )
        for name, transform, diagnostic in cases:
            with self.subTest(name=name):
                self.assert_mutation_fails(SPRINT_MATRIX, transform, diagnostic)

        def missing_node(data: list[dict[str, str]], _: list[str]) -> None:
            data[:] = [row for row in data if row["sprint"] != "A0.1"]

        self.assert_mutation_fails(
            SPRINT_MATRIX,
            missing_node,
            "depends on unknown sprint A0.1",
        )

        def duplicate_sprint(data: list[dict[str, str]], _: list[str]) -> None:
            data.append(dict(data[0]))

        self.assert_mutation_fails(
            SPRINT_MATRIX,
            duplicate_sprint,
            "duplicate sprint_id",
        )

        def empty_sprint(data: list[dict[str, str]], _: list[str]) -> None:
            data[0]["sprint"] = ""

        self.assert_mutation_fails(
            SPRINT_MATRIX,
            empty_sprint,
            "invalid sprint_id",
        )

        def malformed_sprint(data: list[dict[str, str]], _: list[str]) -> None:
            data[0]["sprint"] = "SPRINT-A0.1"

        self.assert_mutation_fails(
            SPRINT_MATRIX,
            malformed_sprint,
            "invalid sprint_id",
        )

    def test_cyclic_dag_failure_propagates_to_phase_g_and_readiness(self) -> None:
        temporary_parent: Path
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_parent = Path(temporary_directory)
            temporary_root = temporary_parent / "repository"
            shutil.copytree(
                self.template_root,
                temporary_root,
                copy_function=os.link,
            )
            self.detach(temporary_root / PROJECTION)
            sprint_path = temporary_root / SPRINT_MATRIX
            self.detach(sprint_path)
            data, fieldnames = self.read_csv(sprint_path)
            next(row for row in data if row["sprint"] == "A0.1")[
                "depends_on"
            ] = "A0.2"
            self.write_csv(sprint_path, data, fieldnames)

            commands = (
                ("phase-f", temporary_root / VALIDATOR, ()),
                (
                    "phase-g",
                    temporary_root / "10-audit" / "validate_phase_g.py",
                    (),
                ),
                (
                    "readiness",
                    temporary_root / "10-audit" / "validate_final_readiness.py",
                    ("--check",),
                ),
            )
            results: dict[str, subprocess.CompletedProcess[str]] = {}
            for name, script, arguments in commands:
                results[name] = subprocess.run(
                    [sys.executable, str(script), *arguments],
                    cwd=temporary_root,
                    capture_output=True,
                    text=True,
                    timeout=180,
                )

            self.assertEqual(results["phase-f"].returncode, 1)
            self.assertIn(
                "sprint dependency cycle",
                results["phase-f"].stdout + results["phase-f"].stderr,
            )
            self.assertEqual(results["phase-g"].returncode, 1)
            self.assertIn(
                "legacy validate_phase_f.py failed",
                results["phase-g"].stdout + results["phase-g"].stderr,
            )
            self.assertEqual(results["readiness"].returncode, 1)
            self.assertIn(
                "phase F is not clean PASS",
                results["readiness"].stdout + results["readiness"].stderr,
            )
        self.assertFalse(temporary_parent.exists())
        self.assert_real_artifacts_unchanged()

    def test_sprint_equality_and_unordered_topology_fail(self) -> None:
        def same_sprint_classified_as_sequential(
            data: list[dict[str, str]], _: list[str]
        ) -> None:
            row = self.collision_for(data, "/CODEOWNERS")
            row["classification"] = "SEQUENTIAL_REUSE"
            row["same_sprint_pairs"] = ""
            row["dependency_evidence"] = ""

        self.assert_mutation_fails(
            COLLISION_REGISTER,
            same_sprint_classified_as_sequential,
            "SEQUENTIAL_REUSE topology is incompatible",
        )

        def unordered_collision(root: Path) -> None:
            file_path = root / FILE_MATRIX
            collision_path = root / COLLISION_REGISTER
            self.detach(file_path)
            self.detach(collision_path)
            file_data, file_fields = self.read_csv(file_path)
            collision_data, collision_fields = self.read_csv(collision_path)
            left = next(
                row
                for row in file_data
                if row["occurrence_id"].endswith("@A0.2")
                and row["plan_category"] == "DELIVERY"
                and sum(item["path"] == row["path"] for item in file_data) == 1
            )
            right = next(
                row
                for row in file_data
                if row["occurrence_id"].endswith("@A0.3")
                and row["plan_category"] == "DELIVERY"
                and sum(item["path"] == row["path"] for item in file_data) == 1
            )
            left["path"] = "/unordered-lexical-path.txt"
            right["path"] = "/unordered-lexical-path.txt"
            collision_data.append(
                {
                    "collision_id": "FCR-999",
                    "path": "/unordered-lexical-path.txt",
                    "occurrence_ids": (
                        f"{left['occurrence_id']};{right['occurrence_id']}"
                    ),
                    "issue_ids": f"{left['issue_id']};{right['issue_id']}",
                    "sprints": "A0.2;A0.3",
                    "classification": "SEQUENTIAL_REUSE",
                    "same_sprint_pairs": "",
                    "dependency_evidence": "",
                    "serialization_owner": "Tech Lead",
                    "resolution": "Mutation fixture.",
                    "status": "RESOLVED",
                }
            )
            self.write_csv(file_path, file_data, file_fields)
            self.write_csv(collision_path, collision_data, collision_fields)

        completed, removed = self.run_repository(unordered_collision)
        output = completed.stdout + completed.stderr
        self.assertEqual(completed.returncode, 1, output)
        self.assertIn("SEQUENTIAL_REUSE topology is incompatible", output)
        self.assertTrue(removed)
        self.assert_real_artifacts_unchanged()

    def test_noncanonical_and_casefold_paths_fail(self) -> None:
        invalid_paths = (
            ("CODEOWNERS", "must start with /"),
            ("\\CODEOWNERS", "must start with /"),
            ("/dir\\file", "must use POSIX separators"),
            ("/./CODEOWNERS", "contains dot segment"),
            ("/a/../CODEOWNERS", "contains dot segment"),
            ("//CODEOWNERS", "contains repeated slash"),
            ("/a//b", "contains repeated slash"),
            ("/CODEOWNERS/", "without trailing slash"),
        )
        for invalid_path, diagnostic in invalid_paths:
            with self.subTest(path=invalid_path):
                def mutate_path(
                    data: list[dict[str, str]],
                    _: list[str],
                    invalid_path: str = invalid_path,
                ) -> None:
                    next(
                        row
                        for row in data
                        if row["occurrence_id"] == "FOUND-0002@A0.1"
                        and row["plan_category"] == "DELIVERY"
                    )["path"] = invalid_path

                self.assert_mutation_fails(
                    FILE_MATRIX,
                    mutate_path,
                    diagnostic,
                )

        def case_variant(data: list[dict[str, str]], _: list[str]) -> None:
            row = self.collision_for(data, "/CODEOWNERS")
            row["path"] = "/codeowners"

        self.assert_mutation_fails(
            COLLISION_REGISTER,
            case_variant,
            "case-fold path collision",
        )

        def different_collision_form(
            data: list[dict[str, str]], _: list[str]
        ) -> None:
            row = self.collision_for(data, "/CODEOWNERS")
            row["path"] = "/./CODEOWNERS"

        self.assert_mutation_fails(
            COLLISION_REGISTER,
            different_collision_form,
            "non-canonical path",
        )

    def test_windows_incompatible_paths_fail_in_full_validator(self) -> None:
        cases = (
            ("/CON", "Windows-reserved name 'CON'"),
            ("/CON.txt", "Windows-reserved name 'CON'"),
            ("/aux", "Windows-reserved name 'AUX'"),
            ("/aux.txt", "Windows-reserved name 'AUX'"),
            ("/COM1", "Windows-reserved name 'COM1'"),
            ("/LPT9.log", "Windows-reserved name 'LPT9'"),
            ("/a:b", "Windows-forbidden character ':'"),
            ("/a?b", "Windows-forbidden character '?'"),
            ("/a*b", "Windows-forbidden character '*'"),
            ("/a|b", "Windows-forbidden character '|'"),
            ('/a"b', "Windows-forbidden character '\\\"'"),
            ("/a\x1fb", "control character U+001F"),
        )
        for invalid_path, diagnostic in cases:
            with self.subTest(path=invalid_path):

                def mutate_path(
                    data: list[dict[str, str]],
                    _: list[str],
                    invalid_path: str = invalid_path,
                ) -> None:
                    self.unique_delivery_row(data)["path"] = invalid_path

                self.assert_mutation_fails(FILE_MATRIX, mutate_path, diagnostic)

        paired_cases = (
            ("/unsafe.", "ends with a dot"),
            ("/unsafe ", "ends with a space"),
        )
        for invalid_path, diagnostic in paired_cases:
            with self.subTest(path=invalid_path):

                def pair_with_safe_path(
                    data: list[dict[str, str]],
                    _: list[str],
                    invalid_path: str = invalid_path,
                ) -> None:
                    path_counts = Counter(
                        row["path"]
                        for row in data
                        if row["plan_category"] == "DELIVERY"
                    )
                    candidates = [
                        row
                        for row in data
                        if row["plan_category"] == "DELIVERY"
                        and path_counts[row["path"]] == 1
                        and row["existence_state"] == "PLANNED_NOT_CREATED"
                    ]
                    candidates[0]["path"] = "/unsafe"
                    candidates[1]["path"] = invalid_path

                self.assert_mutation_fails(
                    FILE_MATRIX,
                    pair_with_safe_path,
                    diagnostic,
                )

        def valid_equivalent(root: Path) -> None:
            data, _ = self.read_csv(root / FILE_MATRIX)
            previous_path = self.unique_delivery_row(data)["path"]
            replacement = "/safe/context.txt"

            def rename_file(data: list[dict[str, str]], _: list[str]) -> None:
                self.unique_delivery_row(data)["path"] = replacement

            def rename_binding(data: list[dict[str, str]], _: list[str]) -> None:
                for row in data:
                    for field in ("dependency_requirements",
                                  "derived_dependency_requirements", "requirements"):
                        if field not in row:
                            continue
                        bindings = json.loads(row[field])
                        for binding in bindings:
                            binding["required_artifact"] = [
                                replacement if path == previous_path else path
                                for path in binding["required_artifact"]
                            ]
                        row[field] = json.dumps(bindings, ensure_ascii=False,
                                                separators=(",", ":"))

            self.transform_csv_at_root(root, FILE_MATRIX, rename_file)
            for matrix in (PHASE_B_DEPENDENCY_MATRIX, ISSUE_MATRIX,
                           OCCURRENCE_MATRIX, DEPENDENCY_MATRIX):
                self.transform_csv_at_root(root, matrix, rename_binding)

        completed, removed = self.run_repository(valid_equivalent)
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertEqual(json.loads(completed.stdout)["status"], "PASS")
        self.assertTrue(removed)
        self.assert_real_artifacts_unchanged()

    def test_collision_ownership_and_resolution_are_mandatory(self) -> None:
        collision_cases = (
            (
                "empty-serialization-owner",
                "serialization_owner",
                "",
                "serialization_owner is empty",
            ),
            (
                "whitespace-serialization-owner",
                "serialization_owner",
                "   ",
                "serialization_owner contains non-canonical whitespace",
            ),
            ("empty-resolution", "resolution", "", "resolution is empty"),
            (
                "whitespace-resolution",
                "resolution",
                "   ",
                "resolution contains non-canonical whitespace",
            ),
        )
        for name, field, value, diagnostic in collision_cases:
            with self.subTest(name=name):

                def mutate_collision(
                    data: list[dict[str, str]],
                    _: list[str],
                    field: str = field,
                    value: str = value,
                ) -> None:
                    self.collision_for(data, "/CODEOWNERS")[field] = value

                self.assert_mutation_fails(
                    COLLISION_REGISTER,
                    mutate_collision,
                    diagnostic,
                )

        canonical_field_cases = (
            ("empty-collision-id", "collision_id", "", "empty collision_id"),
            ("empty-status", "status", "", "unknown collision status"),
            ("unknown-status", "status", "OPEN", "unknown collision status"),
        )
        for name, field, value, diagnostic in canonical_field_cases:
            with self.subTest(name=name):

                def mutate_canonical_field(
                    data: list[dict[str, str]],
                    _: list[str],
                    field: str = field,
                    value: str = value,
                ) -> None:
                    self.collision_for(data, "/CODEOWNERS")[field] = value

                self.assert_mutation_fails(
                    COLLISION_REGISTER,
                    mutate_canonical_field,
                    diagnostic,
                )

        owner_cases = (
            ("empty-owner", ""),
            ("whitespace-owner", "   "),
            ("invalid-owner-format", "Owner;Other"),
        )
        for name, owner in owner_cases:
            with self.subTest(name=name):

                def mutate_one_participant_owner(
                    data: list[dict[str, str]],
                    _: list[str],
                    owner: str = owner,
                ) -> None:
                    self.file_rows_for(data, "/CODEOWNERS")[0]["owner"] = owner

                self.assert_mutation_fails(
                    FILE_MATRIX,
                    mutate_one_participant_owner,
                    "owner",
                )

    def test_resolved_collision_without_description_fails_specifically(self) -> None:
        def remove_resolution(
            data: list[dict[str, str]], _: list[str]
        ) -> None:
            row = self.collision_for(data, "/CODEOWNERS")
            row["status"] = "RESOLVED"
            row["resolution"] = ""

        self.assert_mutation_fails(
            COLLISION_REGISTER,
            remove_resolution,
            "RESOLVED collision has empty resolution",
        )

    def test_multiple_materializers_fail_in_full_validator(self) -> None:
        def materialize_twice(root: Path) -> None:
            matrix_path = root / FILE_MATRIX
            self.detach(matrix_path)
            data, fieldnames = self.read_csv(matrix_path)
            shared_rows = self.file_rows_for(data, "/Makefile")
            shared_rows[0]["existence_state"] = "EXISTS"
            shared_rows[1]["existence_state"] = "EXISTS"
            shared_rows[1]["operation"] = "CREATE_OR_MODIFY"
            self.write_csv(matrix_path, data, fieldnames)
            (root / "Makefile").write_text("all:\n\t@echo test\n", encoding="utf-8")

        self.assert_repository_transform_fails(
            materialize_twice,
            "shared path has multiple materializers: /Makefile count=2",
        )

    def test_fictitious_collision_participant_fails_in_full_validator(self) -> None:
        def fictitious_participant(
            data: list[dict[str, str]], _: list[str]
        ) -> None:
            row = self.collision_for(data, "/CODEOWNERS")
            row["occurrence_ids"] = (
                "FOUND-0001@A0.1;FOUND-0011@A0.1;ALIEN-9999@A0.1"
            )

        self.assert_mutation_fails(
            COLLISION_REGISTER,
            fictitious_participant,
            "collision occurrence participants are not complete and exact",
        )

    def test_classification_and_dependency_evidence_policy(self) -> None:
        def mutate_codeowners(
            field: str,
            value: str,
        ) -> CsvTransform:
            def transform(data: list[dict[str, str]], _: list[str]) -> None:
                self.collision_for(data, "/CODEOWNERS")[field] = value

            return transform

        cases = (
            (
                "same-sprint-cross-sprint",
                lambda data, fields: self.collision_for(data, "/Makefile").update(
                    {"classification": "SERIALIZED_SAME_SPRINT"}
                ),
                "SERIALIZED_SAME_SPRINT topology is incompatible",
            ),
            (
                "cross-sprint-same-sprint",
                mutate_codeowners("classification", "SEQUENTIAL_REUSE"),
                "SEQUENTIAL_REUSE topology is incompatible",
            ),
            (
                "other",
                mutate_codeowners("classification", "OTHER"),
                "unknown collision classification",
            ),
            (
                "unrelated",
                mutate_codeowners("classification", "UNRELATED"),
                "unknown collision classification",
            ),
            (
                "extra-evidence",
                mutate_codeowners(
                    "dependency_evidence",
                    (
                        "FOUND-0011->FOUND-0001[PHASE_F_DERIVED_EXECUTION];"
                        "FOUND-0002->FOUND-0001[PHASE_B_NORMATIVE]"
                    ),
                ),
                "dependency_evidence is incomplete, extra, reversed, or non-direct",
            ),
            (
                "reverse-evidence",
                mutate_codeowners(
                    "dependency_evidence",
                    "FOUND-0001->FOUND-0011[PHASE_F_DERIVED_EXECUTION]",
                ),
                "dependency_evidence is incomplete, extra, reversed, or non-direct",
            ),
            (
                "malformed-evidence",
                mutate_codeowners(
                    "dependency_evidence",
                    "FOUND-0011=>FOUND-0001",
                ),
                "malformed dependency_evidence",
            ),
            (
                "other-participants",
                mutate_codeowners(
                    "dependency_evidence",
                    "FOUND-0002->FOUND-0001[PHASE_B_NORMATIVE]",
                ),
                "dependency_evidence is incomplete, extra, reversed, or non-direct",
            ),
            (
                "missing-evidence",
                mutate_codeowners("dependency_evidence", ""),
                "dependency_evidence is incomplete, extra, reversed, or non-direct",
            ),
            (
                "duplicate-evidence",
                mutate_codeowners(
                    "dependency_evidence",
                    (
                        "FOUND-0011->FOUND-0001[PHASE_F_DERIVED_EXECUTION];"
                        "FOUND-0011->FOUND-0001[PHASE_F_DERIVED_EXECUTION]"
                    ),
                ),
                "contains duplicates",
            ),
        )
        for name, transform, diagnostic in cases:
            with self.subTest(name=name):
                self.assert_mutation_fails(
                    COLLISION_REGISTER,
                    transform,
                    diagnostic,
                )

    def test_changing_only_classification_cannot_cross_semantic_boundaries(
        self,
    ) -> None:
        cases = (
            (
                "/05-contracts/schemas/audit-package.schema.json",
                "SEQUENTIAL_REUSE",
                "SEQUENTIAL_REUSE topology is incompatible",
            ),
            (
                "/tools/architecture/check_modularity.py",
                "MULTI_SPRINT_SAME_ISSUE",
                "MULTI_SPRINT_SAME_ISSUE topology is incompatible",
            ),
            (
                "/CODEOWNERS",
                "MIXED_SERIALIZED_AND_SEQUENTIAL_REUSE",
                "MIXED_SERIALIZED_AND_SEQUENTIAL_REUSE topology is incompatible",
            ),
            (
                "/Makefile",
                "SERIALIZED_SAME_SPRINT",
                "SERIALIZED_SAME_SPRINT topology is incompatible",
            ),
        )
        for path, classification, diagnostic in cases:
            with self.subTest(path=path, classification=classification):

                def change_only_classification(
                    data: list[dict[str, str]],
                    _: list[str],
                    path: str = path,
                    classification: str = classification,
                ) -> None:
                    self.collision_for(data, path)[
                        "classification"
                    ] = classification

                self.assert_mutation_fails(
                    COLLISION_REGISTER,
                    change_only_classification,
                    diagnostic,
                )

        for classification in ("", "OTHER", "UNRELATED"):
            with self.subTest(classification=classification):

                def invalid_classification(
                    data: list[dict[str, str]],
                    _: list[str],
                    classification: str = classification,
                ) -> None:
                    self.collision_for(data, "/CODEOWNERS")[
                        "classification"
                    ] = classification

                self.assert_mutation_fails(
                    COLLISION_REGISTER,
                    invalid_classification,
                    "unknown collision classification",
                )

    def test_dependency_rows_are_validated_before_indexing(self) -> None:
        def target(data: list[dict[str, str]]) -> dict[str, str]:
            return next(
                row
                for row in data
                if row["issue_id"] == "FOUND-0011"
                and row["depends_on"] == "FOUND-0001"
            )

        mutations: tuple[tuple[str, CsvTransform, str], ...] = (
            (
                "empty-origin",
                lambda data, fields: target(data).update({"issue_id": ""}),
                "dependency origin is empty",
            ),
            (
                "empty-destination",
                lambda data, fields: target(data).update({"depends_on": ""}),
                "dependency destination is empty",
            ),
            (
                "unknown-origin",
                lambda data, fields: target(data).update(
                    {"issue_id": "ALIEN-9999"}
                ),
                "unknown dependency origin",
            ),
            (
                "unknown-destination",
                lambda data, fields: target(data).update(
                    {"depends_on": "ALIEN-9999"}
                ),
                "unknown dependency destination",
            ),
            (
                "self-dependency",
                lambda data, fields: target(data).update(
                    {"depends_on": "FOUND-0011"}
                ),
                "self dependency FOUND-0011",
            ),
            (
                "empty-type",
                lambda data, fields: target(data).update({"dependency_type": ""}),
                "dependency type is empty",
            ),
            (
                "unknown-type",
                lambda data, fields: target(data).update(
                    {"dependency_type": "ALIEN"}
                ),
                "unknown dependency_type 'ALIEN'",
            ),
            (
                "wrong-canonical-type",
                lambda data, fields: target(data).update(
                    {"dependency_type": "PHASE_B_NORMATIVE"}
                ),
                "classification 'PHASE_B_NORMATIVE' is incompatible",
            ),
            (
                "empty-basis",
                lambda data, fields: target(data).update({"basis": ""}),
                "dependency basis is empty",
            ),
            (
                "empty-blocking",
                lambda data, fields: target(data).update({"blocking": ""}),
                "dependency blocking is empty",
            ),
            (
                "non-blocking",
                lambda data, fields: target(data).update({"blocking": "false"}),
                "invalid dependency blocking 'false'",
            ),
            (
                "unknown-blocking",
                lambda data, fields: target(data).update({"blocking": "MAYBE"}),
                "invalid dependency blocking 'MAYBE'",
            ),
        )
        for name, transform, diagnostic in mutations:
            with self.subTest(name=name):
                self.assert_mutation_fails(
                    DEPENDENCY_MATRIX,
                    transform,
                    diagnostic,
                )

        def duplicate_identical(
            data: list[dict[str, str]], _: list[str]
        ) -> None:
            data.append(dict(target(data)))

        self.assert_mutation_fails(
            DEPENDENCY_MATRIX,
            duplicate_identical,
            "duplicate dependency row identical",
        )

        def duplicate_conflicting(
            data: list[dict[str, str]], _: list[str]
        ) -> None:
            duplicate = dict(target(data))
            duplicate["basis"] = "conflicting mutation"
            data.append(duplicate)

        self.assert_mutation_fails(
            DEPENDENCY_MATRIX,
            duplicate_conflicting,
            "duplicate dependency row conflicting",
        )

        def additional_field(
            data: list[dict[str, str]], fieldnames: list[str]
        ) -> None:
            fieldnames.append("unexpected")
            data[0]["unexpected"] = "malformed"

        self.assert_mutation_fails(
            DEPENDENCY_MATRIX,
            additional_field,
            "CSV header mismatch",
        )

        def missing_row(data: list[dict[str, str]], _: list[str]) -> None:
            data.pop()

        self.assert_mutation_fails(
            DEPENDENCY_MATRIX,
            missing_row,
            "dependency matrix cardinality mismatch",
        )

    def test_dependency_evidence_requires_validated_blocking_participants(self) -> None:
        def alien_evidence(data: list[dict[str, str]], _: list[str]) -> None:
            self.collision_for(data, "/CODEOWNERS")[
                "dependency_evidence"
            ] = "FOUND-0011->FOUND-0001[ALIEN]"

        self.assert_mutation_fails(
            COLLISION_REGISTER,
            alien_evidence,
            "unknown dependency_evidence type 'ALIEN'",
        )

        def external_participant_evidence(
            data: list[dict[str, str]], _: list[str]
        ) -> None:
            self.collision_for(data, "/CODEOWNERS")[
                "dependency_evidence"
            ] = "FOUND-0002->FOUND-0001[PHASE_B_NORMATIVE]"

        self.assert_mutation_fails(
            COLLISION_REGISTER,
            external_participant_evidence,
            "dependency_evidence references external participant",
        )

        def nonblocking_authorization(
            data: list[dict[str, str]], _: list[str]
        ) -> None:
            row = next(
                item
                for item in data
                if item["issue_id"] == "FOUND-0011"
                and item["depends_on"] == "FOUND-0001"
            )
            row["blocking"] = "false"

        self.assert_mutation_fails(
            DEPENDENCY_MATRIX,
            nonblocking_authorization,
            "only explicit YES may authorize serialization",
        )

    def test_transitive_issue_evidence_does_not_replace_direct_edge(self) -> None:
        def remove_direct_edge(data: list[dict[str, str]], _: list[str]) -> None:
            data[:] = [
                row
                for row in data
                if not (
                    row["issue_id"] == "FOUND-0011"
                    and row["depends_on"] == "FOUND-0001"
                )
            ]
            data.append(
                {
                    "issue_id": "FOUND-0011",
                    "depends_on": "FOUND-0002",
                    "dependency_type": "PHASE_F_DERIVED_EXECUTION",
                    "basis": "mutation fixture",
                    "blocking": "YES",
                }
            )

        self.assert_mutation_fails(
            DEPENDENCY_MATRIX,
            remove_direct_edge,
            "non-direct",
        )

    def test_occurrence_requirements_projection_cannot_be_removed(self) -> None:
        def remove_binding(data: list[dict[str, str]], _: list[str]) -> None:
            row = next(r for r in data if r["occurrence_id"] == "GEO-1003@1.9")
            row["dependency_requirements"] = "[]"
        self.assert_mutation_fails(
            OCCURRENCE_MATRIX, remove_binding, "occurrence requirements projection drift"
        )

    def test_native_projection_cannot_force_later_closure(self) -> None:
        def force_native(data: list[dict[str, str]], _: list[str]) -> None:
            row = next(r for r in data if r["issue_id"] == "GEO-1003"
                       and r["depends_on"] == "GEO-0801")
            row["native_projectable"] = "YES"
        self.assert_mutation_fails(
            DEPENDENCY_MATRIX, force_native, "dependency requirements projection drift"
        )

    def test_cli_import_and_projection_contract(self) -> None:
        before_bytes = (ROOT / PROJECTION).read_bytes()
        before_mtime = (ROOT / PROJECTION).stat().st_mtime_ns
        code = (
            "import sys;"
            f"sys.path.insert(0, {str(AUDIT)!r});"
            "import validate_phase_f"
        )
        completed = subprocess.run(
            [sys.executable, "-c", code],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=120,
        )
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertEqual(completed.stdout, "")
        self.assertEqual(completed.stderr, "")
        self.assertEqual((ROOT / PROJECTION).read_bytes(), before_bytes)
        self.assertEqual((ROOT / PROJECTION).stat().st_mtime_ns, before_mtime)

        completed, removed = self.run_repository()
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        payload = json.loads(completed.stdout)
        self.assertEqual(payload["status"], "PASS")
        self.assertTrue(removed)
        self.assert_real_artifacts_unchanged()

    def test_import_has_no_csv_io_traversal_writes_or_cwd_dependency(self) -> None:
        code = f"""
import pathlib
import sys

def denied(*args, **kwargs):
    raise AssertionError("filesystem orchestration attempted during import")

pathlib.Path.open = denied
pathlib.Path.read_text = denied
pathlib.Path.read_bytes = denied
pathlib.Path.write_text = denied
pathlib.Path.write_bytes = denied
pathlib.Path.glob = denied
pathlib.Path.rglob = denied
sys.path.insert(0, {str(AUDIT)!r})
import validate_phase_f
assert callable(validate_phase_f.main)
assert callable(validate_phase_f.validate_repository)
"""
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_root = Path(temporary_directory)
            environment = dict(os.environ)
            environment["PYTHONDONTWRITEBYTECODE"] = "1"
            completed = subprocess.run(
                [sys.executable, "-c", code],
                cwd=temporary_root,
                env=environment,
                capture_output=True,
                text=True,
                timeout=120,
            )
        self.assertFalse(temporary_root.exists())
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertEqual(completed.stdout, "")
        self.assertEqual(completed.stderr, "")
        self.assert_real_artifacts_unchanged()


if __name__ == "__main__":
    unittest.main()
