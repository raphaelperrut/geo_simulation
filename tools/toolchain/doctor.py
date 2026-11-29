"""Read-only, offline conformance doctor for the FOUND-0008 toolchain."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import yaml  # type: ignore[import-untyped]

ROOT: Final = Path(__file__).resolve().parents[2]
EXPECTED: Final = {
    "python": "3.12.10",
    "node": "24.18.0",
    "uv": "0.11.29",
    "pnpm": "11.15.0",
}
PYTHON_REQUIRED_FLAGS: Final = (
    "--python 3.12.10",
    "--no-python-downloads",
    "--no-managed-python",
)
PYTHON_TARGETS: Final = "tools/toolchain/doctor.py tools/toolchain/fixtures/valid.py"
TYPESCRIPT_TARGET: Final = "tools/toolchain/fixtures/valid.ts"
REQUIRED_FILES: Final = (
    "package.json",
    "pnpm-workspace.yaml",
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
PYTHON_GROUP_PINS: Final = {
    "dev": {"import-linter": "2.13", "mypy": "2.3.0", "pytest": "9.2.0", "ruff": "0.15.22"},
    "audit": {"jsonschema": "4.26.0", "pyyaml": "6.0.3"},
}
WORKSPACE_PACKAGES: Final = ["apps/*", "contexts/*", "platform/*"]
CANONICAL_SETUP: Final = "corepack pnpm@11.15.0 --config.verify-deps-before-run=false run setup"


@dataclass(frozen=True)
class Result:
    """One immutable doctor check result."""

    name: str
    ok: bool
    detail: str
    blocking: bool = True


def offline_environment() -> dict[str, str]:
    """Return an environment that forbids Corepack and uv network access."""
    environment = os.environ.copy()
    environment["COREPACK_ENABLE_NETWORK"] = "0"
    environment["UV_OFFLINE"] = "1"
    environment["UV_PYTHON_DOWNLOADS"] = "never"
    return environment


def run_command(
    command: list[str],
    *,
    cwd: Path = ROOT,
    environment: dict[str, str] | None = None,
    timeout: int = 60,
) -> tuple[bool, str]:
    """Run one observational command and return a compact combined result."""
    executable = shutil.which(command[0]) or command[0]
    try:
        completed = subprocess.run(
            [executable, *command[1:]],
            cwd=cwd,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
            env=environment,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)
    output = "\n".join(
        part.strip() for part in (completed.stdout, completed.stderr) if part.strip()
    )
    lines = output.splitlines()
    if lines:
        detail = lines[0] if completed.returncode == 0 else lines[-1]
    else:
        detail = f"exit {completed.returncode} with no output"
    return completed.returncode == 0, detail


def check_runtime(
    name: str,
    command: list[str],
    expected: str,
    *,
    environment: dict[str, str] | None = None,
) -> Result:
    """Check that a version command succeeds and reports the exact pin."""
    ok, detail = run_command(command, environment=environment)
    normalized = detail.removeprefix("Python ").removeprefix("v")
    if name == "uv":
        normalized = normalized.removeprefix("uv ").split()[0]
    return Result(name, ok and normalized == expected, detail)


def check_functional(
    name: str, command: list[str], *, environment: dict[str, str] | None = None
) -> Result:
    """Check that an unpinned supporting command is callable."""
    ok, detail = run_command(command, environment=environment)
    return Result(name, ok, detail)


def check_files() -> list[Result]:
    """Require every planned technical file to exist and be non-empty."""
    return [
        Result(
            f"file:{relative}",
            (ROOT / relative).is_file() and (ROOT / relative).stat().st_size > 0,
            relative,
        )
        for relative in REQUIRED_FILES
    ]


def load_manifests() -> tuple[dict[str, object], dict[str, object]]:
    """Load JSON and TOML manifests without modifying them."""
    package_value: object = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    pyproject_value: object = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    if not isinstance(package_value, dict) or not isinstance(pyproject_value, dict):
        raise ValueError("manifests must contain top-level objects")
    return package_value, pyproject_value


def load_workspace_config() -> dict[str, object]:
    """Parse the pnpm workspace YAML structurally without modifying it."""
    value: object = yaml.safe_load((ROOT / "pnpm-workspace.yaml").read_text(encoding="utf-8"))
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise ValueError("pnpm-workspace.yaml must contain a string-keyed mapping")
    return {str(key): item for key, item in value.items()}


def nested(mapping: dict[str, object], *keys: str) -> object:
    """Read a nested manifest value with a clear missing-value result."""
    current: object = mapping
    for key in keys:
        if not isinstance(current, dict) or key not in current:
            return None
        current = current[key]
    return current


def normalized_pin(value: object) -> tuple[str, str] | None:
    """Parse an exact PEP 508-style name==version pin."""
    if not isinstance(value, str):
        return None
    match = re.fullmatch(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9_.+-]+)", value)
    if match is None:
        return None
    return match.group(1).lower().replace("_", "-"), match.group(2)


def manifest_group_pins(pyproject: dict[str, object], group: str) -> dict[str, str]:
    """Return exact pins from one dependency group, rejecting non-string entries."""
    values = nested(pyproject, "dependency-groups", group)
    if not isinstance(values, list):
        return {}
    parsed = [normalized_pin(value) for value in values]
    if any(item is None for item in parsed):
        return {}
    return {name: version for item in parsed if item is not None for name, version in [item]}


def check_python_policy(pyproject: dict[str, object]) -> list[Result]:
    """Validate exact Python, uv, setup-group, Ruff, mypy, and audit pins."""
    checks = {
        "requires-python": nested(pyproject, "project", "requires-python") == ">=3.12,<3.13",
        "uv-required-version": nested(pyproject, "tool", "uv", "required-version") == "==0.11.29",
        "uv-python-downloads": nested(pyproject, "tool", "uv", "python-downloads") == "never",
        "uv-python-preference": nested(pyproject, "tool", "uv", "python-preference")
        == "only-system",
    }
    for group, expected in PYTHON_GROUP_PINS.items():
        checks[f"group-{group}-pins"] = manifest_group_pins(pyproject, group) == expected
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
        "predoctor",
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


def check_workspace_policy(package: dict[str, object]) -> list[Result]:
    """Validate the pnpm run guard and reject conflicting configuration."""
    try:
        workspace = load_workspace_config()
    except (OSError, ValueError, yaml.YAMLError) as exc:
        return [Result("workspace:yaml-structure", False, str(exc))]
    allowed_keys = {"packages", "verifyDepsBeforeRun"}
    # Owner decision (2026-11-14): optional security overrides for transitive deps.
    optional_keys = {"overrides", "ignoredOptionalDependencies"}
    overrides = workspace.get("overrides", {})
    return [
        Result("workspace:yaml-structure", True, "mapping"),
        Result(
            "workspace:verify-deps-before-run",
            workspace.get("verifyDepsBeforeRun") == "error",
            str(workspace.get("verifyDepsBeforeRun")),
        ),
        Result(
            "workspace:packages",
            workspace.get("packages") == WORKSPACE_PACKAGES,
            str(workspace.get("packages")),
        ),
        Result(
            "workspace:no-extra-config",
            set(workspace) - optional_keys == allowed_keys,
            ",".join(sorted(workspace)),
        ),
        Result(
            "workspace:overrides-shape",
            isinstance(overrides, dict)
            and all(isinstance(k, str) and isinstance(v, str) for k, v in overrides.items()),
            str(overrides),
        ),
        Result(
            "workspace:no-package-pnpm-config",
            nested(package, "pnpm") is None,
            str(nested(package, "pnpm")),
        ),
        Result(
            "workspace:no-npmrc",
            not (ROOT / ".npmrc").exists(),
            str((ROOT / ".npmrc").exists()),
        ),
    ]


def check_file_contents() -> list[Result]:
    """Validate version files, configs, and non-empty fixtures."""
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
    }
    return [Result(f"content:{name}", ok, str(ok)) for name, ok in checks.items()]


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
    """Require no-sync checks and a single explicit deterministic setup path."""
    scripts = nested(package, "scripts")
    script_map = scripts if isinstance(scripts, dict) else {}
    checks = ("prelint", "preformat", "preformat-check", "pretypecheck", "doctor")
    setup_python = str(script_map.get("presetup"))
    flags_ok = all(
        all(flag in str(script_map.get(name)) for flag in PYTHON_REQUIRED_FLAGS) for name in checks
    ) and all(flag in setup_python for flag in PYTHON_REQUIRED_FLAGS)
    no_sync = all("uv run --no-sync" in str(script_map.get(name)) for name in checks)
    preflight_scripts = (
        "prelint",
        "preformat",
        "preformat-check",
        "pretypecheck",
        "predoctor",
    )
    preflight_ok = all(
        all(
            token in str(script_map.get(name))
            for token in (
                ".venv/pyvenv.cfg",
                CANONICAL_SETUP,
                "process.exit(1)",
            )
        )
        for name in preflight_scripts
    )
    setup_groups = "uv sync --locked --group dev --group audit" in setup_python
    no_install = all("uv python install" not in str(value) for value in script_map.values())
    setup_node = str(script_map.get("setup"))
    setup_node_ok = setup_node == "corepack pnpm@11.15.0 install --frozen-lockfile"
    check_names = (
        "prelint",
        "lint",
        "preformat",
        "format",
        "preformat-check",
        "format-check",
        "pretypecheck",
        "typecheck",
        "predoctor",
        "doctor",
    )
    checks_without_override = all(
        "--config.verify-deps-before-run" not in re.sub(r"'[^']*'", "", str(script_map.get(name)))
        for name in check_names
    )
    install_tokens = ("uv sync", "pnpm@11.15.0 install")
    setup_only_installs = all(
        not any(token in str(script_map.get(name)) for token in install_tokens)
        for name in check_names
    ) and all(
        token in f"{script_map.get('presetup')} {script_map.get('setup')}"
        for token in install_tokens
    )
    return [
        Result("commands:python-flags", flags_ok, str(flags_ok)),
        Result("commands:no-sync-checks", no_sync, str(no_sync)),
        Result("commands:missing-venv-preflight", preflight_ok, str(preflight_ok)),
        Result("commands:setup-groups", setup_groups, setup_python),
        Result("commands:no-python-install", no_install, str(no_install)),
        Result("commands:corepack-frozen", setup_node_ok, setup_node),
        Result(
            "commands:checks-without-bootstrap-override",
            checks_without_override,
            str(checks_without_override),
        ),
        Result(
            "commands:setup-only-installs",
            setup_only_installs,
            str(setup_only_installs),
        ),
    ]


def uv_lock_packages(lock: dict[str, object]) -> list[dict[str, object]]:
    """Return package tables from a parsed uv lock."""
    packages = lock.get("package")
    if not isinstance(packages, list):
        return []
    return [item for item in packages if isinstance(item, dict)]


def check_uv_lock_structure(pyproject: dict[str, object]) -> list[Result]:
    """Parse uv.lock and compare direct group metadata with pyproject pins."""
    lock_path = ROOT / "uv.lock"
    try:
        lock_value: object = tomllib.loads(lock_path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        return [Result("lock:uv-structure", False, str(exc))]
    if not isinstance(lock_value, dict):
        return [Result("lock:uv-structure", False, "top-level TOML table missing")]
    packages = uv_lock_packages(lock_value)
    root_package = next(
        (item for item in packages if item.get("name") == "geo-simulation-workspace"), None
    )
    results = [
        Result(
            "lock:uv-structure", bool(packages) and root_package is not None, str(len(packages))
        ),
        Result(
            "lock:uv-python",
            lock_value.get("requires-python") == "==3.12.*",
            str(lock_value.get("requires-python")),
        ),
    ]
    if root_package is None:
        return results
    metadata = root_package.get("metadata")
    requires_dev = metadata.get("requires-dev") if isinstance(metadata, dict) else None
    requires_map = requires_dev if isinstance(requires_dev, dict) else {}
    for group, expected in PYTHON_GROUP_PINS.items():
        values = requires_map.get(group)
        actual: dict[str, str] = {}
        if isinstance(values, list):
            for item in values:
                if isinstance(item, dict):
                    name = item.get("name")
                    specifier = item.get("specifier")
                    if isinstance(name, str) and isinstance(specifier, str):
                        actual[name.lower().replace("_", "-")] = specifier.removeprefix("==")
        results.append(Result(f"lock:uv-metadata-{group}", actual == expected, str(actual)))
        results.append(
            Result(
                f"lock:uv-manifest-{group}",
                manifest_group_pins(pyproject, group) == expected,
                str(manifest_group_pins(pyproject, group)),
            )
        )
    return results


def check_uv_lock_official() -> Result:
    """Use uv's official offline check without syncing or creating an environment."""
    ok, detail = run_command(
        [
            "uv",
            "lock",
            "--check",
            "--offline",
            "--python",
            "3.12.10",
            "--no-python-downloads",
            "--no-managed-python",
        ],
        environment=offline_environment(),
    )
    return Result("lock:uv-official-offline", ok, detail)


