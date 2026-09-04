from __future__ import annotations

import copy
import csv
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "10-audit"))
from occurrence_dependencies import (
    ISSUE_CLOSURE, OCCURRENCE_EVIDENCE, dependency_satisfied, native_projectable,
    plan_identity, ready, repository_model, validate_model,
)


def fixture():
    occurrences = [
        {"occurrence_id": "GEO-0001@0.1", "issue_id": "GEO-0001", "sprint": "0.1",
         "closure_authority": "NO", "role": "ENABLING_SLICE"},
        {"occurrence_id": "GEO-0001@0.2", "issue_id": "GEO-0001", "sprint": "0.2",
         "closure_authority": "YES", "role": "IMPLEMENTATION_OWNER"},
        {"occurrence_id": "GEO-0002@0.1", "issue_id": "GEO-0002", "sprint": "0.1",
         "closure_authority": "YES", "role": "IMPLEMENTATION_OWNER"},
    ]
    requirement = {
        "depends_on": "GEO-0001", "blocked_occurrence": "GEO-0002@0.1",
        "required_blocker_occurrence": "GEO-0001@0.1",
        "dependency_mode": OCCURRENCE_EVIDENCE,
        "required_capability": "approved capability", "required_artifact": ["/artifact.json"],
        "satisfaction_evidence": ["/review.json"], "native_projectable": "NO",
    }
    relations = [{
        "issue_id": "GEO-0002", "depends_on": "GEO-0001",
        "dependency_type": "PHASE_B_NORMATIVE", "requirements": [requirement],
        "native_projectable": "NO",
    }]
    files = [
        {"occurrence_id": "GEO-0001@0.1", "plan_category": "DELIVERY", "path": "/artifact.json"},
        {"occurrence_id": "GEO-0001@0.1", "plan_category": "EVIDENCE", "path": "/review.json"},
        {"occurrence_id": "GEO-0001@0.2", "plan_category": "DELIVERY", "path": "/final.json"},
        {"occurrence_id": "GEO-0001@0.2", "plan_category": "EVIDENCE", "path": "/final-review.json"},
    ]
    return occurrences, [{"sprint": "0.1", "depends_on": ""},
                         {"sprint": "0.2", "depends_on": "0.1"}], relations, files


