from __future__ import annotations

import argparse as _argparse
import sys as _sys
from collections.abc import Sequence as _Sequence
from pathlib import Path as _Path

_CONTEXTS = (
    "identity",
    "projects",
    "catalog",
    "raster",
    "editing",
    "segmentation",
    "ai",
    "storage",
    "processing",
    "analysis",
)
_LAYERS = ("domain", "application")
_ALLOWED_CONTENT = (b"", b"\n")
_MARKER_PATHS = (
    _Path("contexts/__init__.py"),
    *(
        _Path("contexts") / context / layer / "__init__.py"
        for context in _CONTEXTS
        for layer in ("", *_LAYERS)
    ),
)


def _repository_root() -> _Path:
    return _Path(__file__).resolve().parents[2]


def _required_directories(root: _Path) -> tuple[_Path, ...]:
    contexts_root = root / "contexts"
    return (
        contexts_root,
        *(contexts_root / context / layer for context in _CONTEXTS for layer in ("", *_LAYERS)),
    )


def _discover_markers(root: _Path) -> set[_Path]:
    contexts_root = root / "contexts"
    discovered = {contexts_root / "__init__.py"}
    for context in _CONTEXTS:
        context_root = contexts_root / context
        if context_root.is_dir():
            discovered.update(context_root.rglob("__init__.py"))
    return {path.relative_to(root) for path in discovered if path.is_file()}


def _structural_errors(root: _Path) -> list[str]:
    return [
        f"required directory missing: {path.relative_to(root).as_posix()}"
        for path in _required_directories(root)
        if not path.is_dir()
    ]


def _content_errors(root: _Path) -> list[str]:
    errors: list[str] = []
    for relative in _MARKER_PATHS:
        marker = root / relative
        if marker.is_file() and marker.read_bytes() not in _ALLOWED_CONTENT:
            errors.append(f"marker contains unauthorized content: {relative.as_posix()}")
    return errors


def _unexpected_errors(root: _Path) -> list[str]:
    expected = set(_MARKER_PATHS)
    return [
        f"unexpected marker in canonical scope: {path.as_posix()}"
        for path in sorted(_discover_markers(root) - expected)
    ]


def _check(root: _Path) -> list[str]:
    errors = _structural_errors(root)
    if errors:
        return errors
    errors.extend(
        f"marker missing: {relative.as_posix()}"
        for relative in _MARKER_PATHS
        if not (root / relative).is_file()
    )
    errors.extend(_content_errors(root))
    errors.extend(_unexpected_errors(root))
    return errors


def _write(root: _Path) -> tuple[list[str], int]:
    errors = _structural_errors(root)
    errors.extend(_content_errors(root))
    errors.extend(_unexpected_errors(root))
    if errors:
        return errors, 0
    created = 0
    for relative in _MARKER_PATHS:
        marker = root / relative
        if not marker.exists():
            marker.write_bytes(b"")
            created += 1
    return [], created


def _build_parser() -> _argparse.ArgumentParser:
    parser = _argparse.ArgumentParser(
        description="Validate or materialize the canonical context package markers."
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="validate without writing")
    mode.add_argument("--write", action="store_true", help="create missing empty markers")
    return parser


def main(argv: _Sequence[str] | None = None, *, root: _Path | None = None) -> int:
    args = _build_parser().parse_args(argv)
    target_root = _repository_root() if root is None else root.resolve()
    if args.write:
        errors, created = _write(target_root)
        if not errors:
            print(f"context skeleton conforms: markers=31 created={created}")
            return 0
    else:
        errors = _check(target_root)
        if not errors:
            print("context skeleton conforms: markers=31 created=0")
            return 0
    for error in errors:
        print(f"ERROR {error}", file=_sys.stderr)
    print(f"context skeleton invalid: errors={len(errors)}", file=_sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
