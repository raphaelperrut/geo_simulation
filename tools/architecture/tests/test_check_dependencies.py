"""Focused tests for the FOUND-0002 dependency checker."""

from __future__ import annotations

import contextlib
import csv
import importlib.metadata
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType
from typing import Any
from unittest import mock

CHECKER_PATH = Path(__file__).resolve().parents[1] / "check_dependencies.py"
SPEC = importlib.util.spec_from_file_location("found_0002_check_dependencies", CHECKER_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError(f"cannot load checker from {CHECKER_PATH}")
CHECKER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = CHECKER
SPEC.loader.exec_module(CHECKER)


class DependencyCheckerTests(unittest.TestCase):
    """Exercise supported imports, boundaries, cycles, configuration, and tooling."""

    checker: ModuleType

    def setUp(self) -> None:
        self.checker = CHECKER
        self.temporary = tempfile.TemporaryDirectory(prefix="found-0002-test-")
        self.root = Path(self.temporary.name)
        for path in ("apps", "contexts", "platform", "03-architecture/ddd"):
            (self.root / path).mkdir(parents=True)
        self.contexts: dict[str, str] = {}

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def write(self, relative: str, content: str = "") -> Path:
        """Write one UTF-8 fixture file inside the disposable tree."""

        target = self.root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")
        return target

    def add_context(self, slug: str, name: str | None = None) -> None:
        """Add one canonical context manifest."""

        context_name = name or slug.title()
        self.contexts[slug] = context_name
        manifest = {
            "context": context_name,
            "slug": slug,
            "subdomain_type": "supporting",
            "schema_owner": slug,
            "purpose": f"{context_name} fixture",
            "aggregates": [f"{context_name}Aggregate"],
            "allowed_cross_context_dependency": "published_contract_or_event_only",
            "forbidden": [
                "cross_context_domain_import",
                "cross_schema_write",
                "cross_context_foreign_key",
                "shared_business_entity",
            ],
        }
        self.write(f"contexts/{slug}/context.json", json.dumps(manifest))

    def write_matrices(
        self,
        *,
        ownership_override: str | None = None,
        invalid_integration: bool = False,
    ) -> None:
        """Project fixture manifests into the two canonical matrices."""

        ownership_path = self.root / "03-architecture/ddd/CONTEXT_OWNERSHIP_MATRIX.csv"
        ownership_header = [
            "context",
            "subdomain_type",
            "aggregate",
            "domain_owner",
            "write_owner",
            "schema",
            "technical_owner",
            "documentary_owner",
            "path_owner",
            "public_contract_owner",
            "codeowners_handle",
            "cross_context_reference_rule",
            "responsibility",
        ]
        with ownership_path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(ownership_header)
            for slug, name in sorted(self.contexts.items()):
                owner = ownership_override or name
                writer.writerow(
                    [
                        name,
                        "supporting",
                        f"{name}Aggregate",
                        owner,
                        owner,
                        slug,
                        owner,
                        "Architect",
                        owner,
                        owner,
                        "@owner",
                        "opaque_id_or_published_contract",
                        f"{name} responsibility",
                    ]
                )
        integration_path = self.root / "03-architecture/ddd/CONTEXT_INTEGRATION_MATRIX.csv"
        with integration_path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(
                ["upstream", "downstream", "mode", "published_language", "ddd_relationship"]
            )
            names = sorted(self.contexts.values())
            if len(names) >= 2:
                writer.writerow([names[0], names[1], "event", "FixtureEvent.v1", "OHS/PL"])
            if invalid_integration:
                writer.writerow(["Unknown", "Unknown", "", "", ""])

    def result(self, *, import_linter: bool = False) -> Any:
        """Run the checker after writing canonical matrices."""

        self.write_matrices()
        return self.checker.check_repository(
            self.root,
            execute_import_linter=import_linter,
        )

    @staticmethod
    def rules(result: Any) -> list[str]:
        """Return stable rule codes from a checker result."""

        return [diagnostic.rule for diagnostic in result.diagnostics]

    def test_allowed_internal_layers_and_same_context_import(self) -> None:
        self.add_context("alpha")
        self.write("contexts/alpha/domain/model.py", "VALUE = 1\n")
        self.write(
            "contexts/alpha/domain/service.py",
            "import contexts.alpha.domain.model\n",
        )
        self.write(
            "contexts/alpha/application/use_case.py",
            "import contexts.alpha.domain.model\n",
        )
        self.write(
            "contexts/alpha/adapters/http.py",
            "import contexts.alpha.application.use_case\n",
        )
        result = self.result()
        self.assertEqual((), result.diagnostics)

    def test_allowed_frontend_composition_uses_public_contract(self) -> None:
        self.add_context("alpha")
        self.write(
            "contexts/alpha/contracts-public/public.ts",
            "export const publicValue = 1;\n",
        )
        self.write(
            "apps/web/composition.ts",
            'import { publicValue } from "contexts/alpha/contracts-public/public";\n',
        )
        result = self.result()
        self.assertEqual((), result.diagnostics)

    def test_empty_tree_reports_zero_import_linter_packages(self) -> None:
        self.add_context("alpha")
        self.write_matrices()
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exit_code = self.checker.main(["--root", str(self.root)])
        self.assertEqual(0, exit_code)
        self.assertIn("import_linter_packages=0", output.getvalue())
        self.assertIn("IMPORT_LINTER_PACKAGES=0", output.getvalue())

    def test_domain_and_application_cannot_import_adapter(self) -> None:
        self.add_context("alpha")
        self.write("contexts/alpha/adapters/gateway.py", "VALUE = 1\n")
        self.write(
            "contexts/alpha/domain/model.py",
            "import contexts.alpha.adapters.gateway\n",
        )
        self.write(
            "contexts/alpha/application/use_case.py",
            "import contexts.alpha.adapters.gateway\n",
        )
        result = self.result()
        self.assertEqual(["DEP002", "DEP002"], self.rules(result))

    def test_cross_context_core_import_is_forbidden(self) -> None:
        self.add_context("alpha")
        self.add_context("beta")
        self.write("contexts/beta/domain/model.py", "VALUE = 1\n")
        self.write(
            "contexts/alpha/application/use_case.py",
            "import contexts.beta.domain.model\n",
        )
        result = self.result()
        self.assertIn("DEP001", self.rules(result))

    def test_framework_import_in_core_is_forbidden(self) -> None:
        self.add_context("alpha")
        self.write("contexts/alpha/domain/model.py", "import fastapi\n")
        result = self.result()
        self.assertEqual(["DEP003"], self.rules(result))

    def test_python_direct_cycle(self) -> None:
        self.add_context("alpha")
        self.write("contexts/alpha/domain/a.py", "from . import b\n")
        self.write("contexts/alpha/domain/b.py", "from . import a\n")
        result = self.result()
        self.assertEqual(["PY001"], self.rules(result))
        self.assertIn("a.py -> contexts/alpha/domain/b.py", result.diagnostics[0].message)

    def test_python_indirect_cycle(self) -> None:
        self.add_context("alpha")
        self.write("contexts/alpha/domain/a.py", "import contexts.alpha.domain.b\n")
        self.write("contexts/alpha/domain/b.py", "import contexts.alpha.domain.c\n")
        self.write("contexts/alpha/domain/c.py", "import contexts.alpha.domain.a\n")
        result = self.result()
        self.assertEqual(["PY001"], self.rules(result))

    def test_typescript_direct_cycle(self) -> None:
        self.add_context("alpha")
        self.write("contexts/alpha/domain/a.ts", 'export { b } from "./b";\n')
        self.write("contexts/alpha/domain/b.ts", 'export { a } from "./a";\n')
        result = self.result()
        self.assertEqual(["TS001"], self.rules(result))

    def test_typescript_indirect_cycle(self) -> None:
        self.add_context("alpha")
        self.write("contexts/alpha/domain/a.ts", 'import "./b";\n')
        self.write("contexts/alpha/domain/b.ts", 'import "./c";\n')
        self.write("contexts/alpha/domain/c.ts", 'import "./a";\n')
        result = self.result()
        self.assertEqual(["TS001"], self.rules(result))

    def test_unresolved_internal_imports_fail_closed(self) -> None:
        self.add_context("alpha")
        self.write(
            "contexts/alpha/application/use_case.py",
            "import contexts.alpha.domain.missing\n",
        )
        self.write(
            "contexts/alpha/application/use_case.ts",
            'import "../domain/missing";\n',
        )
        result = self.result()
        self.assertEqual(["RES001", "RES001"], self.rules(result))

    def test_frontend_cannot_access_context_internals(self) -> None:
        self.add_context("alpha")
        self.write("contexts/alpha/domain/model.ts", "export const value = 1;\n")
        self.write(
            "apps/web/page.ts",
            'import { value } from "contexts/alpha/domain/model";\n',
        )
        result = self.result()
        self.assertEqual(["FE001"], self.rules(result))

    def test_worker_cannot_import_internal_api_route(self) -> None:
        self.add_context("alpha")
        self.write("apps/api/routes.ts", "export const route = 1;\n")
        self.write(
            "apps/worker-cpu/job.ts",
            'import { route } from "apps/api/routes";\n',
        )
        result = self.result()
        self.assertEqual(["WK001"], self.rules(result))

    def test_missing_or_inconsistent_manifest_is_reported(self) -> None:
        (self.root / "contexts/missing/domain").mkdir(parents=True)
        self.write_matrices()
        result = self.checker.check_repository(
            self.root,
            execute_import_linter=False,
        )
        self.assertIn("CFG001", self.rules(result))

    def test_ownership_matrix_incompatible_with_manifest_is_reported(self) -> None:
        self.add_context("alpha")
        self.write_matrices(ownership_override="WrongOwner")
        result = self.checker.check_repository(
            self.root,
            execute_import_linter=False,
        )
        self.assertIn("CFG002", self.rules(result))

    def test_integration_matrix_incompatible_with_manifests_is_reported(self) -> None:
        self.add_context("alpha")
        self.write_matrices(invalid_integration=True)
        result = self.checker.check_repository(
            self.root,
            execute_import_linter=False,
        )
        self.assertIn("CFG003", self.rules(result))

    def test_relevant_unsupported_typescript_syntax_fails_closed(self) -> None:
        self.add_context("alpha")
        self.write(
            "contexts/alpha/application/use_case.ts",
            'const module = import("../domain/model");\n',
        )
        result = self.result()
        self.assertEqual(["TS002"], self.rules(result))

    def test_diagnostics_are_deterministic_when_discovery_order_changes(self) -> None:
        self.add_context("alpha")
        first = self.write(
            "contexts/alpha/application/a.py",
            "import contexts.alpha.domain.missing_a\n",
        )
        second = self.write(
            "contexts/alpha/application/b.py",
            "import contexts.alpha.domain.missing_b\n",
        )
        self.write_matrices()
        normal = self.checker.check_repository(
            self.root,
            execute_import_linter=False,
        )
        with mock.patch.object(
            self.checker,
            "tracked_sources",
            return_value=[second.resolve(), first.resolve()],
        ):
            reversed_result = self.checker.check_repository(
                self.root,
                execute_import_linter=False,
            )
        self.assertEqual(normal.diagnostics, reversed_result.diagnostics)
        self.assertEqual(
            sorted(diagnostic.render() for diagnostic in normal.diagnostics),
            [diagnostic.render() for diagnostic in normal.diagnostics],
        )

    def test_real_import_linter_integration_without_cache(self) -> None:
        self.add_context("alpha")
        self.add_context("beta")
        self.write("contexts/__init__.py")
        for slug in ("alpha", "beta"):
            self.write(f"contexts/{slug}/__init__.py")
            for layer in ("domain", "application", "adapters"):
                self.write(f"contexts/{slug}/{layer}/__init__.py")
        self.write("contexts/alpha/domain/model.py", "VALUE = 1\n")
        self.write(
            "contexts/alpha/application/use_case.py",
            "import contexts.alpha.domain.model\n",
        )
        self.write(
            "contexts/alpha/adapters/gateway.py",
            "import contexts.alpha.application.use_case\n",
        )
        result = self.result(import_linter=True)
        self.assertEqual("2.13", importlib.metadata.version("import-linter"))
        self.assertTrue(result.import_linter.executed)
        self.assertEqual(2, result.import_linter.package_count)
        self.assertEqual(0, result.import_linter.exit_code, result.import_linter.output)
        self.assertEqual((), result.diagnostics)


if __name__ == "__main__":
    unittest.main()
