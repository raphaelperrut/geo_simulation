from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "10-audit"
SCRIPT = AUDIT / "validate_final_readiness.py"
ATTESTATION = AUDIT / "final-readiness-validation.json"


class FinalReadinessCliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.original_attestation = ATTESTATION.read_bytes()

    def tearDown(self) -> None:
        ATTESTATION.write_bytes(self.original_attestation)

    def run_validator(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *arguments],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=120,
        )

    def write_attestation(self, payload: dict[str, object]) -> None:
        ATTESTATION.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )

    def attestation_payload(self) -> dict[str, object]:
        return json.loads(self.original_attestation.decode("utf-8"))

    def test_check_does_not_modify_attestation(self) -> None:
        before_bytes = ATTESTATION.read_bytes()
        before_mtime = ATTESTATION.stat().st_mtime_ns

        completed = self.run_validator("--check")

        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertEqual(ATTESTATION.read_bytes(), before_bytes)
        self.assertEqual(ATTESTATION.stat().st_mtime_ns, before_mtime)

    def test_check_ignores_repository_files_difference(self) -> None:
        payload = self.attestation_payload()
        payload["repository_files"] = -1
        self.write_attestation(payload)
        before_bytes = ATTESTATION.read_bytes()

        completed = self.run_validator("--check")

        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertEqual(ATTESTATION.read_bytes(), before_bytes)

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
        stale_attestation = ATTESTATION.read_bytes()

        completed = self.run_validator("--update")
        updated = ATTESTATION.read_bytes()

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