class OccurrenceDependencyTests(unittest.TestCase):
    def setUp(self):
        self.inputs = fixture()
        self.requirement = self.inputs[2][0]["requirements"][0]

    def assert_invalid(self, fragment):
        result = validate_model(*self.inputs)
        self.assertTrue(result["errors"])
        self.assertIn(fragment, "\n".join(result["errors"]))

    def test_enabling_evidence_with_producer_open(self):
        self.assertEqual(validate_model(*self.inputs)["errors"], [])
        self.assertTrue(dependency_satisfied(
            self.requirement, {"/review.json": "GEO-0001@0.1"}, set(),
            {"GEO-0001": "GEO-0001@0.2"},
        ))
        self.assertEqual(self.inputs[0][1]["closure_authority"], "YES")

    def test_issue_closure_requires_closed_issue_and_closure_evidence(self):
        self.inputs[0][-1].update(occurrence_id="GEO-0002@0.2", sprint="0.2")
        self.requirement.update(
            blocked_occurrence="GEO-0002@0.2", required_blocker_occurrence="GEO-0001@0.2",
            dependency_mode=ISSUE_CLOSURE, required_artifact=["/final.json"],
            satisfaction_evidence=["/final-review.json"], native_projectable="YES",
        )
        self.inputs[2][0]["native_projectable"] = "YES"
        self.assertEqual(validate_model(*self.inputs)["errors"], [])
        evidence = {"/final-review.json": "GEO-0001@0.2"}
        closure = {"GEO-0001": "GEO-0001@0.2"}
        self.assertFalse(dependency_satisfied(self.requirement, evidence, set(), closure))
        self.assertTrue(dependency_satisfied(self.requirement, evidence, {"GEO-0001"}, closure))
        self.assertFalse(dependency_satisfied(self.requirement, {}, {"GEO-0001"}, closure))
        self.assertFalse(dependency_satisfied(self.requirement, evidence, {"GEO-0001"}, {}))

    def test_nonexistent_producer_occurrence(self):
        self.requirement["required_blocker_occurrence"] = "GEO-0001@9.9"
        self.assert_invalid("does not exist")

    def test_future_producer_and_composed_gate_cycle(self):
        self.requirement["required_blocker_occurrence"] = "GEO-0001@0.2"
        self.requirement["required_artifact"] = ["/final.json"]
        self.requirement["satisfaction_evidence"] = ["/final-review.json"]
        result = validate_model(*self.inputs)
        self.assertEqual(result["issue_cycles"], 0)
        self.assertEqual(result["occurrence_cycles"], 0)
        self.assertEqual(result["sprint_cycles"], 0)
        self.assertGreater(result["combined_cyclic_components"], 0)
        self.assertEqual(result["producer_later_incompatible_bindings"], 1)

    def test_missing_or_undeclared_evidence_and_capability(self):
        original = copy.deepcopy(self.requirement)
        for field, value in (
            ("satisfaction_evidence", []), ("satisfaction_evidence", ["/elsewhere.json"]),
            ("required_artifact", []), ("required_artifact", ["/other.json"]),
            ("required_capability", ""),
        ):
            with self.subTest(field=field, value=value):
                self.requirement.clear()
                self.requirement.update(original)
                self.requirement[field] = value
                self.assert_invalid("missing")

    def test_evidence_for_different_occurrence_is_not_satisfaction(self):
        self.assertFalse(dependency_satisfied(
            self.requirement, {"/review.json": "GEO-0001@0.2"},
            {"GEO-0001"}, {"GEO-0001": "GEO-0001@0.2"},
        ))

    def test_enabling_is_not_closure(self):
        self.requirement["dependency_mode"] = ISSUE_CLOSURE
        self.assert_invalid("closure authority differs")
        self.inputs[0][0]["closure_authority"] = "YES"
        self.assert_invalid("exactly one closure authority")
        self.inputs[0][1]["closure_authority"] = "NO"
        self.assert_invalid("enabling slice confused")

    def test_explicit_closure_condition_on_evidence_is_rejected(self):
        self.requirement["requires_issue_closed"] = True
        self.assert_invalid("binding fields mismatch")
        self.assertFalse(dependency_satisfied(
            self.requirement, {"/review.json": "GEO-0001@0.1"}, set(), {}
        ))

    def test_native_blocker_cannot_delay_slice(self):
        self.requirement["native_projectable"] = "YES"
        self.inputs[2][0]["native_projectable"] = "YES"
        self.assert_invalid("native projection")

    def test_late_only_closure_cannot_block_entire_consumer(self):
        self.requirement["dependency_mode"] = ISSUE_CLOSURE
        self.assertFalse(native_projectable(
            [self.requirement], {"GEO-0002@0.1", "GEO-0002@0.2"}
        ))

    def test_issue_occurrence_and_sprint_cycles(self):
        self.inputs[2].append({
            "issue_id": "GEO-0001", "depends_on": "GEO-0002",
            "dependency_type": "PHASE_B_NORMATIVE", "native_projectable": "NO",
            "requirements": [dict(self.requirement, depends_on="GEO-0002",
                                 blocked_occurrence="GEO-0001@0.1",
                                 required_blocker_occurrence="GEO-0002@0.1")],
        })
        result = validate_model(*self.inputs)
        self.assertGreater(result["issue_cycles"], 0)
        self.assertGreater(result["occurrence_cycles"], 0)
        self.inputs[1][0]["depends_on"] = "0.2"
        self.assertGreater(validate_model(*self.inputs)["sprint_cycles"], 0)

    def test_ready_is_not_dependency_unblocked(self):
        parameters = dict(dependencies_satisfied=True, issue_open=True,
                          occurrence_sprint="0.2", authorized_sprint="0.1",
                          gates_satisfied=True, explicit_status="Backlog",
                          execution_authorized=True)
        self.assertFalse(ready(**parameters))
        parameters["authorized_sprint"] = "0.2"
        self.assertTrue(ready(**parameters))
        for field, value in (("issue_open", False), ("gates_satisfied", False),
                             ("dependencies_satisfied", False),
                             ("explicit_status", "Blocked"),
                             ("explicit_status", "In Review"),
                             ("execution_authorized", False)):
            with self.subTest(field=field, value=value):
                self.assertFalse(ready(**dict(parameters, **{field: value})))


