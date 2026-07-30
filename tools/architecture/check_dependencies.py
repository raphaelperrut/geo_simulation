"""Deterministic dependency-boundary checker for the product roots.

The checker derives bounded contexts from their manifests and validates them
against the canonical DDD ownership and integration matrices. It scans only
tracked Python and TypeScript sources under ``apps/``, ``contexts/`` and
``platform/``. Import Linter is invoked without cache when real importable
Python context packages exist; no package is synthesized to satisfy the tool.
"""

from __future__ import annotations

import argparse
import ast
import csv
import json
import os
import posixpath
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Final

PRODUCT_ROOTS: Final = ("apps", "contexts", "platform")
IGNORED_PARTS: Final = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
}
PYTHON_SUFFIXES: Final = {".py", ".pyi"}
TYPESCRIPT_SUFFIXES: Final = {".ts", ".tsx", ".mts", ".cts"}
CANONICAL_CONTEXT_LAYERS: Final = (
    "domain",
    "application",
    "adapters",
    "contracts-public",
    "tests",
)
CORE_LAYERS: Final = {"domain", "application"}
LAYER_RANK: Final = {"domain": 0, "application": 1, "adapters": 2}
INTERNAL_PREFIXES: Final = ("apps.", "contexts.", "platform.")
INTERNAL_TS_PREFIXES: Final = ("apps/", "contexts/", "platform/")
FORBIDDEN_CORE_IMPORTS: Final = {
    "boto3",
    "botocore",
    "celery",
    "diffusers",
    "django",
    "fastapi",
    "flask",
    "gradio",
    "grpc",
    "httpx",
    "openai",
    "osgeo",
    "psycopg",
    "pydantic",
    "rasterio",
    "redis",
    "requests",
    "sqlalchemy",
    "starlette",
    "tensorflow",
    "torch",
    "transformers",
}
TYPESCRIPT_AST_SCRIPT: Final = r"""
const fs = require("node:fs");
const ts = require("typescript");
const input = JSON.parse(fs.readFileSync(0, "utf8"));
const output = [];
for (const file of [...input.files].sort((a, b) => a.path.localeCompare(b.path))) {
  const kind = file.path.endsWith(".tsx") ? ts.ScriptKind.TSX : ts.ScriptKind.TS;
  const source = ts.createSourceFile(
    file.path,
    file.content,
    ts.ScriptTarget.Latest,
    true,
    kind,
  );
  for (const diagnostic of source.parseDiagnostics) {
    const position = source.getLineAndCharacterOfPosition(diagnostic.start ?? 0);
    output.push({
      kind: "diagnostic",
      path: file.path,
      line: position.line + 1,
      target: file.path,
      code: "TS003",
      message: ts.flattenDiagnosticMessageText(diagnostic.messageText, " "),
    });
  }
  function lineOf(node) {
    return source.getLineAndCharacterOfPosition(node.getStart(source)).line + 1;
  }
  function addImport(node, value) {
    output.push({
      kind: "import",
      path: file.path,
      line: lineOf(node),
      target: value,
    });
  }
  function visit(node) {
    if (
      (ts.isImportDeclaration(node) || ts.isExportDeclaration(node)) &&
      node.moduleSpecifier &&
      ts.isStringLiteralLike(node.moduleSpecifier)
    ) {
      addImport(node, node.moduleSpecifier.text);
    } else if (
      ts.isImportEqualsDeclaration(node) &&
      ts.isExternalModuleReference(node.moduleReference) &&
      node.moduleReference.expression &&
      ts.isStringLiteralLike(node.moduleReference.expression)
    ) {
      addImport(node, node.moduleReference.expression.text);
    } else if (
      ts.isCallExpression(node) &&
      node.expression.kind === ts.SyntaxKind.ImportKeyword
    ) {
      const argument = node.arguments[0];
      if (
        argument &&
        (ts.isStringLiteralLike(argument) || ts.isNoSubstitutionTemplateLiteral(argument))
      ) {
        addImport(node, argument.text);
      } else {
        output.push({
          kind: "diagnostic",
          path: file.path,
          line: lineOf(node),
          target: "import(<non-literal>)",
          code: "TS002",
          message:
            "dynamic import target is not a literal; use a literal module path " +
            "or an explicit adapter",
        });
      }
    }
    ts.forEachChild(node, visit);
  }
  visit(source);
}
output.sort((a, b) =>
  a.path.localeCompare(b.path) ||
  a.line - b.line ||
  (a.target || "").localeCompare(b.target || "") ||
  (a.code || "").localeCompare(b.code || "")
);
process.stdout.write(JSON.stringify(output));
"""


