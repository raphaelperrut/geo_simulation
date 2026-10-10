"""Offline-only Project v2 migration simulator. No network code or write operations."""
import argparse
import csv
import hashlib
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

EPIC_CODES = {
 "001": ["01", "02", "03", "04", "05"],
 "002": ["01", "02"], "003": ["01", "02"], "004": ["01", "02"],
 "005": ["01", "02"], "006": ["01", "02", "03"],
 "007": ["01", "02", "03"], "008": ["01", "02"],
 "009": ["01", "02"], "010": ["01", "02"],
 "011": ["01", "02", "03"], "012": ["01", "02"],
}
EPICS = {f"{s}-{e}" for s, parts in EPIC_CODES.items() for e in parts}


def load_inventory(path):
    with zipfile.ZipFile(path) as archive:
        project = json.loads(archive.read("project.json").decode("utf-8-sig"))
        items = json.loads(archive.read("items.json").decode("utf-8-sig"))["items"]
    return project, items


def build(inventory, mapping):
    project, items = load_inventory(inventory)
    if project.get("number") != 2 or "Geo Simulation" not in project.get("title", ""):
        raise ValueError("Incorrect Project v2 snapshot")
    canonical = [v for v in items if re.fullmatch(r"(FOUND|GEO)-\d{4}", v.get("canonical ID", ""))]
    indexed = {v["canonical ID"]: v for v in canonical}
    with open(mapping, encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(canonical) != len(indexed) or len(rows) != len({r["canonical_id"] for r in rows}) or set(indexed) != {r["canonical_id"] for r in rows} or len(rows) != 230:
        raise ValueError("Canonical identity mismatch")
    if "proposed_primary_epic" in rows[0]:
        # Convert the tracked normative candidate matrix to the same read-only plan.
        # CSV DictReader preserves quoted legacy occurrence lists.
        rows = [{
            "canonical_id": r["canonical_id"],
            "project_item_id": indexed[r["canonical_id"]]["id"],
            "closure_sprint_immutable": indexed[r["canonical_id"]]["closure Sprint"],
            "current_status": indexed[r["canonical_id"]]["status"],
            "delivery_sprint_candidate": r["proposed_primary_epic"].removeprefix("EPIC-CAND-")[:3],
            "functional_epic_candidate": r["proposed_primary_epic"],
        } for r in rows]
    plan = []
    for row in rows:
        item = indexed[row["canonical_id"]]
        for key, expected in [("id", row["project_item_id"]), ("closure Sprint", row["closure_sprint_immutable"]), ("status", row["current_status"])]:
            if item.get(key) != expected:
                raise ValueError(f"Stale {key}: {row['canonical_id']}")
        sprint = row["delivery_sprint_candidate"]
        epic = row["functional_epic_candidate"].removeprefix("EPIC-CAND-")
        if not re.fullmatch(r"00[1-9]|01[0-2]", sprint) or epic not in EPICS or not epic.startswith(sprint + "-"):
            raise ValueError(f"Invalid sprint/epic: {row['canonical_id']}")
        plan.append({"project_item_id": item["id"], "canonical_id": row["canonical_id"],
                     "expected_closure_sprint": item["closure Sprint"], "expected_status": item["status"],
                     "delivery_sprint_proposed": "SPRINT-" + sprint,
                     "functional_epic_proposed": "EPIC-" + epic, "mutation_allowed": False})
    if {p["functional_epic_proposed"] for p in plan} != {"EPIC-" + x for x in EPICS}:
        raise ValueError("Not all 30 outcome epics populated")
    return project, items, plan


def apply_plan(state, plan):
    """Idempotent in-memory application. Return a journal of actual changes only."""
    journal = []
    for change in plan:
        key = change["project_item_id"]
        item = state.get(key)
        if item is None:
            raise ValueError("Unknown Project item")
        if item.get("closure Sprint") != change["expected_closure_sprint"] or item.get("status") != change["expected_status"]:
            raise ValueError("Stale Project item state")
        expected = {"delivery Sprint": change["delivery_sprint_proposed"],
                    "functional Epic": change["functional_epic_proposed"]}
        present = [field in item for field in expected]
        if all(present):
            if any(item[field] != val for field, val in expected.items()):
                raise ValueError("Conflicting preexisting target field")
            continue  # a genuine second application performs no writes
        if any(present):
            raise ValueError("Partially populated target fields")
        item.update(expected)
        journal.append((key, expected))
    return journal


def rollback_plan(state, journal):
    """Reverse only our exact values; stop on concurrent edits, never clobber."""
    for key, written in reversed(journal):
        item = state.get(key)
        if item is None or any(item.get(field) != val for field, val in written.items()):
            raise ValueError("Rollback conflict")
        for field in written:
            del item[field]


def simulate(items, plan):
    """Apply twice and roll back the first application in isolated memory."""
    state = {item["id"]: dict(item) for item in items}
    if len(state) != len(items):
        raise ValueError("Duplicate Project item IDs")
    original = {key: dict(value) for key, value in state.items()}
    journal = apply_plan(state, plan)
    if len(journal) != len(plan):
        raise AssertionError("First application did not write all planned items")
    second_journal = apply_plan(state, plan)
    if second_journal:
        raise AssertionError("Second application was not a no-op")
    rollback_plan(state, journal)
    if state != original:
        raise AssertionError("Rollback did not restore original state")
    original_canon = [v for v in original.values() if re.fullmatch(r"(FOUND|GEO)-\\d{4}", v.get("canonical ID", ""))]
    return {"project_items": len(items), "planned_items": len(plan),
            "distinct_sprints": len({p["delivery_sprint_proposed"] for p in plan}),
            "distinct_epics": len({p["functional_epic_proposed"] for p in plan}),
            "idempotent_second_apply_noop": True, "rollback_exact_state_restored": True,
            "original_statuses": dict(Counter(v["status"] for v in original_canon)),
            "github_write_operations": 0, "status": "PASS_OFFLINE_ONLY"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", required=True)
    parser.add_argument("--mapping", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    project, items, plan = build(args.inventory, args.mapping)
    result = simulate(items, plan)
    result.update({"project_number": project["number"],
                   "inventory_sha256": hashlib.sha256(Path(args.inventory).read_bytes()).hexdigest(),
                   "mapping_sha256": hashlib.sha256(Path(args.mapping).read_bytes()).hexdigest()})
    target = Path(args.output)
    target.mkdir(parents=True, exist_ok=True)
    (target / "simulation_result.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    (target / "proposed_mutations.json").write_text(json.dumps({"warning": "NOT AN API PAYLOAD", "rows": plan}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
