# ruff: noqa: F401, F811
"""ADR-012 dependency direction: adapters -> application -> domain (FOUND-0010)."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from test_boundaries import Tree, checker, make_tree, repo_root

pytestmark = pytest.mark.unit


def rules(result: Any) -> list[str]:
    return [d.rule for d in result.diagnostics]


def test_valid_direction_has_no_violation(make_tree: Callable[[], Tree]) -> None:
    tree = make_tree()
    tree.add_context("alpha")
    tree.write("contexts/alpha/domain/model.py", "VALUE = 1\n")
    tree.write("contexts/alpha/application/use_case.py", "import contexts.alpha.domain.model\n")
    tree.write("contexts/alpha/adapters/http.py", "import contexts.alpha.application.use_case\n")
    assert tree.check().diagnostics == ()


@pytest.mark.parametrize("layer", ["domain", "application"])
def test_core_cannot_import_adapters(make_tree: Callable[[], Tree], layer: str) -> None:
    tree = make_tree()
    tree.add_context("alpha")
    tree.write("contexts/alpha/adapters/gateway.py", "VALUE = 1\n")
    tree.write(f"contexts/alpha/{layer}/x.py", "import contexts.alpha.adapters.gateway\n")
    assert rules(tree.check()) == ["DEP002"]


def test_domain_cannot_import_application(make_tree: Callable[[], Tree]) -> None:
    tree = make_tree()
    tree.add_context("alpha")
    tree.write("contexts/alpha/application/use_case.py", "VALUE = 1\n")
    tree.write("contexts/alpha/domain/x.py", "import contexts.alpha.application.use_case\n")
    assert rules(tree.check()) == ["DEP002"]


@pytest.mark.parametrize("framework", ["fastapi", "sqlalchemy", "pydantic"])
def test_core_cannot_import_frameworks(make_tree: Callable[[], Tree], framework: str) -> None:
    tree = make_tree()
    tree.add_context("alpha")
    tree.write("contexts/alpha/domain/x.py", f"import {framework}\n")
    assert rules(tree.check()) == ["DEP003"]


def test_python_cycle_is_reported(make_tree: Callable[[], Tree]) -> None:
    tree = make_tree()
    tree.add_context("alpha")
    tree.write("contexts/alpha/domain/a.py", "from . import b\n")
    tree.write("contexts/alpha/domain/b.py", "from . import a\n")
    assert rules(tree.check()) == ["PY001"]


def test_typescript_cycle_is_reported(make_tree: Callable[[], Tree]) -> None:
    tree = make_tree()
    tree.add_context("alpha")
    tree.write("contexts/alpha/domain/a.ts", 'export { b } from "./b";\n')
    tree.write("contexts/alpha/domain/b.ts", 'export { a } from "./a";\n')
    assert rules(tree.check()) == ["TS001"]


def test_real_repository_has_no_direction_violation(checker: ModuleType, repo_root: Path) -> None:
    result = checker.check_repository(repo_root, execute_import_linter=False)
    assert [d.render() for d in result.diagnostics] == []
