from __future__ import annotations

import argparse as _argparse
import stat as _stat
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


def _inspect_marker(root: _Path, relative: _Path) -> tuple[str, str | None]:
    marker = root / relative
    try:
        mode = marker.lstat().st_mode
    except FileNotFoundError:
        return "missing", None
    except OSError as error:
        return "invalid", (
            f"marker cannot be inspected: {relative.as_posix()} ({type(error).__name__})"
        )
    if _stat.S_ISLNK(mode):
        return "invalid", f"marker must not be a symlink: {relative.as_posix()}"
    if not _stat.S_ISREG(mode):
        return "invalid", f"marker path is not a regular file: {relative.as_posix()}"
    try:
        content = marker.read_bytes()
    except OSError as error:
        return "invalid", (f"marker cannot be read: {relative.as_posix()} ({type(error).__name__})")
    if content != b"":
        return "invalid", f"marker contains unauthorized content: {relative.as_posix()}"
    return "conforming", None


def _inspect_markers(root: _Path) -> tuple[list[str], list[_Path], int]:
    errors: list[str] = []
    missing: list[_Path] = []
    conforming = 0
    for relative in _MARKER_PATHS:
        state, error = _inspect_marker(root, relative)
        if state == "missing":
            missing.append(relative)
        elif error is not None:
            errors.append(error)
        else:
            conforming += 1
    return errors, missing, conforming


def _unexpected_errors(root: _Path) -> list[str]:
    expected = set(_MARKER_PATHS)
    return [
        f"unexpected marker in canonical scope: {path.as_posix()}"
        for path in sorted(_discover_markers(root) - expected)
    ]


def _validate(root: _Path) -> tuple[list[str], int]:
    errors = _structural_errors(root)
    if errors:
        return errors, 0
    marker_errors, missing, conforming = _inspect_markers(root)
    errors.extend(f"marker missing: {relative.as_posix()}" for relative in missing)
    errors.extend(marker_errors)
    errors.extend(_unexpected_errors(root))
    return errors, conforming


def _check(root: _Path) -> list[str]:
    return _validate(root)[0]


def _write(root: _Path) -> tuple[list[str], int, int]:
    errors = _structural_errors(root)
    if errors:
        return errors, 0, 0
    marker_errors, missing, conforming = _inspect_markers(root)
    errors.extend(marker_errors)
    errors.extend(_unexpected_errors(root))
    if errors:
        return errors, conforming, 0
    created = 0
    for relative in missing:
        marker = root / relative
        try:
            with marker.open("xb"):
                pass
        except OSError as error:
            final_errors, final_count = _validate(root)
            creation_error = (
                f"marker could not be created exclusively: {relative.as_posix()} "
                f"({type(error).__name__})"
            )
            return [creation_error, *final_errors], final_count, created
        else:
            created += 1
    final_errors, final_count = _validate(root)
    return final_errors, final_count, created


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
        errors, marker_count, created = _write(target_root)
        if not errors:
            print(f"context skeleton conforms: markers={marker_count} created={created}")
            return 0
    else:
        errors, marker_count = _validate(target_root)
        if not errors:
            print(f"context skeleton conforms: markers={marker_count} created=0")
            return 0
    for error in errors:
        print(f"ERROR {error}", file=_sys.stderr)
    print(f"context skeleton invalid: errors={len(errors)}", file=_sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
