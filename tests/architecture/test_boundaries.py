"""Context boundaries and composition of dependencies (FOUND-0010, ADR-012).

Also hosts the shared fixtures used by test_dependency_direction.py: the harness
drives the FOUND-0002 checker against disposable trees and the real repository
and owns no business data.
"""

from __future__ import annotations

import csv
import importlib.util
import json
import sys
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
CHECKER_PATH = REPO_ROOT / "tools" / "architecture" / "check_dependencies.py"
OWNERSHIP_HEADER = [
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


class Tree:
    """Disposable repository root with canonical contexts and matrices."""

    def __init__(self, root: Path, checker: ModuleType) -> None:
        self.root = root
        self.checker = checker
        self.contexts: dict[str, str] = {}
        for name in ("apps", "contexts", "platform", "03-architecture/ddd"):
            (root / name).mkdir(parents=True)

    def write(self, relative: str, content: str = "") -> None:
        target = self.root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")

    def add_context(self, slug: str) -> None:
        name = slug.title()
        self.contexts[slug] = name
        manifest = {
            "context": name,
            "slug": slug,
            "subdomain_type": "supporting",
            "schema_owner": slug,
            "purpose": f"{name} fixture",
            "aggregates": [f"{name}Aggregate"],
            "allowed_cross_context_dependency": "published_contract_or_event_only",
            "forbidden": [
                "cross_context_domain_import",
                "cross_schema_write",
                "cross_context_foreign_key",
                "shared_business_entity",
            ],
        }
        self.write(f"contexts/{slug}/context.json", json.dumps(manifest))

    def check(self, integrations: list[tuple[str, str]] | None = None) -> Any:
        """Write the canonical matrices and run the checker without Import Linter."""

        ddd = self.root / "03-architecture/ddd"
        with (ddd / "CONTEXT_OWNERSHIP_MATRIX.csv").open("w", encoding="utf-8", newline="") as s:
            writer = csv.writer(s, lineterminator="\n")
            writer.writerow(OWNERSHIP_HEADER)
            for slug, name in sorted(self.contexts.items()):
                writer.writerow(
                    [name, "supporting", f"{name}Aggregate", name, name, slug, name, "Architect"]
                    + [name, name, "@owner", "opaque_id_or_published_contract", "fixture"]
                )
        with (ddd / "CONTEXT_INTEGRATION_MATRIX.csv").open("w", encoding="utf-8", newline="") as s:
            writer = csv.writer(s, lineterminator="\n")
            writer.writerow(
                ["upstream", "downstream", "mode", "published_language", "ddd_relationship"]
            )
            for up, down in integrations or []:
                writer.writerow(
                    [self.contexts[up], self.contexts[down], "event", "FixtureEvent.v1", "OHS/PL"]
                )
        return self.checker.check_repository(self.root, execute_import_linter=False)


@pytest.fixture(scope="session")
def checker() -> ModuleType:
    spec = importlib.util.spec_from_file_location("found_0010_checker", CHECKER_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def make_tree(tmp_path: Path, checker: ModuleType) -> Callable[[], Tree]:
    def factory() -> Tree:
        return Tree(tmp_path, checker)

    return factory


@pytest.fixture(scope="session")
def repo_root() -> Path:
    return REPO_ROOT


pytestmark = pytest.mark.unit


def rules(result: Any) -> list[str]:
    return [d.rule for d in result.diagnostics]


def two_contexts(make_tree: Callable[[], Tree]) -> Tree:
    tree = make_tree()
    tree.add_context("alpha")
    tree.add_context("beta")
    tree.write("contexts/beta/domain/model.py", "VALUE = 1\n")
    return tree


def test_cross_context_core_import_is_forbidden(make_tree: Callable[[], Tree]) -> None:
    tree = two_contexts(make_tree)
    tree.write("contexts/alpha/application/use_case.py", "import contexts.beta.domain.model\n")
    assert "DEP001" in rules(tree.check())


def test_cross_context_core_import_forbidden_even_with_declared_integration(
    make_tree: Callable[[], Tree],
) -> None:
    tree = two_contexts(make_tree)
    tree.write("contexts/alpha/application/use_case.py", "import contexts.beta.domain.model\n")
    assert "DEP001" in rules(tree.check(integrations=[("beta", "alpha")]))


def test_published_contract_composition_is_allowed(make_tree: Callable[[], Tree]) -> None:
    tree = make_tree()
    tree.add_context("alpha")
    tree.write("contexts/alpha/contracts-public/public.ts", "export const v = 1;\n")
    tree.write(
        "apps/web/composition.ts",
        'import { v } from "contexts/alpha/contracts-public/public";\n',
    )
    assert tree.check().diagnostics == ()


def test_composition_root_cannot_reach_context_internals(make_tree: Callable[[], Tree]) -> None:
    tree = make_tree()
    tree.add_context("alpha")
    tree.write("contexts/alpha/domain/model.ts", "export const v = 1;\n")
    tree.write("apps/web/composition.ts", 'import { v } from "contexts/alpha/domain/model";\n')
    assert tree.check().diagnostics != ()


def test_unknown_context_directory_is_rejected(make_tree: Callable[[], Tree]) -> None:
    tree = make_tree()
    tree.write("contexts/ghost/domain/x.py", "VALUE = 1\n")
    assert tree.check().diagnostics != ()


def test_real_repository_boundaries_and_ownership(checker: ModuleType, repo_root: Path) -> None:
    result = checker.check_repository(repo_root, execute_import_linter=False)
    assert [d.render() for d in result.diagnostics] == []
