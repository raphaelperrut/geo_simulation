from __future__ import annotations

import csv
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "10-audit"))
import validate_traceability as vt  # noqa: E402

SOURCES = (
    "PHASE_B_ADR_MATRIX.csv",
    "PHASE_D_ADR_MATRIX.csv",
    "PHASE_C_ADR_CONTEXT_MATRIX.csv",
    "PHASE_C_CONTRACT_CONTEXT_MATRIX.csv",
    "PHASE_B_SPRINT_MATRIX.csv",
    "PHASE_B_ISSUE_MATRIX.csv",
    vt.MATRIX,
)


class TraceabilityTest(unittest.TestCase):
    def make_root(self) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "10-audit").mkdir()
        for name in SOURCES:
            shutil.copy(ROOT / "10-audit" / name, root / "10-audit" / name)
        for row in vt.read_csv(ROOT, "PHASE_C_CONTRACT_CONTEXT_MATRIX.csv"):
            target = root / row["source_path"]
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / row["source_path"], target)
        return root

    def rewrite(self, root: Path, name: str, edit) -> None:
        path = root / "10-audit" / name
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            fields = list(reader.fieldnames or [])
            rows = list(reader)
        rows = edit(rows)
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)

    def test_repository_matrix_is_consistent(self) -> None:
        result = vt.validate(ROOT)
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["status"], "PASS")

    def test_matrix_schema_preserved_and_bidirectional(self) -> None:
        rows = vt.read_csv(ROOT, vt.MATRIX)
        self.assertEqual(list(rows[0].keys()), vt.COLUMNS)
        adrs = {r["adr_id"] for r in vt.read_csv(ROOT, "PHASE_D_ADR_MATRIX.csv")}
        issues = {r["issue_id"] for r in vt.read_csv(ROOT, "PHASE_B_ISSUE_MATRIX.csv")}
        self.assertEqual({r["adr_id"] for r in rows if r["relationship"] == vt.ADR_ISSUE}, adrs)
        self.assertEqual({r["issue_id"] for r in rows if r["relationship"] == vt.ADR_ISSUE}, issues)

    def test_detects_issue_without_upstream_adr(self) -> None:
        root = self.make_root()

        def edit(rows):
            rows[0]["applicable_adrs"] = ""
            return rows

        self.rewrite(root, "PHASE_B_ISSUE_MATRIX.csv", edit)
        issue = vt.read_csv(root, "PHASE_B_ISSUE_MATRIX.csv")[0]["issue_id"]
        adr_rows = vt.read_csv(root, "PHASE_D_ADR_MATRIX.csv")
        self.rewrite(
            root,
            "PHASE_D_ADR_MATRIX.csv",
            lambda rows: [dict(r, issues=r["issues"].replace(issue, "")) for r in rows],
        )
        self.assertTrue(adr_rows)
        errors = vt.validate(root)["errors"]
        self.assertIn(f"orphan issue without upstream ADR: {issue}", errors)

    def test_detects_adr_without_downstream_issue(self) -> None:
        root = self.make_root()
        target = "ADR-001"
        self.rewrite(
            root,
            "PHASE_D_ADR_MATRIX.csv",
            lambda rows: [dict(r, issues="") if r["adr_id"] == target else r for r in rows],
        )
        self.rewrite(
            root,
            "PHASE_B_ISSUE_MATRIX.csv",
            lambda rows: [
                dict(r, applicable_adrs=";".join(a for a in r["applicable_adrs"].split(";") if a != target))
                for r in rows
            ],
        )
        errors = vt.validate(root)["errors"]
        self.assertIn(f"orphan ADR without downstream issue: {target}", errors)

    def test_detects_broken_links_and_drift(self) -> None:
        root = self.make_root()
        self.rewrite(
            root,
            "PHASE_B_ISSUE_MATRIX.csv",
            lambda rows: [dict(rows[0], applicable_adrs="ADR-999", sprints="Z9.9")] + rows[1:],
        )
        errors = vt.validate(root)["errors"]
        self.assertTrue(any("unknown ADR-999" in e or "cites unknown ADR-999" in e for e in errors))
        self.assertTrue(any("unknown sprint Z9.9" in e for e in errors))
        self.assertTrue(any(e.startswith("matrix drift") for e in errors))

    def test_detects_contract_without_adr(self) -> None:
        root = self.make_root()
        self.rewrite(
            root,
            "PHASE_C_CONTRACT_CONTEXT_MATRIX.csv",
            lambda rows: rows + [dict(rows[0], source_path="contexts/none/NOPE.md", owner_context="None")],
        )
        errors = vt.validate(root)["errors"]
        self.assertIn("broken link: contract file missing: contexts/none/NOPE.md", errors)
        self.assertIn("orphan contract without ADR: contexts/none/NOPE.md", errors)

    def test_cli_exit_codes(self) -> None:
        self.assertEqual(vt.main(["--check", "--root", str(ROOT)]), 0)
        root = self.make_root()
        (root / "10-audit" / vt.MATRIX).unlink()
        self.assertEqual(vt.main(["--root", str(root)]), 1)
        self.assertEqual(vt.main(["--update", "--root", str(root)]), 0)


if __name__ == "__main__":
    unittest.main()
