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
        integrations: list[tuple[str, str]] | None = None,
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
            selected_integrations = integrations
            if selected_integrations is None and len(names) >= 2:
                selected_integrations = [(names[0], names[1])]
            for upstream, downstream in selected_integrations or []:
                upstream_name = self.contexts.get(upstream, upstream)
                downstream_name = self.contexts.get(downstream, downstream)
                writer.writerow(
                    [
                        upstream_name,
                        downstream_name,
                        "event",
                        "FixtureEvent.v1",
                        "OHS/PL",
                    ]
                )
            if invalid_integration:
                writer.writerow(["Unknown", "Unknown", "", "", ""])

    def result(
        self,
        *,
        import_linter: bool = False,
        integrations: list[tuple[str, str]] | None = None,
    ) -> Any:
        """Run the checker after writing canonical matrices."""

        self.write_matrices(integrations=integrations)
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
            "const target = getTarget();\nconst module = import(target);\n",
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

    def test_unknown_or_missing_context_layers_fail_closed(self) -> None:
        self.add_context("alpha")
        for relative in (
            "contexts/alpha/bootstrap.py",
            "contexts/alpha/adapter/service.py",
            "contexts/alpha/domains/model.py",
        ):
            self.write(relative, "VALUE = 1\n")
        result = self.result()
        diagnostics = [
            diagnostic for diagnostic in result.diagnostics if diagnostic.rule == "LAY001"
        ]
        self.assertEqual(3, len(diagnostics))
        self.assertEqual(
            {
                "contexts/alpha/adapter/service.py",
                "contexts/alpha/bootstrap.py",
                "contexts/alpha/domains/model.py",
            },
            {diagnostic.path for diagnostic in diagnostics},
        )
        self.assertTrue(
            all(
                "allowed_layers=domain,application,adapters" in item.message for item in diagnostics
            )
        )

    def test_context_root_source_imports_are_not_a_bypass(self) -> None:
        self.add_context("alpha")
        self.add_context("beta")
        self.write("contexts/beta/domain/model.py", "VALUE = 1\n")
        self.write(
            "contexts/alpha/bootstrap.py",
            "import fastapi\nimport contexts.beta.domain.model\n",
        )
        result = self.result()
        self.assertEqual(["DEP001", "LAY001"], self.rules(result))
        self.assertEqual(
            "contexts/alpha/bootstrap.py",
            next(item for item in result.diagnostics if item.rule == "LAY001").path,
        )

    def test_context_init_package_glue_is_explicit_and_cannot_import(self) -> None:
        self.add_context("alpha")
        self.add_context("beta")
        self.write("contexts/alpha/__init__.py")
        self.write("contexts/beta/domain/model.py", "VALUE = 1\n")
        empty_result = self.result()
        self.assertEqual((), empty_result.diagnostics)
        self.write(
            "contexts/alpha/__init__.py",
            "import contexts.beta.domain.model\n",
        )
        import_result = self.result()
        self.assertEqual(["DEP001", "LAY002"], self.rules(import_result))
        self.assertIn(
            "package glue",
            next(item for item in import_result.diagnostics if item.rule == "LAY002").message,
        )

    def test_production_cannot_import_context_tests(self) -> None:
        self.add_context("alpha")
        self.write("contexts/alpha/tests/helper.py", "VALUE = 1\n")
        self.write(
            "contexts/alpha/application/use_case.py",
            "import contexts.alpha.tests.helper\n",
        )
        result = self.result()
        self.assertEqual(["DEP004"], self.rules(result))
        self.assertEqual("contexts.alpha.tests.helper", result.diagnostics[0].target)

    def test_context_tests_may_import_production_and_are_not_counted(self) -> None:
        self.add_context("alpha")
        self.write("contexts/alpha/application/use_case.py", "VALUE = 1\n")
        self.write(
            "contexts/alpha/tests/test_use_case.py",
            "import contexts.alpha.application.use_case\n",
        )
        result = self.result()
        self.assertEqual((), result.diagnostics)
        self.assertEqual(1, result.python_files)
        self.assertEqual(1, result.tracked_files)

    def test_test_only_cycles_are_excluded_from_production_graph(self) -> None:
        self.add_context("alpha")
        self.write("contexts/alpha/tests/a.py", "import contexts.alpha.tests.b\n")
        self.write("contexts/alpha/tests/b.py", "import contexts.alpha.tests.a\n")
        self.write("contexts/alpha/tests/a.ts", 'import "./b";\n')
        self.write("contexts/alpha/tests/b.ts", 'import "./a";\n')
        result = self.result()
        self.assertNotIn("PY001", self.rules(result))
        self.assertNotIn("TS001", self.rules(result))
        self.assertEqual(0, result.python_files)
        self.assertEqual(0, result.typescript_files)

    def test_mixed_production_test_cycle_reports_forbidden_dependency(self) -> None:
        self.add_context("alpha")
        self.write(
            "contexts/alpha/application/use_case.py",
            "import contexts.alpha.tests.helper\n",
        )
        self.write(
            "contexts/alpha/tests/helper.py",
            "import contexts.alpha.application.use_case\n",
        )
        result = self.result()
        self.assertIn("DEP004", self.rules(result))
        self.assertNotIn("PY001", self.rules(result))

    def test_test_layer_still_checks_unresolved_internal_targets(self) -> None:
        self.add_context("alpha")
        self.write(
            "contexts/alpha/tests/test_missing.py",
            "import contexts.alpha.application.missing\n",
        )
        result = self.result()
        self.assertEqual(["RES001"], self.rules(result))

    def test_typescript_production_cannot_import_context_tests(self) -> None:
        self.add_context("alpha")
        self.write("contexts/alpha/tests/helper.ts", "export const value = 1;\n")
        self.write(
            "contexts/alpha/application/use_case.ts",
            'import "../tests/helper";\n',
        )
        result = self.result()
        self.assertEqual(["DEP004"], self.rules(result))

    def test_cross_context_internal_targets_are_always_forbidden(self) -> None:
        self.add_context("alpha")
        self.add_context("beta")
        self.write("contexts/beta/domain/model.py", "VALUE = 1\n")
        self.write("contexts/beta/application/service.py", "VALUE = 1\n")
        self.write(
            "contexts/alpha/adapters/bridge.py",
            "import contexts.beta.domain.model\n",
        )
        self.write(
            "contexts/alpha/application/use_case.py",
            "import contexts.beta.domain.model\n",
        )
        self.write(
            "contexts/alpha/domain/policy.py",
            "import contexts.beta.application.service\n",
        )
        result = self.result(integrations=[("beta", "alpha")])
        diagnostics = [
            diagnostic for diagnostic in result.diagnostics if diagnostic.rule == "DEP001"
        ]
        self.assertEqual(3, len(diagnostics))
        self.assertEqual(
            {"adapters", "application", "domain"},
            {self.checker.source_location(item.path, {}).layer for item in diagnostics},
        )

    def test_authorized_cross_context_public_contract_is_allowed(self) -> None:
        self.add_context("alpha")
        self.add_context("beta")
        self.write(
            "contexts/alpha/application/use_case.ts",
            'import "contexts/beta/contracts-public/public";\n',
        )
        self.write("contexts/beta/contracts-public/public.ts", "export const value = 1;\n")
        result = self.result(integrations=[("beta", "alpha")])
        self.assertNotIn("DEP001", self.rules(result))

    def test_unauthorized_public_contract_defaults_fail_closed(self) -> None:
        self.add_context("alpha")
        self.add_context("beta")
        self.write("contexts/beta/contracts-public/public.ts", "export const value = 1;\n")
        self.write(
            "contexts/alpha/application/use_case.ts",
            'import "contexts/beta/contracts-public/public";\n',
        )
        result = self.result(integrations=[])
        self.assertEqual(["DEP001"], self.rules(result))

    def test_python_import_resolution_preserves_ast_semantics(self) -> None:
        self.add_context("alpha")
        self.write("contexts/alpha/domain/__init__.py", "EXPORTED = 1\n")
        self.write("contexts/alpha/domain/present.py", "VALUE = 1\n")
        self.write(
            "contexts/alpha/application/valid.py",
            "\n".join(
                (
                    "import contexts.alpha.domain.present",
                    "from contexts.alpha.domain import EXPORTED",
                    "from contexts.alpha.domain import present",
                )
            )
            + "\n",
        )
        self.write(
            "contexts/alpha/application/invalid.py",
            "\n".join(
                (
                    "import contexts.alpha.domain.missing",
                    "from contexts.alpha.domain.missing import Symbol",
                )
            )
            + "\n",
        )
        result = self.result()
        unresolved = [
            diagnostic for diagnostic in result.diagnostics if diagnostic.rule == "RES001"
        ]
        self.assertEqual(2, len(unresolved))
        self.assertEqual(
            {
                "contexts.alpha.domain.missing",
                "contexts.alpha.domain.missing.Symbol",
            },
            {diagnostic.target for diagnostic in unresolved},
        )

    def test_relative_python_import_resolution_is_exact(self) -> None:
        self.add_context("alpha")
        self.write("contexts/alpha/domain/present.py", "VALUE = 1\n")
        self.write(
            "contexts/alpha/domain/valid.py",
            "from .present import VALUE\n",
        )
        self.write(
            "contexts/alpha/domain/invalid.py",
            "from .missing import VALUE\n",
        )
        result = self.result()
        self.assertEqual(["RES001"], self.rules(result))
        self.assertEqual(
            "contexts.alpha.domain.missing.VALUE",
            result.diagnostics[0].target,
        )

    def test_typescript_ast_supports_static_forms_and_tsx(self) -> None:
        self.add_context("alpha")
        for name in ("one", "two", "types", "side"):
            self.write(f"contexts/alpha/domain/{name}.ts", "export const value = 1;\n")
        self.write(
            "contexts/alpha/application/use_case.ts",
            "\n".join(
                (
                    "import {",
                    "  value as one,",
                    '} from "../domain/one"',
                    "export {",
                    "  value as two,",
                    '} from "../domain/two";',
                    'import type { value as Value } from "../domain/types";',
                    'import "../domain/side"',
                )
            )
            + "\n",
        )
        self.write(
            "contexts/alpha/application/view.tsx",
            'import { value } from "../domain/one";\n'
            "export const View = () => <div>{value}</div>;\n",
        )
        result = self.result()
        self.assertEqual((), result.diagnostics)

    def test_typescript_ast_ignores_strings_comments_and_templates(self) -> None:
        self.add_context("alpha")
        self.write(
            "contexts/alpha/application/use_case.ts",
            "\n".join(
                (
                    'const documentation = "call import( at runtime";',
                    '// import "../domain/missing";',
                    '/* export * from "../domain/missing"; */',
                    "const template = `import('../domain/missing')`;",
                )
            )
            + "\n",
        )
        result = self.result()
        self.assertEqual((), result.diagnostics)

    def test_typescript_dynamic_literal_is_analyzed(self) -> None:
        self.add_context("alpha")
        self.write("contexts/alpha/domain/model.ts", "export const value = 1;\n")
        self.write(
            "contexts/alpha/application/use_case.ts",
            'const module = import("../domain/model");\n',
        )
        result = self.result()
        self.assertEqual((), result.diagnostics)

    def test_typescript_syntax_error_fails_closed(self) -> None:
        self.add_context("alpha")
        self.write(
            "contexts/alpha/application/use_case.ts",
            'import { value from "../domain/model";\n',
        )
        result = self.result()
        self.assertIn("TS003", self.rules(result))
        diagnostic = next(item for item in result.diagnostics if item.rule == "TS003")
        self.assertEqual("contexts/alpha/application/use_case.ts", diagnostic.path)

    def test_typescript_parser_runtime_unavailable_fails_closed(self) -> None:
        self.add_context("alpha")
        path = self.write("contexts/alpha/application/use_case.ts", "export const x = 1;\n")
        imports, diagnostics = self.checker.typescript_imports(
            [path],
            self.root,
            node_executable="node-found-0002-does-not-exist",
        )
        self.assertEqual({}, imports)
        self.assertEqual(["TS000"], [diagnostic.rule for diagnostic in diagnostics])
        self.assertIn("unavailable", diagnostics[0].message)

    def test_typescript_diagnostics_are_deterministic(self) -> None:
        self.add_context("alpha")
        first = self.write(
            "contexts/alpha/application/a.ts",
            'import "../domain/missing-a";\n',
        )
        second = self.write(
            "contexts/alpha/application/b.ts",
            'import "../domain/missing-b";\n',
        )
        normal_imports, normal_diagnostics = self.checker.typescript_imports(
            [first, second],
            self.root,
        )
        reverse_imports, reverse_diagnostics = self.checker.typescript_imports(
            [second, first],
            self.root,
        )
        self.assertEqual(normal_imports, reverse_imports)
        self.assertEqual(normal_diagnostics, reverse_diagnostics)

    def materialize_importable_context(self, slug: str) -> None:
        """Create real importable canonical layers for Import Linter integration."""

        self.write(f"contexts/{slug}/__init__.py")
        for layer in ("domain", "application", "adapters", "contracts_public"):
            self.write(f"contexts/{slug}/{layer}/__init__.py")

    def test_real_import_linter_allows_authorized_published_contract(self) -> None:
        self.add_context("alpha")
        self.add_context("beta")
        self.write("contexts/__init__.py")
        self.materialize_importable_context("alpha")
        self.materialize_importable_context("beta")
        self.write("contexts/beta/contracts_public/public.py", "VALUE = 1\n")
        self.write(
            "contexts/alpha/application/use_case.py",
            "import contexts.beta.contracts_public.public\n",
        )
        self.write_matrices(integrations=[("beta", "alpha")])
        contexts, allowed, diagnostics = self.checker.load_contexts(self.root)
        self.assertEqual([], diagnostics)
        result = self.checker.run_import_linter(self.root, contexts, allowed)
        self.assertTrue(result.executed)
        self.assertEqual(0, result.exit_code, result.output)

    def test_real_import_linter_rejects_adapter_cross_context_internal(self) -> None:
        self.add_context("alpha")
        self.add_context("beta")
        self.write("contexts/__init__.py")
        self.materialize_importable_context("alpha")
        self.materialize_importable_context("beta")
        self.write("contexts/beta/domain/model.py", "VALUE = 1\n")
        self.write(
            "contexts/alpha/adapters/bridge.py",
            "import contexts.beta.domain.model\n",
        )
        self.write_matrices(integrations=[("beta", "alpha")])
        contexts, allowed, diagnostics = self.checker.load_contexts(self.root)
        self.assertEqual([], diagnostics)
        result = self.checker.run_import_linter(self.root, contexts, allowed)
        self.assertTrue(result.executed)
        self.assertEqual(1, result.exit_code)
        self.assertIn(
            "No unauthorized cross-context imports from contexts.alpha",
            result.output,
        )
        self.assertIn("BROKEN", result.output)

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