def check_pnpm_lock_official() -> Result:
    """Validate pnpm importer/metadata in a disposable offline frozen install."""
    package_path = ROOT / "package.json"
    lock_path = ROOT / "pnpm-lock.yaml"
    workspace_path = ROOT / "pnpm-workspace.yaml"
    if not package_path.is_file() or not lock_path.is_file() or not workspace_path.is_file():
        return Result(
            "lock:pnpm-official-offline",
            False,
            "package.json, pnpm-lock.yaml, or pnpm-workspace.yaml missing",
        )
    try:
        with tempfile.TemporaryDirectory(prefix="found-0008-pnpm-lock-") as temporary:
            temp_root = Path(temporary)
            shutil.copy2(package_path, temp_root / "package.json")
            shutil.copy2(lock_path, temp_root / "pnpm-lock.yaml")
            shutil.copy2(workspace_path, temp_root / "pnpm-workspace.yaml")
            ok, detail = run_command(
                [
                    "corepack",
                    "pnpm@11.15.0",
                    "install",
                    "--frozen-lockfile",
                    "--offline",
                    "--ignore-scripts",
                ],
                cwd=temp_root,
                environment=offline_environment(),
                timeout=120,
            )
    except OSError as exc:
        return Result("lock:pnpm-official-offline", False, str(exc))
    return Result("lock:pnpm-official-offline", ok, detail)


