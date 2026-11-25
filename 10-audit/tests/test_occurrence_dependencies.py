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
    CONTRACT_AND_EVIDENCE_GATE, CONTRACT_AND_INTEGRATION_GATE, CONTRACT_GATE_NO_FULL_CLOSURE,
    GATE_MODES, ISSUE_CLOSURE, OCCURRENCE_EVIDENCE, dependency_satisfied, native_projectable,
    plan_identity, ready, repository_model, validate_model, validate_beta_scope,
    BETA_ACCEPTANCE, BETA_ORACLES,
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
        expected = dict(normative_relations=81, issue_closure_relations=80,
                        occurrence_evidence_relations=1, native_projectable_normative=80,
                        derived_relations=304, total_pairs=385, total_bindings=409,
                        issue_closure_bindings=385, occurrence_evidence_bindings=6,
                        contract_gate_no_full_closure_bindings=6,
                        contract_and_evidence_gate_bindings=2,
                        contract_and_integration_gate_bindings=10)
        for key, count in expected.items():
            self.assertEqual(result[key], count, key)
        for key in ("issue_cycles", "all_pair_cycles", "occurrence_cycles", "sprint_cycles",
                    "combined_cyclic_components", "producer_later_incompatible_bindings"):
            self.assertEqual(result[key], 0, key)

    def test_foun_0057_exact_gate_inventory(self):
        gates = {}
        for r in self.relations:
            for q in r["requirements"]:
                if q["dependency_mode"] in GATE_MODES:
                    self.assertEqual(r["dependency_type"], "PHASE_F_DERIVED_EXECUTION")
                    self.assertEqual((r["native_projectable"], q["native_projectable"]), ("NO", "NO"))
                    gates[(q["blocked_occurrence"], q["required_blocker_occurrence"])] = q["dependency_mode"]
        self.assertEqual(len(gates), 18)
        self.assertEqual(len({(r["issue_id"], r["depends_on"]) for r in self.relations
                              for q in r["requirements"] if q["dependency_mode"] in GATE_MODES}), 17)
        self.assertEqual({m: list(gates.values()).count(m) for m in GATE_MODES},
                         {CONTRACT_GATE_NO_FULL_CLOSURE: 6, CONTRACT_AND_EVIDENCE_GATE: 2,
                          CONTRACT_AND_INTEGRATION_GATE: 10})
        self.assertEqual(gates[("GEO-0801@1.9", "GEO-0703@1.7")], CONTRACT_GATE_NO_FULL_CLOSURE)
        self.assertEqual(gates[("GEO-0801@2.3", "GEO-0703@1.7")], CONTRACT_GATE_NO_FULL_CLOSURE)
        self.assertEqual(gates[("GEO-1005@2.2", "GEO-1001@1.9")], CONTRACT_AND_EVIDENCE_GATE)
        self.assertEqual(gates[("GEO-1502@3.1", "GEO-1001@1.9")], CONTRACT_AND_INTEGRATION_GATE)

    def _gate_target(self, relations):
        return next(r for r in relations if (r["issue_id"], r["depends_on"]) == ("GEO-1502", "GEO-1001"))

    def test_foun_0057_false_native_projection_unknown_mode_and_missing_evidence(self):
        for mutation in ("native", "unknown", "evidence"):
            with self.subTest(mutation=mutation):
                relations = copy.deepcopy(self.relations)
                r = self._gate_target(relations)
                q = r["requirements"][0]
                if mutation == "native":
                    r["native_projectable"] = q["native_projectable"] = "YES"
                    expected = "native projection"
                elif mutation == "unknown":
                    q["dependency_mode"] = "CONTRACT_MAYBE_GATE"
                    expected = "invalid dependency mode"
                else:
                    q["satisfaction_evidence"] = ["/10-audit/evidence/missing/review.json"]
                    expected = "satisfaction_evidence"
                errors = validate_model(self.occurrences, self.sprints, relations, self.files)["errors"]
                self.assertIn(expected, "\n".join(errors))

    def test_foun_0057_gates_need_verified_evidence_and_are_not_closure(self):
        q = next(q for r in self.relations for q in r["requirements"]
                 if q["dependency_mode"] == CONTRACT_AND_INTEGRATION_GATE)
        self.assertFalse(native_projectable([q], [q["blocked_occurrence"]]))
        evidence = {path: q["required_blocker_occurrence"] for path in q["satisfaction_evidence"]}
        self.assertTrue(dependency_satisfied(q, evidence, set(), {}))
        self.assertFalse(dependency_satisfied(q, {}, {q["depends_on"]},
                                              {q["depends_on"]: q["required_blocker_occurrence"]}))
        wrong = {path: "GEO-9999@9.9" for path in q["satisfaction_evidence"]}
        self.assertFalse(dependency_satisfied(q, wrong, set(), {}))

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


