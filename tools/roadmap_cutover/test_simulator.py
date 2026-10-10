"""Pure unit tests; an optional integration test uses local, untracked snapshots."""
import copy
import os
import unittest
from build_and_simulate import build, simulate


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

    @unittest.skipUnless(os.getenv("GEO_PROJECT_INVENTORY") and os.getenv("GEO_SEMANTIC_MAPPING"), "no local Project snapshot provided")
    def test_snapshot(self):
        _, items, plan = build(os.environ["GEO_PROJECT_INVENTORY"], os.environ["GEO_SEMANTIC_MAPPING"])
        self.assertEqual((len(items), len(plan)), (253, 230))
        self.assertEqual((simulate(items, plan)["distinct_epics"]), 30)


if __name__ == "__main__":
    unittest.main()