@dataclass(frozen=True, order=True)
class Diagnostic:
    """One stable, actionable checker diagnostic."""

    rule: str
    path: str
    line: int
    target: str
    message: str

    def render(self) -> str:
        return f"{self.rule} {self.path}:{self.line} target={self.target} {self.message}"


@dataclass(frozen=True)
class Context:
    """Canonical context identity derived from a context manifest."""

    name: str
    slug: str
    directory: Path


@dataclass(frozen=True)
class SourceLocation:
    """DDD location for one source or resolved target."""

    area: str
    context: str | None
    layer: str | None


@dataclass(frozen=True)
class PythonImport:
    """One Python import preserving AST semantics for exact resolution."""

    module: str
    member: str | None
    line: int
    kind: str

    @property
    def target(self) -> str:
        if self.member and self.member != "*":
            return f"{self.module}.{self.member}" if self.module else self.member
        return self.module


@dataclass(frozen=True)
class ImportLinterResult:
    """Factual result of the optional Import Linter execution."""

    package_count: int
    executed: bool
    exit_code: int
    output: str


@dataclass(frozen=True)
class CheckResult:
    """Complete deterministic checker result."""

    diagnostics: tuple[Diagnostic, ...]
    tracked_files: int
    python_files: int
    typescript_files: int
    import_linter: ImportLinterResult


class ConfigurationError(RuntimeError):
    """Raised when canonical checker input cannot be read safely."""


def posix(path: Path, root: Path) -> str:
    """Return a repository-relative POSIX path."""

    return path.relative_to(root).as_posix()


def read_csv(path: Path) -> list[dict[str, str]]:
    """Read a UTF-8 CSV, rejecting malformed or duplicate headers."""

    try:
        with path.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames is None or len(reader.fieldnames) != len(set(reader.fieldnames)):
                raise ConfigurationError(f"invalid CSV header: {path}")
            rows = [dict(row) for row in reader]
    except (OSError, UnicodeError, csv.Error) as exc:
        raise ConfigurationError(f"cannot read CSV {path}: {exc}") from exc
    return rows


def load_contexts(
    root: Path,
) -> tuple[dict[str, Context], set[tuple[str, str]], list[Diagnostic]]:
    """Load manifests and validate their projection in canonical DDD matrices."""

    diagnostics: list[Diagnostic] = []
    contexts_root = root / "contexts"
    if not contexts_root.is_dir():
        raise ConfigurationError(f"missing canonical contexts root: {contexts_root}")

    contexts: dict[str, Context] = {}
    context_directories = sorted(path for path in contexts_root.iterdir() if path.is_dir())
    for directory in context_directories:
        manifest_path = directory / "context.json"
        relative_manifest = posix(manifest_path, root)
        if not manifest_path.is_file():
            diagnostics.append(
                Diagnostic(
                    "CFG001",
                    relative_manifest,
                    1,
                    directory.name,
                    "missing context manifest; add contexts/<slug>/context.json",
                )
            )
            continue
        try:
            value = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            diagnostics.append(
                Diagnostic(
                    "CFG001",
                    relative_manifest,
                    1,
                    directory.name,
                    f"unreadable context manifest: {exc}",
                )
            )
            continue
        if not isinstance(value, dict):
            diagnostics.append(
                Diagnostic(
                    "CFG001",
                    relative_manifest,
                    1,
                    directory.name,
                    "manifest must be a JSON object",
                )
            )
            continue
        name = value.get("context")
        slug = value.get("slug")
        allowed = value.get("allowed_cross_context_dependency")
        forbidden = value.get("forbidden")
        expected_forbidden = {
            "cross_context_domain_import",
            "cross_schema_write",
            "cross_context_foreign_key",
            "shared_business_entity",
        }
        valid = (
            isinstance(name, str)
            and name
            and slug == directory.name
            and allowed == "published_contract_or_event_only"
            and isinstance(forbidden, list)
            and set(forbidden) == expected_forbidden
        )
        if not valid:
            diagnostics.append(
                Diagnostic(
                    "CFG001",
                    relative_manifest,
                    1,
                    directory.name,
                    "manifest is inconsistent with canonical slug/cross-context rules",
                )
            )
            continue
        if slug in contexts:
            diagnostics.append(
                Diagnostic(
                    "CFG001",
                    relative_manifest,
                    1,
                    str(slug),
                    "duplicate context slug",
                )
            )
            continue
        contexts[str(slug)] = Context(str(name), str(slug), directory)

    ownership_path = root / "03-architecture/ddd/CONTEXT_OWNERSHIP_MATRIX.csv"
    integration_path = root / "03-architecture/ddd/CONTEXT_INTEGRATION_MATRIX.csv"
    ownership_rows = read_csv(ownership_path)
    integration_rows = read_csv(integration_path)
    manifest_names = {context.name for context in contexts.values()}
    ownership_names = {row.get("domain_owner", "") for row in ownership_rows}
    ownership_names.discard("")
    if manifest_names != ownership_names:
        diagnostics.append(
            Diagnostic(
                "CFG002",
                posix(ownership_path, root),
                1,
                "contexts",
                "ownership contexts differ from manifests "
                f"missing={sorted(manifest_names - ownership_names)} "
                f"extra={sorted(ownership_names - manifest_names)}",
            )
        )
    for context in contexts.values():
        rows = [row for row in ownership_rows if row.get("domain_owner") == context.name]
        aggregates = {row.get("aggregate", "") for row in rows}
        if not rows or "" in aggregates or len(aggregates) != len(rows):
            diagnostics.append(
                Diagnostic(
                    "CFG002",
                    posix(ownership_path, root),
                    1,
                    context.name,
                    "context must have unique non-empty aggregate ownership rows",
                )
            )
        if any(
            row.get("write_owner") != context.name
            or row.get("path_owner") != context.name
            or row.get("public_contract_owner") != context.name
            or row.get("cross_context_reference_rule") != "opaque_id_or_published_contract"
            for row in rows
        ):
            diagnostics.append(
                Diagnostic(
                    "CFG002",
                    posix(ownership_path, root),
                    1,
                    context.name,
                    "ownership row conflicts with canonical context ownership",
                )
            )

    integration_keys: set[tuple[str, str]] = set()
    allowed_public_dependencies: set[tuple[str, str]] = set()
    slug_by_name = {context.name: context.slug for context in contexts.values()}
    for index, row in enumerate(integration_rows, start=2):
        upstream = row.get("upstream", "")
        downstream = row.get("downstream", "")
        key = (upstream, downstream)
        invalid = (
            upstream not in manifest_names
            or downstream not in manifest_names
            or upstream == downstream
            or key in integration_keys
            or not row.get("mode")
            or not row.get("published_language")
            or not row.get("ddd_relationship")
        )
        if invalid:
            diagnostics.append(
                Diagnostic(
                    "CFG003",
                    posix(integration_path, root),
                    index,
                    f"{upstream}->{downstream}",
                    "integration row is unknown, duplicate, self-referential, or incomplete",
                )
            )
        else:
            allowed_public_dependencies.add((slug_by_name[downstream], slug_by_name[upstream]))
        integration_keys.add(key)
    return contexts, allowed_public_dependencies, diagnostics


