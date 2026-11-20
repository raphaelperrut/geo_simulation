"""Exercise the local scanner CLI with a disposable Git index and synthetic values."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SECURITY = Path(__file__).resolve().parents[1]
SCANNER = SECURITY / "check_secrets.py"
PLACEHOLDER = "EXAMPLE_KEY_" + "do_not_use"


class CheckSecretsTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.git("init", "-q")
        self.baseline = self.root / "platform/security/baseline.yaml"
        self.baseline.parent.mkdir(parents=True)
        self.baseline.write_bytes((SECURITY / "baseline.yaml").read_bytes())
        self.file = self.root / "tracked.txt"
        self.file.write_text("ordinary configuration\n")
        self.git("add", "tracked.txt", "platform/security/baseline.yaml")

    def git(self, *args: str) -> None:
        subprocess.run(
            ["git", "-C", str(self.root), *args],
            check=True,
            capture_output=True,
            env={key: val for key, val in os.environ.items() if not key.startswith("GIT_")},
        )

    def scan(self, root: Path | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCANNER), "--root", str(root or self.root)],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_clean_tracked_tree_ignores_untracked_and_build_files(self) -> None:
        (self.root / "local.txt").write_text(PLACEHOLDER)
        for directory in ("build", "node_modules", "venv"):
            path = self.root / directory / "generated.txt"
            path.parent.mkdir()
            path.write_text(PLACEHOLDER)
            self.git("add", "-f", str(path))
        first = self.scan()
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertIn("Scanned 2 tracked files. Violating lines: 0.", first.stdout)
        self.assertEqual(self.scan().stdout, first.stdout)

    def test_seeded_violation_uses_working_tree_and_redacts_value(self) -> None:
        self.file.write_text(f"{PLACEHOLDER}\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("line 1: [REDACTED]", result.stdout)
        self.assertNotIn(PLACEHOLDER, result.stdout + result.stderr)

    def test_known_provider_format_and_entropy(self) -> None:
        fake_key = "AK" + "IA" + "EXAMPLE000000000"
        fake_entropy = "EXAMPLE" + "q9Ly2F8aV7uH1zG4BtN0pX"
        for fixture in (fake_key, f'API_TOKEN="{fake_entropy}"'):
            with self.subTest():
                self.file.write_text(fixture)
                result = self.scan()
                self.assertEqual(result.returncode, 1)
                self.assertNotIn(fixture, result.stdout + result.stderr)

    def test_allowlist_is_bound_to_exact_line_and_path(self) -> None:
        line = f"synthetic test fixture {PLACEHOLDER}"
        self.file.write_text(line + "\n")
        policy = json.loads(self.baseline.read_text())
        policy["scanner"]["allowlist"].append(
            {
                "path": self.file.name,
                "line_sha256": hashlib.sha256(line.encode()).hexdigest(),
                "reason": "Synthetic test fixture",
            },
        )
        self.baseline.write_text(json.dumps(policy))
        self.assertEqual(self.scan().returncode, 0)
        self.file.write_text(f"{line} changed\n")
        self.assertEqual(self.scan().returncode, 1)
        self.file.write_text(line + "\n")
        moved = self.root / "moved.txt"
        self.file.rename(moved)
        self.git("add", "moved.txt")
        self.assertEqual(self.scan().returncode, 1)

    def test_missing_baseline_fails_closed(self) -> None:
        self.baseline.unlink()
        self.assertEqual(self.scan().returncode, 3)

    def test_malformed_baseline_fails_closed_without_echoing_input(self) -> None:
        self.baseline.write_text(PLACEHOLDER)
        result = self.scan()
        self.assertEqual(result.returncode, 2)
        self.assertNotIn(PLACEHOLDER, result.stdout + result.stderr)

    def test_root_must_be_git_root(self) -> None:
        self.assertEqual(self.scan(self.baseline.parent).returncode, 2)

    def test_tracked_regular_file_replaced_with_symlink_fails_closed(self) -> None:
        target = self.root / "local.txt"
        target.write_text(PLACEHOLDER)
        self.file.unlink()
        self.file.symlink_to(target)
        self.assertEqual(self.scan().returncode, 2)

    def test_tracked_symlink_replaced_with_regular_file_is_scanned(self) -> None:
        link = self.root / "tracked-link.txt"
        link.symlink_to(self.file)
        self.git("add", link.name)
        self.assertEqual(self.scan().returncode, 0)
        link.unlink()
        link.write_text(PLACEHOLDER)
        self.assertEqual(self.scan().returncode, 1)