def known_uv_python_roots() -> list[Path]:
    """Return known uv-managed Python roots; this is bounded path detection."""
    candidates: list[Path] = []
    configured = os.environ.get("UV_PYTHON_INSTALL_DIR")
    if configured:
        candidates.append(Path(configured))
    app_data = os.environ.get("APPDATA")
    if app_data:
        candidates.append(Path(app_data) / "uv" / "python")
    local_data = os.environ.get("LOCALAPPDATA")
    if local_data:
        candidates.append(Path(local_data) / "uv" / "python")
    xdg_data = os.environ.get("XDG_DATA_HOME")
    candidates.append(
        (Path(xdg_data) if xdg_data else Path.home() / ".local" / "share") / "uv" / "python"
    )
    return [candidate.resolve() for candidate in candidates]


def under_path(path: Path, root: Path) -> bool:
    """Return whether a resolved path is inside a resolved root."""
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    return True


def parse_pyvenv(path: Path) -> dict[str, str]:
    """Parse the simple key/value pyvenv.cfg format."""
    values: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            values[key.strip().lower()] = value.strip()
    return values


def check_python_provenance() -> list[Result]:
    """Detect known uv-managed interpreter origins without claiming absolute attestation."""
    executable = Path(sys.executable).resolve()
    prefix = Path(sys.prefix).resolve()
    base_prefix = Path(sys.base_prefix).resolve()
    roots = known_uv_python_roots()
    base_managed = any(under_path(base_prefix, root) for root in roots)
    executable_managed = any(under_path(executable, root) for root in roots)
    results = [
        Result("python:sys-executable", executable.is_file(), str(executable)),
        Result("python:prefix", prefix.exists(), str(prefix)),
        Result("python:base-prefix", base_prefix.exists(), str(base_prefix)),
        Result(
            "python:known-uv-managed-paths",
            not base_managed and not executable_managed,
            "bounded known-path detection; no absolute provenance attestation",
        ),
    ]
    venv = ROOT / ".venv"
    if not venv.exists():
        results.append(
            Result(
                "venv",
                False,
                f"missing project environment; run {CANONICAL_SETUP}",
            )
        )
        return results
    cfg_path = venv / "pyvenv.cfg"
    if not cfg_path.is_file():
        results.append(Result("venv:pyvenv-cfg", False, "missing .venv/pyvenv.cfg"))
        return results
    cfg = parse_pyvenv(cfg_path)
    origin_values = [cfg.get("home", ""), cfg.get("executable", "")]
    origins = [Path(value).resolve() for value in origin_values if value]
    origins_managed = any(any(under_path(origin, root) for root in roots) for origin in origins)
    expected_venv = venv.resolve()
    results.extend(
        [
            Result("venv:active-prefix", prefix == expected_venv, str(prefix)),
            Result("venv:base-distinct", base_prefix != prefix, str(base_prefix)),
            Result("venv:pyvenv-cfg", bool(origins), str(cfg_path)),
            Result(
                "venv:known-uv-managed-origin",
                not origins_managed,
                "bounded known-path detection; pyvenv home/executable outside known uv roots",
            ),
        ]
    )
    return results