def tracked_sources(root: Path) -> list[Path]:
    """List tracked product sources, falling back to a deterministic temp-tree walk."""

    completed = subprocess.run(
        ["git", "-C", str(root), "ls-files", "--", *PRODUCT_ROOTS],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    candidates: list[Path]
    if completed.returncode == 0:
        candidates = [root / line for line in completed.stdout.splitlines() if line]
    else:
        candidates = [
            path
            for product_root in PRODUCT_ROOTS
            if (root / product_root).is_dir()
            for path in (root / product_root).rglob("*")
            if path.is_file()
        ]
    return sorted(
        (
            path
            for path in candidates
            if path.suffix.lower() in PYTHON_SUFFIXES | TYPESCRIPT_SUFFIXES
            and not any(part in IGNORED_PARTS for part in path.parts)
        ),
        key=lambda path: posix(path, root),
    )


def source_location(relative_path: str, contexts: dict[str, Context]) -> SourceLocation:
    """Classify a repository-relative source path."""

    parts = PurePosixPath(relative_path).parts
    if len(parts) >= 2 and parts[0] == "contexts":
        if len(parts) == 2 and parts[1] == "__init__.py":
            return SourceLocation("contexts-package-glue", None, None)
        slug = parts[1]
        if len(parts) == 3 and parts[2] == "__init__.py":
            return SourceLocation("context-package-glue", slug, None)
        if len(parts) == 3 and parts[2] in CANONICAL_CONTEXT_LAYERS:
            return SourceLocation("context", slug, parts[2])
        if len(parts) < 4:
            return SourceLocation("context-invalid-layer", slug, None)
        layer = parts[2]
        if layer not in CANONICAL_CONTEXT_LAYERS:
            return SourceLocation("context-invalid-layer", slug, layer)
        return SourceLocation("context", slug if slug in contexts else slug, layer)
    if len(parts) >= 2 and parts[0] == "apps":
        return SourceLocation(f"app:{parts[1]}", None, None)
    if parts and parts[0] == "platform":
        return SourceLocation("platform", None, None)
    return SourceLocation("other", None, None)


def module_path(relative_path: str) -> str:
    """Convert a Python source path to its dotted import name."""

    path = PurePosixPath(relative_path)
    parts = list(path.with_suffix("").parts)
    if parts and parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def python_module_index(paths: Sequence[Path], root: Path) -> dict[str, str]:
    """Index exact Python modules and packages without importing analyzed code."""

    index: dict[str, str] = {}
    for path in paths:
        relative = PurePosixPath(posix(path, root))
        for parent in relative.parents:
            if not parent.parts or parent.parts[0] not in PRODUCT_ROOTS:
                continue
            index.setdefault(".".join(parent.parts), parent.as_posix())
        index[module_path(relative.as_posix())] = relative.as_posix()
    return index


def python_imports(path: Path, root: Path) -> tuple[list[PythonImport], list[Diagnostic]]:
    """Parse one Python file while preserving Import versus ImportFrom semantics."""

    relative = posix(path, root)
    try:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=relative)
    except (OSError, UnicodeError, SyntaxError) as exc:
        line = exc.lineno if isinstance(exc, SyntaxError) and exc.lineno else 1
        return [], [
            Diagnostic(
                "PY000",
                relative,
                line,
                relative,
                f"cannot parse Python source safely: {exc}",
            )
        ]

    importer_module = module_path(relative)
    importer_parts = importer_module.split(".") if importer_module else []
    package_parts = importer_parts if path.name == "__init__.py" else importer_parts[:-1]
    imports: list[PythonImport] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(
                PythonImport(alias.name, None, node.lineno, "import") for alias in node.names
            )
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                keep = len(package_parts) - node.level + 1
                if keep < 0:
                    imports.append(
                        PythonImport(
                            "<invalid-relative-import>",
                            None,
                            node.lineno,
                            "from",
                        )
                    )
                    continue
                prefix = package_parts[:keep]
                if node.module:
                    prefix.extend(node.module.split("."))
                target = ".".join(prefix)
            else:
                target = node.module or ""
            imports.extend(
                PythonImport(target, alias.name, node.lineno, "from") for alias in node.names
            )
    return imports, []