class FilePlanIdentityTests(unittest.TestCase):
    def setUp(self):
        self.plans = {"GEO-3205.md": "# Plano de arquivos — GEO-3205\n"}
        self.supplement = (
            "---\nplan_kind: SUPPLEMENTAL\ncanonical_owner_issue: GEO-3205\n---\n"
            "# Supplemental file plan — GEO-3205\n"
        )

    def test_supplement_is_not_another_canonical_issue(self):
        self.plans["GEO-3205-occurrence-dependency-semantics.md"] = self.supplement
        result = plan_identity(self.plans, {"GEO-3205"})
        self.assertEqual(result, dict(physical_file_plans=2, canonical_file_plans=1,
                                    supplemental_plans=1, errors=[]))

    def test_canonical_without_identity(self):
        self.plans["GEO-3205.md"] = "# A plan without canonical identity\n"
        self.assertTrue(plan_identity(self.plans, {"GEO-3205"})["errors"])

    def test_duplicate_canonical_identity(self):
        self.plans["GEO-3205-copy.md"] = self.plans["GEO-3205.md"]
        self.assertTrue(plan_identity(self.plans, {"GEO-3205"})["errors"])
        self.plans["GEO-3205-copy.md"] = self.supplement + self.plans["GEO-3205.md"]
        self.assertTrue(plan_identity(self.plans, {"GEO-3205"})["errors"])

    def test_supplement_cannot_replace_canonical(self):
        self.assertTrue(plan_identity(
            {"GEO-3205-supplement.md": self.supplement}, {"GEO-3205"}
        )["errors"])

    def test_mismatched_name_metadata_or_h1(self):
        for text in ("# Plano de arquivos — GEO-0001\n",
                     self.supplement + "# Plano de arquivos — GEO-3205\n"):
            self.assertTrue(plan_identity({"GEO-3205.md": text}, {"GEO-3205"})["errors"])
        self.plans["GEO-3205-supplement.md"] = self.supplement.replace("GEO-3205", "GEO-0001")
        self.assertTrue(plan_identity(self.plans, {"GEO-3205"})["errors"])


class ApprovedRepositoryBindingsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def rows(name):
            with (ROOT / "10-audit" / name).open(encoding="utf-8-sig", newline="") as stream:
                return list(csv.DictReader(stream))
        cls.occurrences = rows("PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv")
        cls.sprints = rows("PHASE_B_SPRINT_MATRIX.csv")
        cls.files = rows("PHASE_F_FILE_PLAN_MATRIX.csv")
        cls.relations = rows("PHASE_F_DEPENDENCY_MATRIX.csv")
        for row in cls.relations:
            row["requirements"] = json.loads(row["requirements"])

    def test_counts_and_temporal_graphs(self):
        result = repository_model(ROOT)
        self.assertEqual(result["errors"], [])
        expected = dict(normative_relations=80, issue_closure_relations=79,
                        occurrence_evidence_relations=1, native_projectable_normative=79,
                        derived_relations=304, total_pairs=384, total_bindings=408,
                        issue_closure_bindings=402, occurrence_evidence_bindings=6)
        for key, count in expected.items():
            self.assertEqual(result[key], count, key)
        for key in ("issue_cycles", "all_pair_cycles", "occurrence_cycles", "sprint_cycles",
                    "combined_cyclic_components", "producer_later_incompatible_bindings"):
            self.assertEqual(result[key], 0, key)

    def test_exact_approved_evidence_bindings(self):
        actual = {(q["blocked_occurrence"], q["required_blocker_occurrence"])
                  for r in self.relations for q in r["requirements"]
                  if q["dependency_mode"] == OCCURRENCE_EVIDENCE}
        self.assertEqual(actual, {
            ("GEO-0201@0.1", "GEO-0005@0.1"), ("GEO-0201@0.2", "GEO-0005@0.1"),
            ("GEO-1003@1.9", "GEO-0801@1.9"), ("GEO-2907@2.11", "GEO-2902@2.11"),
            ("GEO-2403@2.9", "GEO-2406@2.2"), ("GEO-2805@2.2", "GEO-2304@1.11"),
        })

    def test_mask_slice_satisfied_while_producer_open(self):
        relation = next(r for r in self.relations
                        if (r["issue_id"], r["depends_on"]) == ("GEO-1003", "GEO-0801"))
        q = relation["requirements"][0]
        self.assertEqual(q["satisfaction_evidence"], [
            "/10-audit/evidence/GEO-0801/1.9/review.json",
            "/10-audit/evidence/GEO-0801/1.9/mask-plan-conformance.json",
        ])
        evidence = {path: "GEO-0801@1.9" for path in q["satisfaction_evidence"]}
        self.assertTrue(dependency_satisfied(q, evidence, set(), {"GEO-0801": "GEO-0801@2.3"}))
        evidence.pop(q["satisfaction_evidence"][1])
        self.assertFalse(dependency_satisfied(q, evidence, set(), {}))

    def test_dp01_through_dp06_placement_and_provenance(self):
        by_pair = {(r["issue_id"], r["depends_on"]): r for r in self.relations}
        self.assertEqual([r["sprint"] for r in self.occurrences if r["issue_id"] == "GEO-3205"], ["3.2"])
        q = by_pair["GEO-3205", "GEO-2002"]["requirements"][0]
        self.assertEqual((q["dependency_mode"], q["required_blocker_occurrence"]), (ISSUE_CLOSURE, "GEO-2002@3.2"))
        for pair in (("GEO-2803", "GEO-2304"), ("GEO-1007", "GEO-0105"),
                     ("GEO-2705", "GEO-2303"), ("GEO-2805", "GEO-2802")):
            self.assertNotIn(pair, by_pair)
        self.assertEqual(by_pair["GEO-2805", "GEO-2304"]["dependency_type"], "PHASE_F_DERIVED_EXECUTION")
        for producer in ("GEO-0501", "GEO-0503", "GEO-0505", "GEO-2302"):
            self.assertEqual({q["blocked_occurrence"] for q in by_pair["GEO-2705", producer]["requirements"]}, {"GEO-2705@1.11"})
        for pair, occurrence in (
            (("GEO-0005", "GEO-0003"), "GEO-0005@0.3"),
            (("GEO-2907", "GEO-2901"), "GEO-2907@3.4"),
        ):
            self.assertEqual({q["blocked_occurrence"] for q in by_pair[pair]["requirements"]}, {occurrence})
        for consumer, producer, occurrence in (
            ("GEO-0201", "GEO-0005", "GEO-0201@1.2"),
            ("GEO-2907", "GEO-2902", "GEO-2907@3.4"),
        ):
            later = next(q for q in by_pair[consumer, producer]["requirements"] if q["blocked_occurrence"] == occurrence)
            self.assertEqual(later["dependency_mode"], ISSUE_CLOSURE)

    def test_each_original_temporal_regression_fails_composition(self):
        cases = [
            ("GEO-1007@0.2", "GEO-0105@1.1"),
            *[("GEO-2705@0.2", producer + "@" + sprint)
              for producer, sprint in (("GEO-0501", "1.5"), ("GEO-0503", "1.5"),
                                       ("GEO-0505", "1.5"), ("GEO-2302", "1.11"),
                                       ("GEO-2303", "2.8"))],
            ("GEO-2705@1.11", "GEO-2303@2.8"),
            ("GEO-2805@2.2", "GEO-2802@2.10"),
        ]
        for consumer, producer in cases:
            with self.subTest(consumer=consumer, producer=producer):
                relations = copy.deepcopy(self.relations)
                c, p = consumer.split("@")[0], producer.split("@")[0]
                q = dict(depends_on=p, blocked_occurrence=consumer,
                         required_blocker_occurrence=producer, dependency_mode=ISSUE_CLOSURE,
                         required_capability="restored incompatible prerequisite",
                         required_artifact=[r["path"] for r in self.files
                                            if r["occurrence_id"] == producer and r["plan_category"] == "DELIVERY"],
                         satisfaction_evidence=[r["path"] for r in self.files
                                                if r["occurrence_id"] == producer and r["plan_category"] == "EVIDENCE"],
                         native_projectable="NO")
                relation = next((r for r in relations if (r["issue_id"], r["depends_on"]) == (c, p)), None)
                if relation:
                    relation["requirements"].append(q)
                else:
                    relations.append(dict(issue_id=c, depends_on=p, dependency_type="PHASE_F_DERIVED_EXECUTION",
                                          requirements=[q], native_projectable="NO"))
                result = validate_model(self.occurrences, self.sprints, relations, self.files)
                self.assertGreater(result["combined_cyclic_components"], 0)
                self.assertGreater(result["producer_later_incompatible_bindings"], 0)

    def test_repository_canonical_plan_identity(self):
        plans = {p.name: p.read_text(encoding="utf-8")
                 for p in (ROOT / "08-delivery/file-plans").glob("*.md")}
        result = plan_identity(plans, {r["issue_id"] for r in self.occurrences})
        self.assertEqual(result, dict(physical_file_plans=231, canonical_file_plans=230,
                                    supplemental_plans=1, errors=[]))


if __name__ == "__main__":
    unittest.main()
