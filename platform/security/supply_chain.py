"""Generate a deterministic CycloneDX SBOM and enforce pinning and licence policy offline."""

import argparse
import hashlib
import json
import re
import sys
import tomllib
import uuid
from pathlib import Path
from typing import Any

POLICY = Path("platform/security/license-policy.yaml")
TOOL = Path("platform/security/supply_chain.py")
PIN_PLACEHOLDER = "REPLACED_BY_TOOL_PIN"
EXACT = re.compile(r"^\d+(\.\d+)*([-+.][0-9A-Za-z.+-]+)?$")
PY_EXACT = re.compile(r"^[A-Za-z0-9_.\-\[\]]+==[0-9][0-9A-Za-z.+!_-]*$")
NAMESPACE = uuid.UUID("6f1c2d6e-3b1a-5c64-9d2e-0a6a1f7f5a11")
GPL = re.compile(r"^A?GPL-")


class Failure(Exception):
    """Policy or execution failure; carries the offending component."""


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_policy(root: Path) -> dict[str, Any]:
    path = root / POLICY
    if not path.is_file():
        raise Failure(f"policy missing: {POLICY}")
    try:
        data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise Failure(f"policy invalid: {error}") from error
    return data


def check_tool_pin(root: Path, policy: dict[str, Any]) -> None:
    pin = policy["tool"]["sha256"]
    actual = sha256(root / TOOL)
    if pin == PIN_PLACEHOLDER or pin != actual:
        raise Failure(f"tool {TOOL}: hash {actual} does not match pin in {POLICY}")


def purl_pypi(name: str, version: str) -> str:
    return f"pkg:pypi/{re.sub(r'[-_.]+', '-', name).lower()}@{version}"


def purl_npm(name: str, version: str) -> str:
    return f"pkg:npm/{name.replace('@', '%40', 1) if name.startswith('@') else name}@{version}"


def python_components(root: Path, violations: list[str]) -> list[dict[str, Any]]:
    lock = root / "uv.lock"
    if not lock.is_file():
        raise Failure("uv.lock missing")
    data = tomllib.loads(lock.read_text(encoding="utf-8"))
    site = sorted((root / ".venv/lib").glob("python3.*/site-packages"))
    out: list[dict[str, Any]] = []
    for package in data.get("package", []):
        name, version = package["name"], package.get("version", "")
        label = f"pypi:{name}"
        source = package.get("source", {})
        if source.get("virtual") or source.get("editable"):
            continue
        if "registry" not in source:
            violations.append(f"{label}: non-registry source is not allowed")
        if not EXACT.match(version):
            violations.append(f"{label}: version {version!r} is not exact")
        artifacts = ([package["sdist"]] if "sdist" in package else []) + package.get("wheels", [])
        hashes = sorted({a["hash"].removeprefix("sha256:") for a in artifacts if "hash" in a})
        if not hashes:
            violations.append(f"{label}: no sha256 hash in uv.lock")
        out.append(
            {
                "ecosystem": "pypi",
                "name": name,
                "version": version,
                "purl": purl_pypi(name, version),
                "hashes": hashes[:1],
                "license": python_license(site, name, version),
            }
        )
    return out


def python_license(site: list[Path], name: str, version: str) -> str | None:
    norm = re.sub(r"[-_.]+", "_", name).lower()
    for directory in site:
        for info in directory.glob("*.dist-info"):
            stem = info.name[: -len(".dist-info")]
            pkg, _, ver = stem.rpartition("-")
            if re.sub(r"[-_.]+", "_", pkg).lower() != norm or ver != version:
                continue
            meta = (info / "METADATA").read_text(encoding="utf-8", errors="replace")
            header = meta.split("\n\n", 1)[0]
            match = re.search(r"^License-Expression: (.+)$", header, re.M)
            if match:
                return match.group(1).strip()
            classifiers = re.findall(
                r"^Classifier: License :: (?:OSI Approved :: )?(.+)$", header, re.M
            )
            mapped = [CLASSIFIERS.get(c.strip()) for c in classifiers]
            if mapped and all(mapped):
                return " OR ".join(sorted({str(m) for m in mapped}))
            match = re.search(r"^License: (.+)$", header, re.M)
            if match and len(match.group(1)) < 80:
                return match.group(1).strip()
    return None


CLASSIFIERS = {
    "MIT License": "MIT",
    "BSD License": "BSD-3-Clause",
    "Apache Software License": "Apache-2.0",
    "ISC License (ISCL)": "ISC",
    "Python Software Foundation License": "PSF-2.0",
}


def npm_components(root: Path, violations: list[str]) -> list[dict[str, Any]]:
    lock = root / "pnpm-lock.yaml"
    if not lock.is_file():
        raise Failure("pnpm-lock.yaml missing")
    lines = lock.read_text(encoding="utf-8").splitlines()
    section = ""
    key = ""
    current: dict[str, str] = {}
    packages: dict[str, dict[str, str]] = {}
    for line in lines:
        if line and not line.startswith(" "):
            section = line.rstrip(":")
            continue
        if section == "packages":
            match = re.match(r"^  '?([^'\s]+)'?:\s*$", line)
            if match:
                key = match.group(1)
                current = packages.setdefault(key, {})
                continue
            integrity = re.match(r"^    resolution: \{integrity: ([^,}]+)", line)
            if integrity and key:
                current["integrity"] = integrity.group(1)
            elif re.match(r"^    resolution: \{", line) and key:
                current["nonregistry"] = "yes"
        elif section == "importers":
            spec = re.match(r"^\s+specifier: (.+)$", line)
            if spec:
                value = spec.group(1).strip("'\"")
                if not EXACT.match(value):
                    violations.append(f"npm importer specifier {value!r} is not exact")
    store = root / "node_modules/.pnpm"
    out: list[dict[str, Any]] = []
    for ident, info in packages.items():
        name, _, version = ident.rpartition("@")
        label = f"npm:{ident}"
        if "integrity" not in info or "nonregistry" in info:
            violations.append(f"{label}: missing integrity hash or non-registry source")
        if not EXACT.match(version):
            violations.append(f"{label}: version {version!r} is not exact")
        out.append(
            {
                "ecosystem": "npm",
                "name": name,
                "version": version,
                "purl": purl_npm(name, version),
                "hashes": [info.get("integrity", "")],
                "license": npm_license(store, name, version),
            }
        )
    return out


