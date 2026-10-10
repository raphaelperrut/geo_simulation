"""Pure unit tests; an optional integration test uses local, untracked snapshots."""
import copy
import csv
import json
import os
import tempfile
import unittest
import zipfile
from pathlib import Path
from build_and_simulate import apply_plan, rollback_plan, build, simulate


def fixture():
    items = [
        {"id": "PVTI_1", "canonical ID": "GEO-0001", "status": "Backlog", "closure Sprint": "0.1"},
        {"id": "PVTI_2", "canonical ID": "FOUND-0001", "status": "Done", "closure Sprint": "A0.1"},
        {"id": "PVTI_other", "canonical ID": "", "status": "Backlog"},
    ]
    plan = [
        {"project_item_id": "PVTI_1", "expected_closure_sprint": "0.1", "expected_status": "Backlog", "delivery_sprint_proposed": "SPRINT-001", "functional_epic_proposed": "EPIC-001-05"},
        {"project_item_id": "PVTI_2", "expected_closure_sprint": "A0.1", "expected_status": "Done", "delivery_sprint_proposed": "SPRINT-001", "functional_epic_proposed": "EPIC-001-01"},
    ]
    return items, plan


class SimulatorTests(unittest.TestCase):
    def test_idempotence_and_rollback(self):
        items, plan = fixture()
        result = simulate(items, plan)
        self.assertTrue(result["idempotent_second_apply_noop"])
        self.assertTrue(result["rollback_exact_state_restored"])
        self.assertEqual(result["github_write_operations"], 0)

    def test_actual_second_application_is_noop(self):
        items, plan = fixture()
        state = {x["id"]: dict(x) for x in items}
        original = copy.deepcopy(state)
        first = apply_plan(state, plan)
        self.assertEqual(len(first), 2)
        self.assertEqual(apply_plan(state, plan), [])
        rollback_plan(state, first)
        self.assertEqual(state, original)

    def test_rollback_conflict_refuses_overwrite(self):
        items, plan = fixture()
        state = {x["id"]: dict(x) for x in items}
        journal = apply_plan(state, plan)
        state["PVTI_1"]["delivery Sprint"] = "SPRINT-999"
        with self.assertRaisesRegex(ValueError, "Rollback conflict"):
            rollback_plan(state, journal)
        self.assertEqual(state["PVTI_1"]["delivery Sprint"], "SPRINT-999")

    def test_conflicting_preexisting_value_rejected(self):
        items, plan = fixture()
        state = {x["id"]: dict(x) for x in items}
        apply_plan(state, plan)
        state["PVTI_1"]["functional Epic"] = "EPIC-OTHER"
        with self.assertRaises(ValueError):
            apply_plan(state, plan)

    def test_stale_closure(self):
        items, plan = fixture()
        items[0]["closure Sprint"] = "9.9"
        with self.assertRaises(ValueError):
            simulate(items, plan)

    def test_stale_status(self):
        items, plan = fixture()
        items[0]["status"] = "Blocked"
        with self.assertRaises(ValueError):
            simulate(items, plan)

    def test_existing_field(self):
        items, plan = fixture()
        items[0]["delivery Sprint"] = "SPRINT-999"
        with self.assertRaises(ValueError):
            simulate(items, plan)

    def test_unknown_item(self):
        items, plan = fixture()
        plan[0]["project_item_id"] = "UNKNOWN"
        with self.assertRaises(ValueError):
            simulate(items, plan)

    def test_no_mutation_of_input(self):
        items, plan = fixture()
        before = copy.deepcopy(items)
        simulate(items, plan)
        self.assertEqual(items, before)

    def test_tracked_mapping_adapter_without_private_snapshot(self):
        # Synthetic Project inventory generated from the committed CSV.
        mapping = Path(__file__).resolve().parents[2] / "10-audit" / "ROADMAP_CONSOLIDATION_ISSUE_MAPPING_PROPOSAL_2026-10.csv"
        with mapping.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 230)
        fake_items = []
        for n, row in enumerate(rows):
            closure = row["closure_authority"].split("@")[1].split(" -> ")[0] if "@" in row["closure_authority"] else row["legacy_sprints"].split(";")[-1]
            fake_items.append({"id": f"PVTI_FAKE_{n}", "canonical ID": row["canonical_id"],
                               "status": "Backlog", "closure Sprint": closure})
        with tempfile.TemporaryDirectory() as temp:
            snapshot = Path(temp) / "inventory.zip"
            with zipfile.ZipFile(snapshot, "w") as archive:
                archive.writestr("project.json", json.dumps({"number": 2, "title": "Geo Simulation — Delivery"}))
                archive.writestr("items.json", json.dumps({"items": fake_items}))
            _, items, plan = build(snapshot, mapping)
            result = simulate(items, plan)
            self.assertEqual((result["planned_items"], result["distinct_epics"], result["distinct_sprints"]), (230, 30, 12))
            self.assertEqual(result["github_write_operations"], 0)

    @unittest.skipUnless(os.getenv("GEO_PROJECT_INVENTORY") and os.getenv("GEO_SEMANTIC_MAPPING"), "no local Project snapshot provided")
    def test_snapshot(self):
        _, items, plan = build(os.environ["GEO_PROJECT_INVENTORY"], os.environ["GEO_SEMANTIC_MAPPING"])
        self.assertEqual((len(items), len(plan)), (253, 230))
        self.assertEqual((simulate(items, plan)["distinct_epics"]), 30)


if __name__ == "__main__":
    unittest.main()
