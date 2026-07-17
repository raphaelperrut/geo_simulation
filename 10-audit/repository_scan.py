from __future__ import annotations

import os
import hashlib
from collections.abc import Iterator
from pathlib import Path


EXCLUDED_DIRECTORY_NAMES = frozenset(
    {
        ".git",
        ".venv",
        "venv",
        "node_modules",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
    }
)


def iter_repository_files(root: Path, pattern: str = "*") -> Iterator[Path]:
    """Yield repository files while pruning only local/tool-generated directories."""
    for current, directory_names, file_names in os.walk(root, topdown=True):
        directory_names[:] = sorted(
            name for name in directory_names if name not in EXCLUDED_DIRECTORY_NAMES
        )
        current_path = Path(current)
        for file_name in sorted(file_names):
            path = current_path / file_name
            if path.match(pattern):
                yield path


def sha256_portable_text(path: Path) -> str:
    """Hash text consistently across LF and CRLF working trees."""
    content = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(content).hexdigest()