def check_audit_dependencies() -> Result:
    """Require setup-provisioned validator dependencies without installing them."""
    ok, detail = run_command(
        [sys.executable, "-c", "import jsonschema, yaml; print('jsonschema+PyYAML available')"]
    )
    if not ok:
        detail = f"{detail}; run {CANONICAL_SETUP}"
    return Result("venv:audit-dependencies", ok, detail)


def check_makefile() -> list[Result]:
    """Validate stable Make targets; report host Make availability separately."""
    content = (ROOT / "Makefile").read_text(encoding="utf-8")
    targets = set(re.findall(r"^([a-z][a-z-]*):", content, flags=re.MULTILINE))
    required = {"help", "setup", "doctor", "lint", "format", "format-check", "typecheck"}
    available = shutil.which("make") is not None
    setup_lines = [
        line.strip()
        for line in content.splitlines()
        if "--config.verify-deps-before-run=false" in line
    ]
    setup_bootstrap = setup_lines == [CANONICAL_SETUP]
    return [
        Result("make:targets", required <= targets, ",".join(sorted(targets))),
        Result("make:setup-bootstrap", setup_bootstrap, str(setup_lines)),
        Result(
            "make:checks-without-bootstrap-override",
            content.count("--config.verify-deps-before-run=false") == 1,
            str(content.count("--config.verify-deps-before-run=false")),
        ),
        Result(
            "make:host",
            True,
            "available" if available else "absent (informational)",
            blocking=False,
        ),
    ]


