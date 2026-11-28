from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
BRIEFS = Path("08-delivery/briefs")
VALIDATOR = ROOT / "10-audit/validate_architecture_docs.py"


class OccurrenceBriefTests(unittest.TestCase):
    def test_each_occurrence_has_a_compact_utf8_lf_brief(self) -> None:
        matrix = ROOT / "10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv"
        with matrix.open(encoding="utf-8-sig", newline="") as stream:
            occurrences = [row["occurrence_id"] for row in csv.DictReader(stream)]
        self.assertCountEqual(
            occurrences, [path.stem for path in (ROOT / BRIEFS).glob("*.md")]
        )
        for occurrence in occurrences:
            content = (ROOT / BRIEFS / f"{occurrence}.md").read_bytes()
            with self.subTest(occurrence=occurrence):
                self.assertNotIn(b"\r", content)
                self.assertLessEqual(len(content.decode("utf-8").split()), 300)

    def test_check_reports_missing_divergent_and_oversized_briefs_without_writes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repository"
            shutil.copytree(
                ROOT,
                root,
                ignore=shutil.ignore_patterns(
                    ".git", ".venv", "node_modules", "__pycache__", ".*_cache"
                ),
            )

            relative = BRIEFS / "FOUND-0054@A0.4.md"
            path = root / relative
            canonical = path.read_bytes()
            cases = {
                "missing": None,
                "divergent": canonical.replace(b"closure_authority=`YES`", b"closure_authority=`NO`"),
                "oversized": canonical + b"word " * 301 + b"\n",
            }
            for case, content in cases.items():
                with self.subTest(case=case):
                    if content is None:
                        path.unlink()
                    else:
                        path.write_bytes(content)
                    result = subprocess.run(
                        [sys.executable, str(VALIDATOR), "--check", "--root", str(root)],
                        capture_output=True, text=True, check=False,
                    )
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertIn(
                        f"derived record out of sync: {relative} (run make audit-sync)",
                        json.loads(result.stdout)["errors"],
                    )
                    self.assertEqual(path.read_bytes() if path.exists() else None, content)


if __name__ == "__main__":
    unittest.main()
