from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path


AUDIT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AUDIT_DIR))

from repository_scan import (
    EXCLUDED_DIRECTORY_NAMES,
    iter_repository_files,
    sha256_portable_text,
)


class RepositoryScanTests(unittest.TestCase):
    def test_prunes_only_the_configured_local_directories(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            expected = root / "03-architecture" / "generated" / "decision.md"
            expected.parent.mkdir(parents=True)
            expected.write_text("normative", encoding="utf-8")

            for directory_name in EXCLUDED_DIRECTORY_NAMES:
                ignored = root / directory_name / "ignored.md"
                ignored.parent.mkdir(parents=True)
                ignored.write_text("local", encoding="utf-8")

            scanned = set(iter_repository_files(root, "*.md"))

            self.assertEqual(scanned, {expected})

    def test_keeps_generated_names_visible_in_normative_directories(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            expected = {
                root / "00-governance" / "reports" / "generated" / "report.json",
                root / "03-architecture" / "artifacts" / "decision.json",
                root / "10-audit" / "outputs" / "result.json",
            }
            for path in expected:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("{}", encoding="utf-8")

            self.assertEqual(set(iter_repository_files(root, "*.json")), expected)

    def test_hash_is_independent_of_text_line_endings(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            lf_path = root / "lf.txt"
            crlf_path = root / "crlf.txt"
            lf_path.write_bytes(b"first\nsecond\n")
            crlf_path.write_bytes(b"first\r\nsecond\r\n")

            self.assertEqual(
                sha256_portable_text(lf_path),
                sha256_portable_text(crlf_path),
            )


if __name__ == "__main__":
    unittest.main()
