from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "10-audit"
REAL_ATTESTATION = AUDIT / "final-readiness-validation.json"


class FinalReadinessCliTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.real_attestation = REAL_ATTESTATION.read_bytes()
        cls.real_attestation_sha256 = hashlib.sha256(cls.real_attestation).hexdigest()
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
        current = REAL_ATTESTATION.read_bytes()
        if current != cls.real_attestation:
            raise AssertionError("real final readiness attestation changed")

    def setUp(self) -> None:
        self.case_temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.case_temporary.cleanup)
        self.case_root = Path(self.case_temporary.name) / "repository"
        shutil.copytree(
            self.template_root,
            self.case_root,
            copy_function=os.link,
        )
        self.script = self.case_root / "10-audit" / "validate_final_readiness.py"
        self.attestation = (
            self.case_root / "10-audit" / "final-readiness-validation.json"
        )
        content = self.attestation.read_bytes()
        self.attestation.unlink()
        self.attestation.write_bytes(content)
        self.original_attestation = content

    def tearDown(self) -> None:
        current = REAL_ATTESTATION.read_bytes()
        self.assertEqual(current, self.real_attestation)
        self.assertEqual(
            hashlib.sha256(current).hexdigest(),
            self.real_attestation_sha256,
        )

    def run_validator(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(self.script), *arguments],
            cwd=self.case_root,
            capture_output=True,
            text=True,
            timeout=120,
        )

    def write_attestation(self, payload: dict[str, object]) -> None:
        self.attestation.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )

    def attestation_payload(self) -> dict[str, object]:
        return json.loads(self.original_attestation.decode("utf-8"))

    def test_check_does_not_modify_attestation(self) -> None:
        before_bytes = self.attestation.read_bytes()
        before_mtime = self.attestation.stat().st_mtime_ns

        completed = self.run_validator("--check")

        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertEqual(self.attestation.read_bytes(), before_bytes)
        self.assertEqual(self.attestation.stat().st_mtime_ns, before_mtime)

    def test_check_ignores_repository_files_difference(self) -> None:
        payload = self.attestation_payload()
        payload["repository_files"] = -1
        self.write_attestation(payload)
        before_bytes = self.attestation.read_bytes()

        completed = self.run_validator("--check")

        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertEqual(self.attestation.read_bytes(), before_bytes)

    def test_check_fails_for_normative_field_difference(self) -> None:
        payload = self.attestation_payload()
        payload["pilot_launch"] = "STALE"
        self.write_attestation(payload)

        completed = self.run_validator("--check")

        self.assertEqual(completed.returncode, 1)
        self.assertIn("normative projection is stale", completed.stdout)

    def test_update_rewrites_attestation_with_lf(self) -> None:
        payload = self.attestation_payload()
        payload["repository_files"] = -1
        self.write_attestation(payload)
        stale_attestation = self.attestation.read_bytes()

        completed = self.run_validator("--update")
        updated = self.attestation.read_bytes()

        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertNotEqual(updated, stale_attestation)
        self.assertNotIn(b"\r\n", updated)
        self.assertNotEqual(json.loads(updated)["repository_files"], -1)

    def test_fail_returns_exit_code_one(self) -> None:
        payload = self.attestation_payload()
        payload["status"] = "FAIL"
        self.write_attestation(payload)

        completed = self.run_validator()

        self.assertEqual(completed.returncode, 1)
        self.assertIn('"status": "FAIL"', completed.stdout)


if __name__ == "__main__":
    unittest.main()
