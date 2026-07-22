"""Read-only conformance doctor for the FOUND-0008 unified toolchain."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Final

ROOT: Final = Path(__file__).resolve().parents[2]
EXPECTED: Final = {
    "python": "3.12.10",
    "node": "24.18.0",
    "uv": "0.11.29",
    "pnpm": "11.15.0",
}
PYTHON_FLAGS: Final = "--python 3.12.10 --no-python-downloads --no-managed-python"
PYTHON_TARGETS: Final = "tools/toolchain/doctor.py tools/toolchain/fixtures/valid.py"
TYPESCRIPT_TARGET: Final = "tools/toolchain/fixtures/valid.ts"
REQUIRED_FILES: Final = (
    "package.json",
    "pyproject.toml",
    ".python-version",
    ".node-version",
    "eslint.config.mjs",
    "prettier.config.mjs",
    "tsconfig.base.json",
    "Makefile",
    "tools/toolchain/doctor.py",
    "tools/toolchain/fixtures/valid.py",
    "tools/toolchain/fixtures/valid.ts",
    "uv.lock",
    "pnpm-lock.yaml",
)
NODE_PINS: Final = {
    "@eslint/js": "10.0.1",
    "eslint": "10.7.0",
    "globals": "17.7.0",
    "prettier": "3.9.5",
    "typescript": "6.0.3",
    "typescript-eslint": "8.64.0",
}


@dataclass(frozen=True)
class Result:
    """One immutable doctor check result."""

    name: str
    ok: bool
    detail: str
    blocking: bool = True


def run_version(command: list[str]) -> tuple[bool, str]:
    """Run a read-only version command and return its first output line."""
    executable = shutil.which(command[0]) or command[0]
    try:
        completed = subprocess.run(
            [executable, *command[1:]],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)
    output = (completed.stdout or completed.stderr).strip().splitlines()
    detail = output[0] if output else f"exit {completed.returncode} with no output"
    return completed.returncode == 0, detail


def check_runtime(name: str, command: list[str], expected: str) -> Result:
    """Check that a version command succeeds and reports the exact pin."""
    ok, detail = run_version(command)
    normalized = detail.removeprefix("Python ").removeprefix("v")
    if name == "uv":
        normalized = normalized.removeprefix("uv ").split()[0]
    return Result(name, ok and normalized == expected, detail)


def check_functional(name: str, command: list[str]) -> Result:
    """Check that an unpinned supporting command is callable."""
    ok, detail = run_version(command)
    return Result(name, ok, detail)


def check_files() -> list[Result]:
    """Require every planned technical file to exist and be non-empty."""
    results: list[Result] = []
    for relative in REQUIRED_FILES:
        path = ROOT / relative
        results.append(
            Result(f"file:{relative}", path.is_file() and path.stat().st_size > 0, relative)
        )
    return results


def check_file_contents() -> list[Result]:
    """Validate version files, configs, fixtures, and lock metadata."""
    contents = {
        relative: (ROOT / relative).read_text(encoding="utf-8")
        for relative in REQUIRED_FILES
        if (ROOT / relative).is_file()
    }
    checks = {
        "python-version-file": contents.get(".python-version", "").strip() == "3.12.10",
        "node-version-file": contents.get(".node-version", "").strip() == "24.18.0",
        "python-fixture": "def format_coordinate("
        in contents.get("tools/toolchain/fixtures/valid.py", ""),
        "typescript-fixture": "function formatCoordinate("
        in contents.get("tools/toolchain/fixtures/valid.ts", ""),
        "eslint-config": all(
            token in contents.get("eslint.config.mjs", "")
            for token in ("@eslint/js", "typescript-eslint", "tools/toolchain/fixtures/**/*.ts")
        ),
        "prettier-config": all(
            token in contents.get("prettier.config.mjs", "")
            for token in ('endOfLine: "lf"', "trailingComma")
        ),
        "uv-lock": all(
            token in contents.get("uv.lock", "")
            for token in (
                'requires-python = "==3.12.*"',
                'name = "mypy"',
                'version = "2.3.0"',
                'name = "ruff"',
                'version = "0.15.22"',
            )
        ),
        "pnpm-lock": all(
            token in contents.get("pnpm-lock.yaml", "")
            for token in (
                "lockfileVersion: '9.0'",
                "specifier: 10.7.0",
                "specifier: 3.9.5",
                "specifier: 6.0.3",
                "specifier: 8.64.0",
            )
        ),
    }
    return [Result(f"content:{name}", ok, str(ok)) for name, ok in checks.items()]


def load_manifests() -> tuple[dict[str, object], dict[str, object]]:
    """Load JSON and TOML manifests without modifying them."""
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    return package, pyproject


def nested(mapping: dict[str, object], *keys: str) -> object:
    """Read a nested manifest value with a clear missing-value result."""
    current: object = mapping
    for key in keys:
        if not isinstance(current, dict) or key not in current:
            return None
        current = current[key]
    return current


def check_python_policy(pyproject: dict[str, object]) -> list[Result]:
    """Validate exact Python, uv, Ruff, and mypy policy pins."""
    dev = nested(pyproject, "dependency-groups", "dev")
    pins = set(dev) if isinstance(dev, list) else set()
    checks = {
        "requires-python": nested(pyproject, "project", "requires-python") == ">=3.12,<3.13",
        "uv-required-version": nested(pyproject, "tool", "uv", "required-version") == "==0.11.29",
        "uv-python-downloads": nested(pyproject, "tool", "uv", "python-downloads") == "never",
        "uv-python-preference": nested(pyproject, "tool", "uv", "python-preference")
        == "only-system",
        "ruff-pin": "ruff==0.15.22" in pins,
        "mypy-pin": "mypy==2.3.0" in pins,
    }
    return [Result(f"policy:{name}", ok, str(ok)) for name, ok in checks.items()]


def check_node_policy(package: dict[str, object]) -> list[Result]:
    """Validate Node, pnpm, dependency, and lifecycle pins."""
    package_manager = nested(package, "packageManager")
    manager_ok = (
        isinstance(package_manager, str)
        and re.fullmatch(r"pnpm@11\.15\.0\+sha512\.[A-Za-z0-9+/=_-]+", package_manager) is not None
    )
    dependencies = nested(package, "devDependencies")
    dependency_map = dependencies if isinstance(dependencies, dict) else {}
    scripts = nested(package, "scripts")
    script_map = scripts if isinstance(scripts, dict) else {}
    results = [
        Result(
            "policy:node",
            nested(package, "engines", "node") == "24.18.0",
            str(nested(package, "engines", "node")),
        ),
        Result("policy:package-manager", manager_ok, str(package_manager)),
    ]
    results.extend(
        Result(f"pin:{name}", dependency_map.get(name) == version, str(dependency_map.get(name)))
        for name, version in NODE_PINS.items()
    )
    lifecycle = (
        "prelint",
        "lint",
        "preformat",
        "format",
        "preformat-check",
        "format-check",
        "pretypecheck",
        "typecheck",
        "doctor",
        "presetup",
        "setup",
    )
    results.append(
        Result(
            "scripts:minimum", all(script_map.get(name) for name in lifecycle), str(len(script_map))
        )
    )
    return results


def check_nonempty_execution(package: dict[str, object]) -> list[Result]:
    """Prove lint, format, and typecheck commands name real fixtures."""
    scripts = nested(package, "scripts")
    script_map = scripts if isinstance(scripts, dict) else {}
    checks = {
        "python-lint-targets": PYTHON_TARGETS in str(script_map.get("prelint")),
        "python-format-targets": PYTHON_TARGETS in str(script_map.get("preformat-check")),
        "python-type-targets": PYTHON_TARGETS in str(script_map.get("pretypecheck")),
        "typescript-lint-target": TYPESCRIPT_TARGET in str(script_map.get("lint")),
        "typescript-format-target": TYPESCRIPT_TARGET in str(script_map.get("format-check")),
        "typescript-tsconfig-target": TYPESCRIPT_TARGET
        in (ROOT / "tsconfig.base.json").read_text(encoding="utf-8"),
    }
    return [Result(f"nonempty:{name}", ok, str(ok)) for name, ok in checks.items()]


def check_safe_commands(package: dict[str, object]) -> list[Result]:
    """Require non-managed Python flags and explicit Corepack pnpm setup."""
    scripts = nested(package, "scripts")
    script_map = scripts if isinstance(scripts, dict) else {}
    python_scripts = (
        "prelint",
        "preformat",
        "preformat-check",
        "pretypecheck",
        "doctor",
        "presetup",
    )
    flags_ok = all(PYTHON_FLAGS in str(script_map.get(name)) for name in python_scripts)
    no_install = all("uv python install" not in str(value) for value in script_map.values())
    setup = str(script_map.get("setup"))
    setup_ok = setup == "corepack pnpm@11.15.0 install --frozen-lockfile"
    return [
        Result("commands:python-flags", flags_ok, str(flags_ok)),
        Result("commands:no-python-install", no_install, str(no_install)),
        Result("commands:corepack-frozen", setup_ok, setup),
    ]


def check_makefile() -> list[Result]:
    """Validate stable Make targets; report host Make availability separately."""
    content = (ROOT / "Makefile").read_text(encoding="utf-8")
    targets = set(re.findall(r"^([a-z][a-z-]*):", content, flags=re.MULTILINE))
    required = {"help", "setup", "doctor", "lint", "format", "format-check", "typecheck"}
    available = shutil.which("make") is not None
    return [
        Result("make:targets", required <= targets, ",".join(sorted(targets))),
        Result(
            "make:host",
            True,
            "available" if available else "absent (informational)",
            blocking=False,
        ),
    ]


def check_venv() -> Result:
    """When .venv exists, require its interpreter to match Python exactly."""
    venv = ROOT / ".venv"
    if not venv.exists():
        return Result("venv", True, "absent (optional)", blocking=False)
    executable = venv / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    ok, detail = run_version([str(executable), "--version"])
    return Result("venv", ok and detail == "Python 3.12.10", detail)


def collect_results() -> list[Result]:
    """Run every read-only conformance check and aggregate failures."""
    results = [
        check_runtime("python", [sys.executable, "--version"], EXPECTED["python"]),
        check_runtime("node", ["node", "--version"], EXPECTED["node"]),
        check_runtime("uv", ["uv", "--version"], EXPECTED["uv"]),
        check_functional("corepack", ["corepack", "--version"]),
        check_runtime("pnpm", ["corepack", "pnpm@11.15.0", "--version"], EXPECTED["pnpm"]),
    ]
    results.extend(check_files())
    results.extend(check_file_contents())
    try:
        package, pyproject = load_manifests()
    except (OSError, ValueError, tomllib.TOMLDecodeError) as exc:
        return [*results, Result("manifests", False, str(exc))]
    results.extend(check_python_policy(pyproject))
    results.extend(check_node_policy(package))
    results.extend(check_nonempty_execution(package))
    results.extend(check_safe_commands(package))
    results.extend(check_makefile())
    results.append(check_venv())
    return results


def main() -> int:
    """Print all results and fail once when any blocking check fails."""
    results = collect_results()
    for result in results:
        status = "PASS" if result.ok else "FAIL"
        level = "INFO" if not result.blocking else "CHECK"
        print(f"{status} [{level}] {result.name}: {result.detail}")
    failures = [result for result in results if result.blocking and not result.ok]
    print(f"SUMMARY: {len(results) - len(failures)}/{len(results)} checks passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