def resolve_typescript(
    importer: str,
    target: str,
    typescript_files: set[str],
) -> str | None:
    """Resolve a supported relative or root-relative TypeScript import."""

    if target.startswith("."):
        base = (PurePosixPath(importer).parent / target).as_posix()
    elif target.startswith(INTERNAL_TS_PREFIXES):
        base = target
    else:
        return None
    normalized = posixpath.normpath(PurePosixPath(base).as_posix())
    while normalized.startswith("./"):
        normalized = normalized[2:]
    candidates = [
        normalized,
        *(normalized + suffix for suffix in sorted(TYPESCRIPT_SUFFIXES)),
        *(f"{normalized}/index{suffix}" for suffix in sorted(TYPESCRIPT_SUFFIXES)),
    ]
    return next((candidate for candidate in candidates if candidate in typescript_files), None)


def typescript_imports(
    paths: Sequence[Path],
    root: Path,
    *,
    node_executable: str = "node",
) -> tuple[dict[str, list[tuple[str, int]]], list[Diagnostic]]:
    """Parse TypeScript/TSX with the pinned Compiler API via structured stdin."""

    files: list[dict[str, str]] = []
    for path in sorted(paths, key=lambda item: posix(item, root)):
        relative = posix(path, root)
        try:
            files.append(
                {
                    "path": relative,
                    "content": path.read_text(encoding="utf-8"),
                }
            )
        except (OSError, UnicodeError) as exc:
            return {}, [
                Diagnostic(
                    "TS000",
                    relative,
                    1,
                    relative,
                    f"cannot read TypeScript source: {exc}",
                )
            ]
    if not files:
        return {}, []
    try:
        parser_root = Path(__file__).resolve().parents[2]
        completed = subprocess.run(
            [node_executable, "-e", TYPESCRIPT_AST_SCRIPT],
            cwd=parser_root,
            input=json.dumps({"files": files}, ensure_ascii=False),
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as exc:
        first_path = files[0]["path"]
        return {}, [
            Diagnostic(
                "TS000",
                first_path,
                1,
                "typescript-compiler-api",
                f"Node/TypeScript parser unavailable: {exc}",
            )
        ]
    if completed.returncode != 0:
        first_path = files[0]["path"]
        detail = " ".join(
            part.strip() for part in (completed.stdout, completed.stderr) if part.strip()
        )
        return {}, [
            Diagnostic(
                "TS000",
                first_path,
                1,
                "typescript-compiler-api",
                f"Node/TypeScript parser failed with exit {completed.returncode}: {detail}",
            )
        ]
    try:
        payload = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        first_path = files[0]["path"]
        return {}, [
            Diagnostic(
                "TS000",
                first_path,
                1,
                "typescript-compiler-api",
                f"Node/TypeScript parser returned invalid JSON: {exc}",
            )
        ]
    if not isinstance(payload, list):
        first_path = files[0]["path"]
        return {}, [
            Diagnostic(
                "TS000",
                first_path,
                1,
                "typescript-compiler-api",
                "Node/TypeScript parser returned a non-list payload",
            )
        ]
    imports: dict[str, list[tuple[str, int]]] = {file["path"]: [] for file in files}
    diagnostics: list[Diagnostic] = []
    for item in payload:
        if not isinstance(item, dict):
            return {}, [
                Diagnostic(
                    "TS000",
                    files[0]["path"],
                    1,
                    "typescript-compiler-api",
                    "Node/TypeScript parser returned a malformed result item",
                )
            ]
        path_value = item.get("path")
        line_value = item.get("line")
        target_value = item.get("target")
        if (
            not isinstance(path_value, str)
            or path_value not in imports
            or not isinstance(line_value, int)
            or not isinstance(target_value, str)
        ):
            return {}, [
                Diagnostic(
                    "TS000",
                    files[0]["path"],
                    1,
                    "typescript-compiler-api",
                    "Node/TypeScript parser returned invalid path, line, or target data",
                )
            ]
        if item.get("kind") == "import":
            imports[path_value].append((target_value, line_value))
        elif item.get("kind") == "diagnostic":
            code = item.get("code")
            message = item.get("message")
            if isinstance(code, str) and isinstance(message, str):
                diagnostics.append(Diagnostic(code, path_value, line_value, target_value, message))
            else:
                return {}, [
                    Diagnostic(
                        "TS000",
                        files[0]["path"],
                        1,
                        "typescript-compiler-api",
                        "Node/TypeScript parser returned an invalid diagnostic",
                    )
                ]
        else:
            return {}, [
                Diagnostic(
                    "TS000",
                    files[0]["path"],
                    1,
                    "typescript-compiler-api",
                    "Node/TypeScript parser returned an unknown result kind",
                )
            ]
    for path_value in imports:
        imports[path_value].sort(key=lambda item: (item[1], item[0]))
    return imports, sorted(set(diagnostics))


def layer_diagnostics(
    relative_path: str,
    location: SourceLocation,
) -> list[Diagnostic]:
    """Reject source files outside exact canonical context layers."""

    if location.area != "context-invalid-layer":
        return []
    found = location.layer or "<missing>"
    allowed = ",".join(CANONICAL_CONTEXT_LAYERS)
    return [
        Diagnostic(
            "LAY001",
            relative_path,
            1,
            found,
            f"found_layer={found} allowed_layers={allowed} "
            "expected=move the source into one exact canonical layer",
        )
    ]


def is_test_location(location: SourceLocation) -> bool:
    """Return whether a source belongs to the canonical context tests layer."""

    return location.area == "context" and location.layer == "tests"


def boundary_diagnostics(
    importer: str,
    target_path: str,
    target_text: str,
    line: int,
    contexts: dict[str, Context],
    allowed_public_dependencies: set[tuple[str, str]],
) -> list[Diagnostic]:
    """Apply canonical DDD boundaries to one resolved internal edge."""

    source = source_location(importer, contexts)
    target = source_location(target_path, contexts)
    diagnostics: list[Diagnostic] = []
    detail = (
        f"importer={importer} source_context={source.context or 'N/A'} "
        f"target_context={target.context or 'N/A'}"
    )
    if is_test_location(source):
        return diagnostics
    if is_test_location(target):
        diagnostics.append(
            Diagnostic(
                "DEP004",
                importer,
                line,
                target_text,
                f"{detail} expected=production code must not import context test helpers",
            )
        )
    if source.context is not None and target.area == "context" and source.context != target.context:
        public_allowed = (
            target.layer == "contracts-public"
            and target.context is not None
            and (source.context, target.context) in allowed_public_dependencies
        )
        if not public_allowed:
            expected = (
                "consume only a canonically authorized contracts-public surface"
                if target.layer == "contracts-public"
                else "use a local port plus an authorized published contract/event"
            )
            diagnostics.append(
                Diagnostic(
                    "DEP001",
                    importer,
                    line,
                    target_text,
                    f"{detail} target_layer={target.layer or '<missing>'} expected={expected}",
                )
            )
    if (
        source.area == "context"
        and target.area == "context"
        and source.context == target.context
        and source.layer in LAYER_RANK
        and target.layer in LAYER_RANK
        and LAYER_RANK[source.layer] < LAYER_RANK[target.layer]
    ):
        diagnostics.append(
            Diagnostic(
                "DEP002",
                importer,
                line,
                target_text,
                f"{detail} direction={source.layer}->{target.layer} "
                "expected=adapters -> application -> domain",
            )
        )
    if source.area == "app:web" and target.area == "context" and target.layer != "contracts-public":
        diagnostics.append(
            Diagnostic(
                "FE001",
                importer,
                line,
                target_text,
                f"{detail} expected=frontend may import only published context contracts",
            )
        )
    if source.area in {"app:worker-cpu", "app:worker-gpu"} and target.area == "app:api":
        diagnostics.append(
            Diagnostic(
                "WK001",
                importer,
                line,
                target_text,
                f"{detail} expected=worker calls application services/ports, "
                "not internal HTTP routes",
            )
        )
    return diagnostics


def cycle_diagnostics(graph: dict[str, set[str]], rule: str) -> list[Diagnostic]:
    """Return one canonical diagnostic for every strongly connected cycle."""

    index = 0
    stack: list[str] = []
    indexes: dict[str, int] = {}
    lowlinks: dict[str, int] = {}
    on_stack: set[str] = set()
    components: list[list[str]] = []

    def visit(node: str) -> None:
        nonlocal index
        indexes[node] = index
        lowlinks[node] = index
        index += 1
        stack.append(node)
        on_stack.add(node)
        for neighbor in sorted(graph.get(node, set())):
            if neighbor not in indexes:
                visit(neighbor)
                lowlinks[node] = min(lowlinks[node], lowlinks[neighbor])
            elif neighbor in on_stack:
                lowlinks[node] = min(lowlinks[node], indexes[neighbor])
        if lowlinks[node] != indexes[node]:
            return
        component: list[str] = []
        while stack:
            member = stack.pop()
            on_stack.remove(member)
            component.append(member)
            if member == node:
                break
        components.append(sorted(component))

    for node in sorted(graph):
        if node not in indexes:
            visit(node)

    diagnostics: list[Diagnostic] = []
    for component in sorted(components):
        if len(component) == 1 and component[0] not in graph.get(component[0], set()):
            continue
        members = set(component)
        start = min(component)
        chain = [start]
        current = start
        visited = {start}
        while True:
            choices = sorted(graph.get(current, set()) & members)
            if not choices:
                break
            closing = next((item for item in choices if item == start), None)
            if closing is not None and len(chain) > 1:
                chain.append(start)
                break
            next_node = next((item for item in choices if item not in visited), choices[0])
            chain.append(next_node)
            if next_node in visited:
                break
            visited.add(next_node)
            current = next_node
        diagnostics.append(
            Diagnostic(
                rule,
                start,
                1,
                start,
                f"cycle={' -> '.join(chain)} expected=remove the circular dependency",
            )
        )
    return diagnostics


def importable_context_packages(root: Path, contexts: dict[str, Context]) -> list[str]:
    """Return real importable context packages without creating package markers."""

    if not (root / "contexts/__init__.py").is_file():
        return []
    return [
        f"contexts.{slug}"
        for slug in sorted(contexts)
        if (root / f"contexts/{slug}/__init__.py").is_file()
    ]


def import_linter_configuration(
    root: Path,
    packages: Sequence[str],
    allowed_public_dependencies: set[tuple[str, str]],
) -> str:
    """Build deterministic Import Linter configuration from real canonical packages."""

    lines = ["[importlinter]", "root_packages =", "    contexts"]
    contract_count = 0
    for package in packages:
        layer_modules = [
            f"{package}.{layer}"
            for layer in ("adapters", "application", "domain")
            if (root / Path(*f"{package}.{layer}".split(".")) / "__init__.py").is_file()
        ]
        if len(layer_modules) >= 2:
            contract_count += 1
            lines.extend(
                [
                    "",
                    f"[importlinter:contract:layers-{package.replace('.', '-')}]",
                    f"name = Canonical layers for {package}",
                    "type = layers",
                    "layers =",
                    *(f"    {module}" for module in layer_modules),
                ]
            )
    for source_package in packages:
        source_slug = source_package.rsplit(".", maxsplit=1)[-1]
        source_modules = [
            f"{source_package}.{layer}"
            for layer in ("adapters", "application", "domain", "contracts_public")
            if (root / Path(*f"{source_package}.{layer}".split(".")) / "__init__.py").is_file()
        ]
        forbidden_modules = [
            f"{target_package}.{layer}"
            for target_package in packages
            if target_package != source_package
            for layer in ("adapters", "application", "domain", "contracts_public")
            if layer != "contracts_public"
            or (
                source_slug,
                target_package.rsplit(".", maxsplit=1)[-1],
            )
            not in allowed_public_dependencies
            if (root / Path(*f"{target_package}.{layer}".split(".")) / "__init__.py").is_file()
        ]
        if source_modules and forbidden_modules:
            contract_count += 1
            lines.extend(
                [
                    "",
                    f"[importlinter:contract:cross-{source_package.replace('.', '-')}]",
                    f"name = No unauthorized cross-context imports from {source_package}",
                    "type = forbidden",
                    "source_modules =",
                    *(f"    {module}" for module in source_modules),
                    "forbidden_modules =",
                    *(f"    {module}" for module in forbidden_modules),
                ]
            )
    if contract_count == 0:
        raise ConfigurationError(
            "importable context packages exist but no canonical Import Linter contract "
            "can be generated; materialize at least two canonical layers"
        )
    return "\n".join(lines) + "\n"


def run_import_linter(
    root: Path,
    contexts: dict[str, Context],
    allowed_public_dependencies: set[tuple[str, str]],
) -> ImportLinterResult:
    """Execute Import Linter 2.13 with a generated config and no cache."""

    packages = importable_context_packages(root, contexts)
    if not packages:
        return ImportLinterResult(0, False, 0, "no importable Python context packages")
    configuration = import_linter_configuration(
        root,
        packages,
        allowed_public_dependencies,
    )
    with tempfile.TemporaryDirectory(prefix="found-0002-import-linter-") as temporary:
        config_path = Path(temporary) / "importlinter.ini"
        config_path.write_text(configuration, encoding="utf-8", newline="\n")
        invocation = (
            "import sys; from importlinter.cli import lint_imports; "
            "sys.exit(lint_imports(config_filename=sys.argv[1], "
            "no_cache=True, is_debug_mode=True))"
        )
        environment = dict(os.environ)
        environment["NO_COLOR"] = "1"
        existing_pythonpath = environment.get("PYTHONPATH")
        environment["PYTHONPATH"] = (
            str(root)
            if not existing_pythonpath
            else os.pathsep.join((str(root), existing_pythonpath))
        )
        completed = subprocess.run(
            [sys.executable, "-c", invocation, str(config_path)],
            cwd=root,
            env=environment,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        output = "\n".join(
            part.strip() for part in (completed.stdout, completed.stderr) if part.strip()
        )
        output = output.replace(str(config_path), "<temporary-config>")
        return ImportLinterResult(
            len(packages),
            True,
            completed.returncode,
            output,
        )


def check_repository(root: Path, *, execute_import_linter: bool = True) -> CheckResult:
    """Run all checks against one repository or deterministic fixture root."""

    root = root.resolve()
    contexts, allowed_public_dependencies, diagnostics = load_contexts(root)
    sources = tracked_sources(root)
    python_paths = [path for path in sources if path.suffix.lower() in PYTHON_SUFFIXES]
    typescript_paths = [path for path in sources if path.suffix.lower() in TYPESCRIPT_SUFFIXES]
    locations = {
        posix(path, root): source_location(posix(path, root), contexts) for path in sources
    }
    for relative_path, location in locations.items():
        diagnostics.extend(layer_diagnostics(relative_path, location))
    production_python_paths = [
        path for path in python_paths if not is_test_location(locations[posix(path, root)])
    ]
    production_typescript_paths = [
        path for path in typescript_paths if not is_test_location(locations[posix(path, root)])
    ]
    python_modules = python_module_index(python_paths, root)
    typescript_files = {posix(path, root) for path in typescript_paths}
    python_graph: dict[str, set[str]] = {
        posix(path, root): set() for path in production_python_paths
    }
    typescript_graph: dict[str, set[str]] = {
        posix(path, root): set() for path in production_typescript_paths
    }

    for path in python_paths:
        importer = posix(path, root)
        imports, parse_diagnostics = python_imports(path, root)
        diagnostics.extend(parse_diagnostics)
        source = source_location(importer, contexts)
        for import_spec in imports:
            target = import_spec.target
            line = import_spec.line
            if source.area == "context-package-glue":
                diagnostics.append(
                    Diagnostic(
                        "LAY002",
                        importer,
                        line,
                        target,
                        "context root __init__.py contains an architectural import; "
                        "expected=keep package glue empty or move the import into one "
                        "canonical layer",
                    )
                )
            top_level = import_spec.module.split(".", 1)[0]
            if (
                source.area == "context"
                and source.layer in CORE_LAYERS
                and top_level in FORBIDDEN_CORE_IMPORTS
            ):
                diagnostics.append(
                    Diagnostic(
                        "DEP003",
                        importer,
                        line,
                        target,
                        f"source_context={source.context} layer={source.layer} "
                        "expected=translate framework/infrastructure types in an adapter",
                    )
                )
            if import_spec.module == "<invalid-relative-import>":
                diagnostics.append(
                    Diagnostic(
                        "RES001",
                        importer,
                        line,
                        target,
                        "relative import escapes its package; use a resolvable internal module",
                    )
                )
                continue
            internal = import_spec.module.startswith(INTERNAL_PREFIXES)
            resolved: str | None = None
            if import_spec.module in python_modules:
                resolved = python_modules[import_spec.module]
                if (
                    import_spec.kind == "from"
                    and import_spec.member not in {None, "*"}
                    and f"{import_spec.module}.{import_spec.member}" in python_modules
                ):
                    resolved = python_modules[f"{import_spec.module}.{import_spec.member}"]
            if internal and resolved is None:
                diagnostics.append(
                    Diagnostic(
                        "RES001",
                        importer,
                        line,
                        target,
                        "internal Python import is unresolved; fix the module path",
                    )
                )
                continue
            if resolved is None:
                continue
            if importer in python_graph and resolved in python_graph:
                python_graph[importer].add(resolved)
            diagnostics.extend(
                boundary_diagnostics(
                    importer,
                    resolved,
                    target,
                    line,
                    contexts,
                    allowed_public_dependencies,
                )
            )

    typescript_import_map, parse_diagnostics = typescript_imports(
        typescript_paths,
        root,
    )
    diagnostics.extend(parse_diagnostics)
    for path in typescript_paths:
        importer = posix(path, root)
        source = source_location(importer, contexts)
        for target, line in typescript_import_map.get(importer, []):
            if source.area == "context-package-glue":
                diagnostics.append(
                    Diagnostic(
                        "LAY002",
                        importer,
                        line,
                        target,
                        "context root package glue contains an architectural import; "
                        "expected=move the import into one canonical layer",
                    )
                )
            internal = target.startswith(".") or target.startswith(INTERNAL_TS_PREFIXES)
            resolved = resolve_typescript(importer, target, typescript_files)
            if internal and resolved is None:
                diagnostics.append(
                    Diagnostic(
                        "RES001",
                        importer,
                        line,
                        target,
                        "internal TypeScript import is unresolved; fix the module path",
                    )
                )
                continue
            if resolved is None:
                continue
            if importer in typescript_graph and resolved in typescript_graph:
                typescript_graph[importer].add(resolved)
            diagnostics.extend(
                boundary_diagnostics(
                    importer,
                    resolved,
                    target,
                    line,
                    contexts,
                    allowed_public_dependencies,
                )
            )

    diagnostics.extend(cycle_diagnostics(python_graph, "PY001"))
    diagnostics.extend(cycle_diagnostics(typescript_graph, "TS001"))

    if execute_import_linter:
        try:
            import_linter = run_import_linter(
                root,
                contexts,
                allowed_public_dependencies,
            )
        except (ConfigurationError, OSError) as exc:
            import_linter = ImportLinterResult(0, False, 2, str(exc))
            diagnostics.append(
                Diagnostic(
                    "IL001",
                    "contexts",
                    1,
                    "import-linter",
                    f"Import Linter configuration/execution failed: {exc}",
                )
            )
        if import_linter.executed and import_linter.exit_code != 0:
            diagnostics.append(
                Diagnostic(
                    "IL001",
                    "contexts",
                    1,
                    "import-linter",
                    "Import Linter reported a forbidden dependency; "
                    f"details={import_linter.output}",
                )
            )
    else:
        package_count = len(importable_context_packages(root, contexts))
        import_linter = ImportLinterResult(
            package_count,
            False,
            0,
            "execution disabled by test caller",
        )

    return CheckResult(
        tuple(sorted(set(diagnostics))),
        len(production_python_paths) + len(production_typescript_paths),
        len(production_python_paths),
        len(production_typescript_paths),
        import_linter,
    )


def parser() -> argparse.ArgumentParser:
    """Build the stable command-line interface."""

    value = argparse.ArgumentParser(description=__doc__)
    value.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[2],
        help="repository root (default: inferred from this script)",
    )
    return value


def main(argv: Sequence[str] | None = None) -> int:
    """Run the checker and emit deterministic diagnostics and a factual summary."""

    arguments = parser().parse_args(argv)
    try:
        result = check_repository(arguments.root)
    except ConfigurationError as exc:
        print(f"CFG000 configuration error: {exc}")
        return 2
    for diagnostic in result.diagnostics:
        print(diagnostic.render())
    print(
        "SUMMARY "
        f"tracked_sources={result.tracked_files} "
        f"python_files={result.python_files} "
        f"typescript_files={result.typescript_files} "
        f"import_linter_packages={result.import_linter.package_count} "
        f"import_linter_executed={str(result.import_linter.executed).lower()} "
        f"violations={len(result.diagnostics)}"
    )
    if result.import_linter.package_count == 0:
        print(
            "IMPORT_LINTER_PACKAGES=0; no real importable Python context packages "
            "exist, so real-tree Import Linter boundaries were not exercised"
        )
    return 1 if result.diagnostics else 0


if __name__ == "__main__":
    raise SystemExit(main())
