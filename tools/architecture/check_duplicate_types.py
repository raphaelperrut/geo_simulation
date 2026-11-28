"""Fail when one public class is defined in more than one domain/application module.

Scope (AGENTS.md: no duplicated definitions): inside one bounded context, the same public
class name must not be defined in two modules of ``contexts/<ctx>/{domain,application}``, and
a context must not redefine a class that ``platform/`` already defines. Contexts keep their own
language (ADR-041), so the same name in two *different* contexts is not a violation.
"""

from __future__ import annotations

import argparse
import ast
import sys
from collections import defaultdict
from pathlib import Path
from typing import Final

LAYERS: Final = ("domain", "application")
# (context, class) -> justification. Keep empty unless a duplicate is explicitly justified.
ALLOWLIST: Final[dict[tuple[str, str], str]] = {
    ("catalog", "DataSource"): (
        "known debt FOUND-0032 (provider_policy.py) x GEO-0102 (geo_0102_*.py): divergent published "
        "contracts; unifying needs an architecture decision or contract versioning (out of FOUND-0058)"
    ),
    ("catalog", "ProviderPolicy"): (
        "known debt FOUND-0032 (PROVIDER_POLICY.md contract) x GEO-0102: divergent published "
        "contracts; unifying needs an architecture decision or contract versioning (out of FOUND-0058)"
    ),
    ("processing", "LogEntry"): (
        "diagnostic_bundle.LogEntry is a redacted snapshot row (timestamp, level, message) of the "
        "FOUND-0043 bundle; logging.LogEntry is the structured log record with tenant/correlation"
    ),
    ("processing", "MetricSample"): (
        "diagnostic_bundle.MetricSample is a name/value/unit snapshot of the FOUND-0043 bundle; "
        "metrics.MetricSample is bound to a MetricDefinition and a closed label schema"
    ),
}


def public_classes(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    return [n.name for n in tree.body if isinstance(n, ast.ClassDef) and not n.name.startswith("_")]


def iter_sources(directory: Path) -> list[Path]:
    return sorted(
        p
        for p in directory.rglob("*.py")
        if p.is_file() and "tests" not in p.relative_to(directory).parts
    )


def find_duplicates(root: Path, allowlist: dict[tuple[str, str], str] | None = None) -> list[str]:
    allowed = ALLOWLIST if allowlist is None else allowlist
    problems: list[str] = []
    platform_defs: dict[str, list[str]] = defaultdict(list)
    platform_root = root / "platform"
    if platform_root.is_dir():
        for path in iter_sources(platform_root):
            for name in public_classes(path):
                platform_defs[name].append(path.relative_to(root).as_posix())
    contexts_root = root / "contexts"
    if not contexts_root.is_dir():
        return problems
    for context in sorted(p for p in contexts_root.iterdir() if p.is_dir()):
        defs: dict[str, list[str]] = defaultdict(list)
        for layer in LAYERS:
            layer_dir = context / layer
            if not layer_dir.is_dir():
                continue
            for path in iter_sources(layer_dir):
                for name in public_classes(path):
                    defs[name].append(path.relative_to(root).as_posix())
        for name, where in sorted(defs.items()):
            if (context.name, name) in allowed:
                continue
            if len(where) > 1:
                problems.append(f"{name} defined in several modules: {', '.join(where)}")
            if name in platform_defs:
                platform = ", ".join(platform_defs[name])
                problems.append(f"{name} defined in {where[0]} and in platform: {platform}")
    for (owner, class_name), reason in allowed.items():
        if not reason.strip():
            problems.append(f"allowlist entry {owner}.{class_name} needs a justification")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args(argv)
    problems = find_duplicates(args.root.resolve())
    for problem in problems:
        print(f"DUPLICATE TYPE: {problem}", file=sys.stderr)
    if problems:
        return 1
    print("duplicate-type check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