def npm_license(store: Path, name: str, version: str) -> str | None:
    folder = f"{name.replace('/', '+')}@{version}"
    for base in sorted(store.glob(f"{folder}*")):
        manifest = base / "node_modules" / name / "package.json"
        if manifest.is_file():
            value = json.loads(manifest.read_text(encoding="utf-8")).get("license")
            if isinstance(value, dict):
                value = value.get("type")
            if isinstance(value, str):
                return value.strip().strip("()")
    return None


def check_manifests(root: Path, violations: list[str]) -> None:
    package = json.loads((root / "package.json").read_text(encoding="utf-8"))
    for kind in ("dependencies", "devDependencies", "optionalDependencies"):
        for dep, spec in package.get(kind, {}).items():
            if not EXACT.match(spec):
                violations.append(f"npm:{dep}: package.json spec {spec!r} is not exact")
    pyproject = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    requirements = list(pyproject.get("project", {}).get("dependencies", []))
    for group in pyproject.get("dependency-groups", {}).values():
        requirements += [g for g in group if isinstance(g, str)]
    for requirement in requirements:
        if not PY_EXACT.match(requirement.replace(" ", "")):
            violations.append(f"pypi:{requirement}: pyproject requirement is not pinned with ==")


def terms(expression: str) -> list[list[str]]:
    """Return OR-alternatives, each a list of AND-terms."""
    cleaned = expression.replace("(", " ").replace(")", " ")
    cleaned = re.sub(r"\bWITH\s+\S+", "", cleaned)
    return [re.split(r"\s+AND\s+", alt.strip()) for alt in re.split(r"\s+OR\s+", cleaned.strip())]


def check_license(component: dict[str, Any], policy: dict[str, Any]) -> str | None:
    licenses = policy["licenses"]
    label = f"{component['ecosystem']}:{component['name']}@{component['version']}"
    expression = component["license"] or licenses["overrides"].get(
        f"{component['name']}@{component['version']}"
    )
    if not expression:
        return f"{label}: licence unknown (fail closed)"
    allow, deny = licenses["allow"], licenses["deny"]
    excepted = set(licenses["exceptions"])
    reasons: list[str] = []
    for alternative in terms(expression):
        bad = [t for t in alternative if t not in allow and f"{label}|{t}" not in excepted]
        if not bad:
            return None
        reasons += [
            f"{t} ({'denied' if t in deny or GPL.match(t) else 'not in allow list'})" for t in bad
        ]
    return f"{label}: licence {expression!r} violates policy: {', '.join(sorted(set(reasons)))}"


def build_sbom(components: list[dict[str, Any]]) -> dict[str, Any]:
    ordered = sorted(components, key=lambda c: str(c["purl"]))
    serial = uuid.uuid5(NAMESPACE, "\n".join(c["purl"] for c in ordered))
    entries = []
    for c in ordered:
        entry: dict[str, Any] = {
            "type": "library",
            "bom-ref": c["purl"],
            "name": c["name"],
            "version": c["version"],
            "purl": c["purl"],
        }
        if c["license"]:
            entry["licenses"] = [{"expression": c["license"]}]
        if c["hashes"] and c["hashes"][0]:
            entry["properties"] = [{"name": "lockfile:hash", "value": c["hashes"][0]}]
        entries.append(entry)
    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "serialNumber": f"urn:uuid:{serial}",
        "version": 1,
        "metadata": {"component": {"type": "application", "name": "geo-simulation-workspace"}},
        "components": entries,
    }


def run(root: Path, output: Path | None) -> int:
    policy = load_policy(root)
    check_tool_pin(root, policy)
    violations: list[str] = []
    check_manifests(root, violations)
    components = python_components(root, violations) + npm_components(root, violations)
    if len(components) < policy["sbom"]["minimum_components"]:
        raise Failure("SBOM has no components")
    overrides = policy["licenses"]["overrides"]
    for component in components:
        key = f"{component['name']}@{component['version']}"
        component["license"] = component["license"] or overrides.get(key)
        problem = check_license(component, policy)
        if problem:
            violations.append(problem)
    target = output or root / policy["sbom"]["output"]
    target.parent.mkdir(parents=True, exist_ok=True)
    document = json.dumps(build_sbom(components), indent=2, sort_keys=True) + "\n"
    target.write_text(document, encoding="utf-8")
    digest = hashlib.sha256(document.encode()).hexdigest()
    print(f"SBOM: {len(components)} components, sha256 {digest}")
    for violation in violations:
        print(f"VIOLATION {violation}", file=sys.stderr)
    return 1 if violations else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path)
    parser.add_argument("--print-pin", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.print_pin:
            print(sha256(args.root / TOOL))
            return 0
        return run(args.root.resolve(), args.output)
    except (Failure, OSError, KeyError, ValueError) as error:
        print(f"ERROR {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
