"""Offline secret detection over the tracked Git working tree."""

import argparse
import hashlib
import json
import math
import os
import re
import stat
import subprocess
import sys
from collections import Counter
from collections.abc import Iterator
from pathlib import Path
from typing import Any

BASELINE = Path("platform/security/baseline.yaml")
EXCLUDED_DIRECTORIES = frozenset(
    {".git", "node_modules", ".venv", "venv", "build", "dist", ".next", "coverage", "__pycache__"}
)
KNOWN = re.compile(
    rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"
    rb"|\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})\b"
    rb"|\bxox[baprs]-(?:[A-Za-z0-9]+-)*[A-Za-z0-9]{10,}\b"
    rb"|\bsk_(?:live|test)_[A-Za-z0-9]{16,}\b"
    rb"|\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b"
    rb"|\bAIza[A-Za-z0-9_-]{35}\b"
    rb"|-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----"
    rb"|\bEXAMPLE_KEY_"
    rb"do_not_use\b"
)
CREDENTIAL_VALUE = re.compile(
    rb"""(?ix)\b[\w.-]*(?:password|passwd|secret|token|api[_-]?key|access[_-]?key)"""
    rb"""[\w.-]*["']?[ \t]*[:=][ \t]*["']?([!-~]{20,}?)(?=["'\x60\s,;)}\]]|$)"""
)
OPAQUE = re.compile(rb"(?<![\w+/=-])[A-Za-z0-9+/]{32,}={0,2}(?![\w+/=-])")


def unique_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    data: dict[str, Any] = {}
    for key, value in pairs:
        if key in data:
            raise ValueError
        data[key] = value
    return data


def load_allowlist(path: Path) -> set[tuple[str, str]]:
    # JSON syntax is a YAML subset. This keeps the scanner on the standard library.
    data = json.loads(path.read_bytes(), object_pairs_hook=unique_keys)
    if (
        not isinstance(data, dict)
        or set(data) != {"version", "owner", "policy", "scanner"}
        or type(data["version"]) is not int
        or data["version"] != 1
        or data["owner"] != "Security / PLATFORM"
    ):
        raise ValueError
    policy = data["policy"]
    if not isinstance(policy, dict) or set(policy) != {
        "secret_management",
        "least_privilege",
        "hardening",
    }:
        raise ValueError
    if any(
        not isinstance(items, list)
        or not items
        or any(not isinstance(item, str) or not item.strip() for item in items)
        for items in policy.values()
    ):
        raise ValueError
    scanner = data["scanner"]
    if (
        not isinstance(scanner, dict)
        or set(scanner) != {"mode", "allowlist"}
        or scanner["mode"] != "deny-by-default"
        or not isinstance(scanner["allowlist"], list)
    ):
        raise ValueError
    allowed: set[tuple[str, str]] = set()
    for entry in scanner["allowlist"]:
        if (
            not isinstance(entry, dict)
            or set(entry) != {"path", "line_sha256", "reason"}
            or any(not isinstance(value, str) or not value.strip() for value in entry.values())
            or not re.fullmatch(r"[0-9a-f]{64}", entry["line_sha256"])
            or Path(entry["path"]).is_absolute()
            or ".." in Path(entry["path"]).parts
        ):
            raise ValueError
        match = (entry["path"], entry["line_sha256"])
        if match in allowed:
            raise ValueError
        allowed.add(match)
    return allowed


def local_git(root: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", "-c", "core.fsmonitor=false", "-C", str(root), *args],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        env={key: val for key, val in os.environ.items() if not key.startswith("GIT_")},
    ).stdout


def high_entropy(value: bytes, threshold: float) -> bool:
    size = len(value)
    return (
        -sum((count / size) * math.log2(count / size) for count in Counter(value).values())
        >= threshold
    )


def candidates(line: bytes) -> Iterator[bytes]:
    for match in KNOWN.finditer(line):
        yield match[0]
    for match in CREDENTIAL_VALUE.finditer(line):
        value = match[1]
        if high_entropy(value, 3.8):
            yield value
    for match in OPAQUE.finditer(line):
        value = match[0]
        if (
            sum(65 <= byte <= 90 for byte in value) >= 3
            and sum(97 <= byte <= 122 for byte in value) >= 3
            and sum(48 <= byte <= 57 for byte in value) >= 3
            and high_entropy(value, 4.5)
        ):
            yield value


def scan(root: Path, allowed: set[tuple[str, str]]) -> tuple[int, int]:
    scanned = violations = 0
    entries: dict[str, bytes] = {}
    for entry in local_git(root, "ls-files", "--stage", "-z").split(b"\0"):
        if entry:
            metadata, raw_name = entry.split(b"\t", 1)
            mode, _, stage = metadata.split()
            if stage != b"0":
                raise ValueError
            entries[os.fsdecode(raw_name)] = mode
    for number, (name, mode) in enumerate(entries.items(), 1):
        relative = Path(name)
        if mode == b"160000" or EXCLUDED_DIRECTORIES.intersection(relative.parts[:-1]):
            continue
        path = root / relative
        if path.parent.resolve() != path.parent:
            raise ValueError
        try:
            file_mode = path.lstat().st_mode
        except FileNotFoundError:
            continue  # A tracked deletion has no working-tree contents.
        if mode == b"120000" and stat.S_ISLNK(file_mode):
            continue
        if not stat.S_ISREG(file_mode):
            raise ValueError
        scanned += 1
        with path.open("rb") as stream:
            for line_number, line in enumerate(stream, 1):
                if (
                    next(candidates(line), None) is not None
                    and (name, hashlib.sha256(line.rstrip(b"\r\n")).hexdigest()) not in allowed
                ):
                    violations += 1
                    print(f"Violation in Git index entry {number}, line {line_number}: [REDACTED]")
    return scanned, violations


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    try:
        root = args.root.resolve()
        top = local_git(root, "rev-parse", "--show-toplevel").removesuffix(b"\n")
        if Path(os.fsdecode(top)).resolve() != root:
            raise ValueError
        baseline = root / BASELINE
        if baseline.resolve() != baseline:
            raise ValueError
        try:
            allowed = load_allowlist(baseline)
        except FileNotFoundError:
            print("Security baseline is missing.", file=sys.stderr)
            return 3
        scanned, violations = scan(root, allowed)
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError):
        print("Security baseline check could not complete.", file=sys.stderr)
        return 2
    print(f"Scanned {scanned} tracked files. Violating lines: {violations}.")
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main())
