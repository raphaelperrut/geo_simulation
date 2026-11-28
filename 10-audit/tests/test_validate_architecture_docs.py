from __future__ import annotations

import contextlib
import csv
import io
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "10-audit"))
import validate_architecture_docs as vad  # noqa: E402

DERIVED = (*vad.CSV_FILES, vad.OCCURRENCE_PY, vad.ATTESTATION, vad.PHASE_F_JSON, vad.CONFIG)


def local_errors(root: Path, links: bool = False) -> list[str]:
    """Doctor errors for the partial fixture tree (no traceability, links only on request)."""
    skipped = ("traceability",) if links else ("traceability", "broken link")
    return [e for e in vad.check(root) if not e.startswith(skipped)]


def snapshot(root: Path) -> dict[str, bytes]:
    return {name: (root / "10-audit" / name).read_bytes() for name in DERIVED}


def rows_of(root: Path, name: str) -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO((root / "10-audit" / name).read_text(encoding="utf-8"), newline="")))


class ArchitectureDoctorTest(unittest.TestCase):
    template: Path
    _tmp: tempfile.TemporaryDirectory[str]

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        cls.template = Path(cls._tmp.name) / "template"
        (cls.template / "10-audit").mkdir(parents=True)
        for path in (ROOT / "10-audit").iterdir():
            if path.is_file():
                shutil.copy2(path, cls.template / "10-audit" / path.name)
        for sub in ("issues", "file-plans", "test-plans"):
            shutil.copytree(ROOT / "08-delivery" / sub, cls.template / "08-delivery" / sub)
        shutil.copy2(ROOT / "AGENTS.md", cls.template / "AGENTS.md")
        shutil.copy2(ROOT / "manifest.json", cls.template / "manifest.json")

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def make_root(self) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name) / "repo"
        shutil.copytree(self.template, root)
        return root

    def test_repository_records_are_in_sync(self) -> None:
        self.assertEqual(vad.check(ROOT), [])

    def test_sync_is_idempotent(self) -> None:
        root = self.make_root()
        vad.sync(root)
        first = snapshot(root)
        self.assertEqual(vad.sync(root), [])
        self.assertEqual(snapshot(root), first)
        self.assertEqual(local_errors(root), [])

    def test_check_does_not_write(self) -> None:
        root = self.make_root()
        edited = root / "08-delivery" / "file-plans" / "FOUND-0054.md"
        edited.write_text(edited.read_text(encoding="utf-8").replace("| QA/Architect |", "| QA |"), encoding="utf-8")
        before = snapshot(root)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(vad.main(["--check", "--root", str(root)]), 1)
        self.assertEqual(snapshot(root), before)

    def test_delivery_line_change_diverges_then_sync_reconciles(self) -> None:
        root = self.make_root()
        vad.sync(root)
        plan = root / "08-delivery" / "file-plans" / "FOUND-0054.md"
        text = plan.read_text(encoding="utf-8")
        self.assertIn("| QA/Architect | `EXISTS`", text)
        plan.write_text(text.replace("| QA/Architect | `EXISTS`", "| PLATFORM | `EXISTS`"), encoding="utf-8")
        errors = local_errors(root)
        self.assertTrue(any("PHASE_F_FILE_PLAN_MATRIX.csv" in e for e in errors), errors)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(vad.main(["--check", "--root", str(root)]), 1)
        vad.sync(root)
        self.assertEqual(local_errors(root), [])
        row = next(r for r in rows_of(root, vad.FILE_PLAN_MATRIX) if r["path"] == "/10-audit/validate_architecture_docs.py"
                   and r["issue_id"] == "FOUND-0054")
        self.assertEqual(row["owner"], "PLATFORM")
        self.assertEqual(vad.sync(root), [])

    def test_occurrence_status_follows_issue_not_started_to_done(self) -> None:
        root = self.make_root()
        vad.sync(root)
        name = vad.OCCURRENCE_REVIEW
        rows = rows_of(root, name)
        target = next(r for r in rows if r["occurrence_id"] == "GEO-0005@0.3")
        self.assertEqual(target["implementation_status"], "DONE")
        target["implementation_status"] = "NOT_STARTED"
        headers = list(rows[0])
        (root / "10-audit" / name).write_bytes(vad.render_csv(headers, rows))
        errors = local_errors(root)
        self.assertTrue(any(name in e for e in errors), errors)
        vad.sync(root)
        synced = next(r for r in rows_of(root, name) if r["occurrence_id"] == "GEO-0005@0.3")
        self.assertEqual(synced["implementation_status"], "DONE")
        self.assertEqual(local_errors(root), [])

    def test_hand_edited_derived_record_is_reported(self) -> None:
        root = self.make_root()
        vad.sync(root)
        path = root / "10-audit" / vad.PHASE_F_JSON
        payload = json.loads(path.read_text(encoding="utf-8"))
        payload["file_plan_rows"] += 1
        path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        self.assertTrue(any(vad.PHASE_F_JSON in e for e in local_errors(root)))

    def test_occurrence_drift_fails_check_even_with_updated_checksum(self) -> None:
        root = self.make_root()
        vad.sync(root)
        name = vad.OCCURRENCE_REVIEW
        rows = rows_of(root, name)
        by_id = {row["occurrence_id"]: row for row in rows}
        self.assertEqual(by_id["FOUND-0006@A0.1"]["implementation_status"], "DONE")
        self.assertEqual(by_id["GEO-0201@0.1"]["implementation_status"], "DONE")
        self.assertEqual(by_id["GEO-0201@1.2"]["implementation_status"], "IMPLEMENTED_PENDING_CI")
        by_id["FOUND-0006@A0.1"]["implementation_status"] = "NOT_STARTED"
        matrix = root / vad.AUDIT / name
        matrix.write_bytes(vad.render_csv(list(rows[0]), rows))
        config = root / vad.AUDIT / vad.CONFIG
        payload = json.loads(config.read_bytes())
        payload["result"]["checksums"][vad.AUDIT + name] = vad.sha256_text(matrix)
        config.write_bytes(vad.render_json(payload))
        before = snapshot(root)
        report = (root / vad.PROJECT_STATUS).read_bytes()
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(vad.main(["--check", "--root", str(root)]), 1)
        self.assertIn(f"derived record out of sync: {vad.AUDIT}{name}", output.getvalue())
        self.assertEqual(snapshot(root), before)
        self.assertEqual((root / vad.PROJECT_STATUS).read_bytes(), report)
        vad.sync(root)
        self.assertEqual(local_errors(root), [])

    def test_new_issue_adds_rows_to_every_matrix_and_counts(self) -> None:
        root = self.make_root()
        vad.sync(root)
        before = vad.counts(vad.Repo(root).rows)
        for sub in ("issues", "file-plans", "test-plans"):
            source = root / "08-delivery" / sub / "FOUND-0054.md"
            text = source.read_text(encoding="utf-8").replace("FOUND-0054", "FOUND-9001")
            (root / "08-delivery" / sub / "FOUND-9001.md").write_text(text, encoding="utf-8")
        plan = root / "08-delivery" / "file-plans" / "FOUND-9001.md"
        plan.write_text(plan.read_text(encoding="utf-8").replace("validate_architecture_docs", "novo_doctor")
                        .replace("architecture-doctor.json", "novo-doctor.json"), encoding="utf-8")
        self.assertTrue(any("out of sync" in e for e in local_errors(root)))
        vad.sync(root)
        self.assertEqual(local_errors(root), [])
        after = vad.counts(vad.Repo(root).rows)
        self.assertEqual(after["file_plan_rows"] - before["file_plan_rows"], 15)
        self.assertEqual(after["delivery_items"] - before["delivery_items"], 3)
        self.assertEqual(after["unique_issues"] - before["unique_issues"], 1)
        self.assertEqual(after["issue_occurrences"] - before["issue_occurrences"], 1)
        self.assertEqual(after["normative_relations"] - before["normative_relations"], 1)
        for name, key in ((vad.ISSUE_REVIEW, "issue_id"), (vad.B_DEPENDENCY, "issue_id"),
                          (vad.OCCURRENCE_REVIEW, "issue_id"), (vad.F_DEPENDENCY, "issue_id")):
            self.assertEqual(sum(r[key] == "FOUND-9001" for r in rows_of(root, name)), 1, name)
        source = (root / "10-audit" / vad.OCCURRENCE_PY).read_text(encoding="utf-8")
        self.assertIn(f"len(file_rows) != {after['file_plan_rows']}", source)
        self.assertEqual(vad.sync(root), [])

    def test_path_rename_updates_collision_rows_and_keeps_issue_ids(self) -> None:
        root = self.make_root()
        vad.sync(root)
        unmanaged = set(vad.Repo(root).config["legacy_unmanaged_occurrences"])
        collisions = rows_of(root, vad.COLLISIONS)
        plans = {p.stem: p.read_text(encoding="utf-8") for p in (root / "08-delivery" / "file-plans").glob("*.md")}
        target = None
        for row in collisions:
            occurrences = row["occurrence_ids"].split(";")
            issues = set(row["issue_ids"].split(";"))
            if not (set(occurrences) & unmanaged) and all(f"`{row['path']}`" in plans.get(i, "") for i in issues):
                target = row
                break
        self.assertIsNotNone(target)
        assert target is not None
        new_path = target["path"].replace("/", "/renamed-", 1) if target["path"].count("/") == 1 else re.sub(
            r"/([^/]+)$", r"/renamed-\1", target["path"])
        for issue in set(target["issue_ids"].split(";")):
            plan = root / "08-delivery" / "file-plans" / f"{issue}.md"
            plan.write_text(plan.read_text(encoding="utf-8").replace(f"`{target['path']}`", f"`{new_path}`"), encoding="utf-8")
        vad.sync(root)
        after = rows_of(root, vad.COLLISIONS)
        self.assertEqual(len(after), len(collisions))
        moved = next(r for r in after if r["collision_id"] == target["collision_id"])
        self.assertEqual(moved["path"], new_path)
        self.assertEqual(moved["issue_ids"], target["issue_ids"])
        self.assertEqual(moved["occurrence_ids"], target["occurrence_ids"])
        self.assertFalse(any(r["path"] == target["path"] for r in rows_of(root, vad.FILE_PLAN_MATRIX)))
        self.assertEqual(local_errors(root), [])
        self.assertEqual(vad.sync(root), [])

    def test_done_without_waiver_is_reported(self) -> None:
        root = self.make_root()
        vad.sync(root)
        issue = root / "08-delivery" / "issues" / "FOUND-0053.md"
        text = issue.read_text(encoding="utf-8")
        issue.write_text(re.sub(r"(Status de implementação:\*\* `DONE`)[^\n]*", r"\1", text), encoding="utf-8")
        self.assertTrue(any("DONE without waiver" in e for e in local_errors(root)))

    def test_broken_link_is_reported(self) -> None:
        root = self.make_root()
        vad.sync(root)
        issue = root / "08-delivery" / "issues" / "FOUND-0054.md"
        issue.write_text(issue.read_text(encoding="utf-8") + "\n[x](../file-plans/NAO-EXISTE.md)\n", encoding="utf-8")
        self.assertTrue(any("NAO-EXISTE" in e for e in local_errors(root, links=True)))


if __name__ == "__main__":
    unittest.main()