def collect_results() -> list[Result]:
    """Run every read-only/offline conformance check and aggregate failures."""
    offline = offline_environment()
    results = [
        check_runtime("python", [sys.executable, "--version"], EXPECTED["python"]),
        check_runtime("node", ["node", "--version"], EXPECTED["node"]),
        check_runtime("uv", ["uv", "--version"], EXPECTED["uv"]),
        check_functional("corepack", ["corepack", "--version"], environment=offline),
        check_runtime(
            "pnpm",
            ["corepack", "pnpm@11.15.0", "--version"],
            EXPECTED["pnpm"],
            environment=offline,
        ),
    ]
    results.extend(check_files())
    results.extend(check_file_contents())
    try:
        package, pyproject = load_manifests()
    except (OSError, ValueError, json.JSONDecodeError, tomllib.TOMLDecodeError) as exc:
        return [*results, Result("manifests", False, str(exc))]
    results.extend(check_python_policy(pyproject))
    results.extend(check_node_policy(package))
    results.extend(check_workspace_policy(package))
    results.extend(check_nonempty_execution(package))
    results.extend(check_safe_commands(package))
    results.extend(check_uv_lock_structure(pyproject))
    results.append(check_uv_lock_official())
    results.append(check_pnpm_lock_official())
    results.extend(check_python_provenance())
    results.append(check_audit_dependencies())
    results.extend(check_makefile())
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