class BetaCorrectionRegressionTests(unittest.TestCase):
    setUpClass = classmethod(ApprovedRepositoryBindingsTests.setUpClass.__func__)

    def beta_inputs(self):
        def rows(name):
            with (ROOT / "10-audit" / name).open(encoding="utf-8-sig", newline="") as stream:
                return list(csv.DictReader(stream))
        paths = [
            *[f"08-delivery/{kind}/{issue}.md" for issue in BETA_ACCEPTANCE
              for kind in ("issues", "file-plans", "test-plans")],
            "08-delivery/sprints/sprint-1-12-beta-mvp-correcao-de-blockers-e-remocao-de-mocks.md",
            "10-audit/phase-f-reviews/sprint-1-12-beta-mvp-correcao-de-blockers-e-remocao-de-mocks.md",
        ]
        return (copy.deepcopy(self.occurrences), copy.deepcopy(self.relations),
                rows("PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv"),
                rows("PHASE_F_CRITERIA_TEST_MATRIX.csv"),
                {p: (ROOT / p).read_text(encoding="utf-8") for p in paths})

    def test_approved_scope_and_data_fixtures(self):
        inputs = self.beta_inputs()
        self.assertEqual(validate_beta_scope(*inputs), [])
        for oracle in BETA_ORACLES.values():
            self.assertIn("fixtures são somente dados de teste", oracle)

    def test_benchmark_missing_binding_mode_occurrence_and_native(self):
        for mutation in ("missing", "mode", "occurrence", "native"):
            with self.subTest(mutation=mutation):
                relations = copy.deepcopy(self.relations)
                r = next(r for r in relations if (r["issue_id"], r["depends_on"]) == ("GEO-1403", "GEO-2702"))
                if mutation == "missing":
                    relations.remove(r)
                elif mutation == "mode":
                    r["requirements"][0]["dependency_mode"] = OCCURRENCE_EVIDENCE
                    r["native_projectable"] = r["requirements"][0]["native_projectable"] = "NO"
                elif mutation == "occurrence":
                    r["requirements"][0]["required_blocker_occurrence"] = "GEO-2702@2.6"
                else:
                    r["native_projectable"] = r["requirements"][0]["native_projectable"] = "NO"
                errors = validate_model(self.occurrences, self.sprints, relations, self.files)["errors"]
                self.assertIn("F-01:", "\n".join(errors))

    def test_beta_cannot_restore_vectorization_or_analysis(self):
        for issue, criterion in (
            ("GEO-3002", "edição, segmentação, vetorização, análise e exportação testadas."),
            ("GEO-3102", "IA real, storage real, banco real, tiles reais, export real e análise real."),
        ):
            for source_index in (2, 3):
                with self.subTest(issue=issue, source=source_index):
                    inputs = self.beta_inputs()
                    row = next(r for r in inputs[source_index] if r["criterion_id"] == "AC-" + issue + "-FR-01")
                    row["criterion_text"] = criterion
                    self.assertIn("acceptance/oracle scope regression", "\n".join(validate_beta_scope(*inputs)))
            inputs = self.beta_inputs()
            path = "08-delivery/issues/" + issue + ".md"
            inputs[4][path] = inputs[4][path].replace("- [ ] " + BETA_ACCEPTANCE[issue], "- [ ] " + criterion)
            self.assertIn("canonical beta scope regression", "\n".join(validate_beta_scope(*inputs)))

    def test_each_derived_binding_cannot_restore_future_obligation(self):
        for consumer, producer in (("GEO-3004", "GEO-3002"), ("GEO-3101", "GEO-3002"),
                                   ("GEO-3103", "GEO-3102"), ("GEO-3104", "GEO-3102")):
            with self.subTest(consumer=consumer):
                inputs = self.beta_inputs()
                row = next(r for r in inputs[1] if (r["issue_id"], r["depends_on"]) == (consumer, producer))
                row["requirements"][0]["required_capability"] = "vetorização e Analysis real obrigatórias no beta"
                self.assertIn("derived beta scope regression", "\n".join(validate_beta_scope(*inputs)))

    def test_mock_fake_fixture_substitution_and_future_pass_are_rejected(self):
        # These mutate the documentary oracle; they are not runtime test evidence.
        for issue in BETA_ACCEPTANCE:
            for bad in ("mock satisfaz capability beta real", "fake satisfaz capability beta real",
                        "fixture substitui implementação beta", "Analysis futura fora do beta recebe PASS"):
                for source_index, field in ((2, "oracle"), (3, "canonical_oracle")):
                    with self.subTest(issue=issue, bad=bad, source=source_index):
                        inputs = self.beta_inputs()
                        row = next(r for r in inputs[source_index] if r["criterion_id"] == "AC-" + issue + "-FR-01")
                        row[field] += " " + bad
                        self.assertIn("acceptance/oracle scope regression", "\n".join(validate_beta_scope(*inputs)))

    def test_no_critical_mocks_rule_cannot_be_removed(self):
        inputs = self.beta_inputs()
        for path in inputs[4]:
            if "/sprint-1-12-" in path:
                inputs[4][path] = inputs[4][path].replace("não recebem implementação falsa nem PASS", "recebem PASS")
        self.assertIn("Sprint beta scope/mocks rule drift", "\n".join(validate_beta_scope(*inputs)))

    def test_forbidden_beta_reverse_dependency_creates_cycle(self):
        relations = copy.deepcopy(self.relations)
        producer = "GEO-3102@1.12"
        q = dict(depends_on="GEO-3102", blocked_occurrence="GEO-3002@1.12",
                 required_blocker_occurrence=producer, dependency_mode=ISSUE_CLOSURE,
                 required_capability=BETA_ACCEPTANCE["GEO-3102"],
                 required_artifact=[r["path"] for r in self.files if r["occurrence_id"] == producer and r["plan_category"] == "DELIVERY"],
                 satisfaction_evidence=[r["path"] for r in self.files if r["occurrence_id"] == producer and r["plan_category"] == "EVIDENCE"],
                 native_projectable="YES")
        relations.append(dict(issue_id="GEO-3002", depends_on="GEO-3102",
                              dependency_type="PHASE_B_NORMATIVE",
                              requirements=[q], native_projectable="YES"))
        result = validate_model(self.occurrences, self.sprints, relations, self.files)
        for key in ("all_pair_cycles", "occurrence_cycles", "combined_cyclic_components"):
            self.assertGreater(result[key], 0, key)
        inputs = self.beta_inputs()
        inputs[1].append(relations[-1])
        self.assertIn("unapproved beta prerequisite", "\n".join(validate_beta_scope(*inputs)))


if __name__ == "__main__":
    unittest.main()
