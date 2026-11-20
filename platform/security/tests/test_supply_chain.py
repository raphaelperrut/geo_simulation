"""Exercise the SBOM generator and policy validation on disposable synthetic workspaces."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SECURITY = Path(__file__).resolve().parents[1]
UV_LOCK = """version = 1

[[package]]
name = "demo"
version = "1.0.0"
source = { registry = "https://pypi.org/simple" }
sdist = { url = "https://example.invalid/demo.tar.gz", hash = "sha256:%s" }
"""
PNPM_LOCK = """lockfileVersion: '9.0'

importers:

  .:
    devDependencies:
      leftpad:
        specifier: 1.0.0
        version: 1.0.0

packages:

  leftpad@1.0.0:
    resolution: {integrity: sha512-AAAA}

snapshots:
"""


class SupplyChainTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        target = self.root / "platform/security"
        target.mkdir(parents=True)
        for name in ("supply_chain.py", "license-policy.yaml"):
            shutil.copy(SECURITY / name, target / name)
        (self.root / "uv.lock").write_text(UV_LOCK % ("a" * 64))
        (self.root / "pnpm-lock.yaml").write_text(PNPM_LOCK)
        (self.root / "package.json").write_text('{"devDependencies": {"leftpad": "1.0.0"}}')
        (self.root / "pyproject.toml").write_text(
            '[project]\nname = "x"\ndependencies = ["demo==1.0.0"]\n'
        )
        self.license("demo@1.0.0", "MIT")
        self.license("leftpad@1.0.0", "ISC")

    def license(self, key: str, expression: str) -> None:
        path = self.root / "platform/security/license-policy.yaml"
        policy = json.loads(path.read_text())
        policy["licenses"]["overrides"][key] = expression
        path.write_text(json.dumps(policy))

    def run_tool(self, *args: str) -> subprocess.CompletedProcess[str]:
        script = self.root / "platform/security/supply_chain.py"
        return subprocess.run(
            [sys.executable, "-I", str(script), "--root", str(self.root), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def pin(self) -> None:
        path = self.root / "platform/security/license-policy.yaml"
        policy = json.loads(path.read_text())
        policy["tool"]["sha256"] = self.run_tool("--print-pin").stdout.strip()
        path.write_text(json.dumps(policy))

    def sbom(self) -> Path:
        return self.root / "build/sbom/sbom.cdx.json"

    def test_clean_run_is_deterministic_and_counts_components(self) -> None:
        self.pin()
        first = self.run_tool()
        self.assertEqual(first.returncode, 0, first.stderr)
        data = self.sbom().read_bytes()
        self.assertEqual(len(json.loads(data)["components"]), 2)
        self.assertEqual(self.run_tool().returncode, 0)
        self.assertEqual(self.sbom().read_bytes(), data)

    def test_denied_license_names_component(self) -> None:
        self.license("demo@1.0.0", "GPL-3.0-only")
        self.pin()
        result = self.run_tool()
        self.assertEqual(result.returncode, 1)
        self.assertIn("pypi:demo@1.0.0", result.stderr)

    def test_or_expression_with_allowed_alternative_passes(self) -> None:
        self.license("demo@1.0.0", "GPL-3.0-only OR MIT")
        self.pin()
        self.assertEqual(self.run_tool().returncode, 0)

    def test_range_in_manifest_fails(self) -> None:
        (self.root / "package.json").write_text('{"devDependencies": {"leftpad": "^1.0.0"}}')
        self.pin()
        result = self.run_tool()
        self.assertEqual(result.returncode, 1)
        self.assertIn("npm:leftpad", result.stderr)

    def test_unpinned_tool_and_missing_lock_fail_closed(self) -> None:
        self.license("demo@1.0.0", "MIT")
        policy_path = self.root / "platform/security/license-policy.yaml"
        policy = json.loads(policy_path.read_text())
        policy["tool"]["sha256"] = "0" * 64
        policy_path.write_text(json.dumps(policy))
        self.assertEqual(self.run_tool().returncode, 2)
        self.pin()
        (self.root / "uv.lock").unlink()
        self.assertEqual(self.run_tool().returncode, 2)


if __name__ == "__main__":
    unittest.main()
