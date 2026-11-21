"""Bootstrap tests for the modular monorepo layout (GEO-0001, PLATFORM)."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAKEFILE_TARGETS = ("lint", "typecheck", "test", "doctor", "format-check")


class MonorepoBootstrapTest(unittest.TestCase):
    def test_top_level_layout_is_separated(self) -> None:
        for name in ("apps", "contexts", "platform", "tests"):
            self.assertTrue((ROOT / name).is_dir(), name)

    def test_apps_have_readme(self) -> None:
        for app in ("api", "web", "worker-cpu", "worker-gpu"):
            self.assertTrue((ROOT / "apps" / app / "README.md").is_file(), app)

    def test_api_is_python_package_and_web_is_workspace_member(self) -> None:
        self.assertTrue((ROOT / "apps/api/__init__.py").is_file())
        manifest = json.loads((ROOT / "apps/web/package.json").read_text("utf-8"))
        self.assertTrue(manifest["private"])
        workspaces = json.loads((ROOT / "package.json").read_text("utf-8"))["workspaces"]
        self.assertIn("apps/*", workspaces)

    def test_dev_readme_and_tooling_configs_exist(self) -> None:
        for name in (
            "README.md",
            "eslint.config.mjs",
            "prettier.config.mjs",
            "pyproject.toml",
            "pytest.ini",
            "pnpm-workspace.yaml",
        ):
            self.assertTrue((ROOT / name).is_file(), name)

    def test_makefile_exposes_normative_targets(self) -> None:
        makefile = (ROOT / "Makefile").read_text("utf-8")
        for target in MAKEFILE_TARGETS:
            self.assertIn(f"\n{target}:", makefile, target)


if __name__ == "__main__":
    unittest.main()
