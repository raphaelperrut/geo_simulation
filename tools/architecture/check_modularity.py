"""Deterministic modularity policy checker for governed repository roots."""

from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from dataclasses import asdict, dataclass, replace
from datetime import date
from pathlib import Path, PurePosixPath
from typing import Final

import yaml  # type: ignore[import-untyped]

REPO: Final = Path(__file__).resolve().parents[2]
CONFIG: Final = REPO / "06-quality" / "MODULARITY_THRESHOLDS.yaml"
TOP_KEYS: Final = {"schema_version", "roots", "extensions", "file_line_limit", "function_line_limit", "complexity_limit", "test_policy", "tooling_policy", "generic_name_denylist", "generic_name_warning_list", "duplication", "generated_paths", "classified_names", "exceptions", "diagnostic_order"}
SOURCE_SUFFIXES: Final = {".py", ".pyi", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}


class PolicyError(ValueError):
    """Invalid policy, source encoding, required tool, or tool version."""


@dataclass(frozen=True)
class Diagnostic:
    severity: str
    rule_id: str
    language: str
    path: str
    start_line: int
    end_line: int
    symbol: str
    observed: int | str
    limit: int | str
    owner: str
    message: str
    remediation: str

    def render(self) -> str:
        return "DIAGNOSTIC " + json.dumps(asdict(self), ensure_ascii=False, sort_keys=True)


Config = dict[str, object]


def table(value: object, label: str) -> Config:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise PolicyError(f"{label} must be a string-keyed mapping")
    return {str(key): item for key, item in value.items()}


def words(value: object, label: str, *, empty: bool = False) -> tuple[str, ...]:
    if not isinstance(value, list) or (not empty and not value):
        raise PolicyError(f"{label} must be a list")
    if not all(isinstance(item, str) and item for item in value):
        raise PolicyError(f"{label} entries must be non-empty strings")
    return tuple(value)


def number(value: object, label: str, *, zero: bool = False) -> int:
    minimum = 0 if zero else 1
    if not isinstance(value, int) or isinstance(value, bool) or value < minimum:
        raise PolicyError(f"{label} must be an integer >= {minimum}")
    return value


def exact(value: object, label: str) -> str:
    if not isinstance(value, str) or not value or any(char in value for char in "*?["):
        raise PolicyError(f"{label} must be an exact path")
    path = PurePosixPath(value.replace("\\", "/"))
    if path.is_absolute() or ".." in path.parts:
        raise PolicyError(f"{label} must be repository-relative")
    return path.as_posix()


def validate_extensions(config: Config) -> None:
    extensions = table(config["extensions"], "extensions")
    tests, duplicate = table(config["test_policy"], "tests"), table(config["duplication"], "duplication")
    invalid = not extensions or any(not item.startswith(".") for value in extensions.values() for item in words(value, "extension")) or tests["file_size_severity"] != "WARNING" or duplicate["threshold_percent"] != 0
    if invalid:
        raise PolicyError("extensions are invalid")


def validate_policy(config: Config) -> None:
    if set(config) != TOP_KEYS or config["schema_version"] != 1:
        raise PolicyError("top-level keys or schema_version are invalid")
    expected = {"roots": {"blocking", "tooling"}, "test_policy": {"path_markers", "file_size_severity"}, "tooling_policy": {"base_refs", "legacy_rule_id"}, "duplication": {"version", "min_lines", "min_tokens", "threshold_percent", "exact_excludes"}}
    for key, keys in expected.items():
        if set(table(config[key], key)) != keys:
            raise PolicyError(f"{key} keys are invalid")
    roots, tests = table(config["roots"], "roots"), table(config["test_policy"], "test_policy")
    tooling, duplicate = table(config["tooling_policy"], "tooling"), table(config["duplication"], "duplication")
    words(roots["blocking"], "roots.blocking")
    words(roots["tooling"], "roots.tooling", empty=True)
    words(tests["path_markers"], "test markers")
    words(tooling["base_refs"], "base refs")
    for key in ("file_line_limit", "function_line_limit", "complexity_limit"):
        number(config[key], key)
    for key in ("min_lines", "min_tokens"):
        number(duplicate[key], f"duplication.{key}")
    validate_extensions(config)
    for key in ("generic_name_denylist", "generic_name_warning_list"):
        words(config[key], key)
    for item in words(config["generated_paths"], "generated paths", empty=True):
        exact(item, "generated path")
    for item in words(duplicate["exact_excludes"], "duplicate excludes", empty=True):
        exact(item, "duplicate exclude")
    if words(config["diagnostic_order"], "diagnostic order") != ("severity", "rule_id", "path", "start_line", "symbol"):
        raise PolicyError("diagnostic_order is invalid")


def validate_records(config: Config) -> None:
    if not isinstance(config["classified_names"], list) or not isinstance(config["exceptions"], list):
        raise PolicyError("classified_names and exceptions must be lists")
    for index, raw in enumerate(config["classified_names"]):
        item = table(raw, f"classified_names[{index}]")
        if set(item) != {"path", "classification", "owner"} or not all(isinstance(item[key], str) and str(item[key]).strip() for key in ("classification", "owner")):
            raise PolicyError(f"classified_names[{index}] is invalid")
        exact(item["path"], f"classified_names[{index}].path")
    required = {"path", "rule_id", "observed", "limit", "justification", "owner", "follow_up", "risk", "approver"}
    for index, raw in enumerate(config["exceptions"]):
        item = table(raw, f"exceptions[{index}]")
        textual, bounded = ("rule_id", "justification", "owner", "follow_up", "risk", "approver"), (item.get("observed"), item.get("limit"))
        if not required <= set(item) or set(item) - (required | {"expires", "removal"}) or not all(isinstance(item[key], str) and str(item[key]).strip() for key in textual) or not all(isinstance(value, (int, str)) and not isinstance(value, bool) and (not isinstance(value, str) or value.strip()) for value in bounded) or any(key in item and (not isinstance(item[key], str) or not str(item[key]).strip()) for key in ("expires", "removal")):
            raise PolicyError(f"exceptions[{index}] has missing or unknown keys")
        exact(item["path"], f"exceptions[{index}].path")
        if not any(isinstance(item.get(key), str) and str(item[key]).strip() for key in ("expires", "removal")):
            raise PolicyError(f"exceptions[{index}] needs expires or removal")
        if item.get("expires"):
            try:
                expiry = date.fromisoformat(item["expires"])  # type: ignore[arg-type]
            except ValueError as exc:
                raise PolicyError(f"exceptions[{index}].expires is invalid") from exc
            if expiry < date.today():
                raise PolicyError(f"exceptions[{index}] is expired")


def load_policy(path: Path) -> Config:
    try:
        value: object = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        raise PolicyError(f"cannot load policy: {exc}") from exc
    config = table(value, "policy")
    validate_policy(config)
    validate_records(config)
    return config


def posix(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def reported_path(value: object) -> Path:
    text = str(value).replace("\\", "/")
    return Path(text[4:] if text.startswith("//?/") else text)


def language(path: Path, config: Config) -> str:
    return next((name for name, values in table(config["extensions"], "extensions").items() if path.suffix.lower() in words(values, name)), "unknown")


def read_source(path: Path) -> tuple[str, int]:
    data = path.read_bytes()
    if data.startswith(b"\xef\xbb\xbf"):
        raise PolicyError(f"UTF-8 BOM is not allowed: {path}")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise PolicyError(f"invalid UTF-8 encoding: {path}") from exc
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return text, len(text.splitlines())


def discover(root: Path, config: Config) -> list[Path]:
    roots = table(config["roots"], "roots")
    governed = (*words(roots["blocking"], "blocking"), *words(roots["tooling"], "tooling", empty=True))
    suffixes = {item.lower() for value in table(config["extensions"], "extensions").values() for item in words(value, "extension")}
    ignored = {".git", ".venv", "node_modules", "__pycache__", ".mypy_cache", ".ruff_cache"}
    return sorted({path for relative in governed if (root / relative).is_dir() for path in (root / relative).rglob("*") if path.is_file() and path.suffix.lower() in suffixes and not ignored.intersection(path.parts)}, key=lambda item: posix(item, root))


def changed_paths(root: Path, config: Config) -> set[str]:
    refs = words(table(config["tooling_policy"], "tooling")["base_refs"], "base refs")
    base = ""
    for ref in refs:
        result = subprocess.run(["git", "-C", str(root), "merge-base", "HEAD", ref], check=False, capture_output=True, text=True, encoding="utf-8")
        if result.returncode == 0:
            base = result.stdout.strip()
            break
    if not base:
        raise PolicyError("cannot determine tooling merge-base")
    commands = (["git", "-C", str(root), "diff", "--name-only", f"{base}...HEAD"], ["git", "-C", str(root), "diff", "--name-only"], ["git", "-C", str(root), "diff", "--cached", "--name-only"], ["git", "-C", str(root), "ls-files", "--others", "--exclude-standard"])
    return {line.replace("\\", "/") for command in commands for line in subprocess.run(command, check=False, capture_output=True, text=True, encoding="utf-8").stdout.splitlines() if line}


def diagnostic(path: str, lang: str, rule: str, observed: int | str, limit: int | str, message: str, *, line: int = 1, end: int | None = None, symbol: str = "") -> Diagnostic:
    return Diagnostic("ERROR", rule, lang, path, line, end or line, symbol, observed, limit, "PLATFORM", message, "Refactor or record an exact, expiring exception.")


def apply_policy(item: Diagnostic, config: Config, changed: set[str]) -> Diagnostic | None:
    if any(table(raw, "exception").get("path") == item.path and table(raw, "exception").get("rule_id") == item.rule_id and table(raw, "exception").get("observed") == item.observed and table(raw, "exception").get("limit") == item.limit for raw in config["exceptions"]):
        return None
    tests, roots = table(config["test_policy"], "tests"), table(config["roots"], "roots")
    test_size = item.rule_id == "FILE_LINES" and any(marker in PurePosixPath(item.path).parts for marker in words(tests["path_markers"], "markers"))
    tooling = words(roots["tooling"], "tooling", empty=True)
    if any(item.path == root or item.path.startswith(f"{root}/") for root in tooling) and item.path not in changed:
        rule = str(table(config["tooling_policy"], "tooling")["legacy_rule_id"])
        return replace(item, severity="WARNING", rule_id=rule)
    if test_size:
        return replace(item, severity="WARNING")
    return item


def responsibility_signals(path: str, text: str) -> list[Diagnostic]:
    if path.startswith("apps/"):
        return []
    contexts = set(re.findall(r"(?:from|import)\s+contexts[./]([a-z0-9_-]+)", text))
    output: list[Diagnostic] = []
    if len(contexts) > 1:
        output.append(diagnostic(path, "structural", "RESPONSIBILITY_REVIEW", len(contexts), 1, "multiple bounded-context references require review"))
    if "/domain/" in f"/{path}" and re.search(r"(?:infra|adapters)", text):
        output.append(diagnostic(path, "structural", "RESPONSIBILITY_REVIEW", "domain-infrastructure-mix", "none", "domain and infrastructure appear mixed"))
    definitions = len(re.findall(r"(?m)^(?:async\s+def|def|class|export\s+(?:function|class|const))\s+", text))
    if definitions >= 20:
        output.append(diagnostic(path, "structural", "MODULE_DEPOT_REVIEW", definitions, 19, "possible module depot"))
    return [replace(item, severity="WARNING") for item in output]


def local_checks(path: Path, root: Path, config: Config, changed: set[str]) -> list[Diagnostic]:
    relative, lang = posix(path, root), language(path, config)
    text, lines = read_source(path)
    output: list[Diagnostic] = []
    file_limit = number(config["file_line_limit"], "file limit")
    if lines >= file_limit:
        output.append(diagnostic(relative, lang, "FILE_LINES", lines, file_limit, "physical file line limit reached"))
    names = {part.lower() for part in PurePosixPath(relative).parts[:-1]} | {path.stem.lower()}
    classified = {exact(table(item, "classified")["path"], "classified path") for item in config["classified_names"]}
    deny, warning = set(words(config["generic_name_denylist"], "deny")), set(words(config["generic_name_warning_list"], "warning"))
    if names & deny and relative not in classified:
        output.append(diagnostic(relative, lang, "GENERIC_NAME_DENYLIST", ",".join(sorted(names & deny)), "classified exact path", "generic name lacks classification and owner"))
    if names & warning:
        output.append(replace(diagnostic(relative, lang, "GENERIC_NAME_WARNING", ",".join(sorted(names & warning)), "focused review", "ambiguous name requires review"), severity="WARNING"))
    if path.suffix.lower() in {".py", ".pyi"}:
        try:
            tree = ast.parse(text, filename=relative)
        except SyntaxError as exc:
            output.append(diagnostic(relative, lang, "PYTHON_SYNTAX", str(exc.msg), "valid syntax", "Python source cannot be parsed", line=exc.lineno or 1))
        else:
            limit = number(config["function_line_limit"], "function limit")
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    start, end = min([node.lineno, *(item.lineno for item in node.decorator_list)]), node.end_lineno or node.lineno
                    if end - start + 1 >= limit:
                        output.append(diagnostic(relative, lang, "FUNCTION_LINES", end - start + 1, limit, "physical function line limit reached", line=start, end=end, symbol=node.name))
    output.extend(responsibility_signals(relative, text))
    return [normalized for item in output if (normalized := apply_policy(item, config, changed)) is not None]


def execute(command: list[str]) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(command, cwd=REPO, check=False, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise PolicyError(f"required tool failed: {command[0]}: {exc}") from exc


def normalized_tool(relative: str, lang: str, rule: str, message: str, line: int, end: int) -> Diagnostic:
    values = [int(item) for item in re.findall(r"\d+", message)]
    observed: int | str = values[-2] if len(values) > 1 else "unused"
    limit: int | str = values[-1] if len(values) > 1 else "unused"
    return diagnostic(relative, lang, rule, observed, limit, message, line=line, end=end)


def ruff_checks(root: Path, files: list[Path], config: Config) -> list[Diagnostic]:
    targets = [str(path) for path in files if path.suffix.lower() in {".py", ".pyi"}]
    if not targets:
        return []
    complexity = number(config["complexity_limit"], "complexity")
    command = [sys.executable, "-m", "ruff", "check", "--no-cache", "--select", "C901,F401,F841", "--config", f"lint.mccabe.max-complexity={complexity}", "--output-format=json", *targets]
    completed = execute(command)
    try:
        payload = json.loads(completed.stdout or "[]")
    except json.JSONDecodeError as exc:
        raise PolicyError(f"invalid Ruff output: {completed.stderr}") from exc
    if completed.returncode not in (0, 1):
        raise PolicyError(f"Ruff execution failed: {completed.stderr}")
    return [normalized_tool(posix(Path(item["filename"]), root), "python", "FUNCTION_COMPLEXITY" if item["code"] == "C901" else "DEAD_CODE_LOCAL", item["message"], item["location"]["row"], item["end_location"]["row"]) for item in payload]


def eslint_checks(root: Path, files: list[Path], config: Config) -> list[Diagnostic]:
    targets = [str(path) for path in files if path.suffix.lower() in SOURCE_SUFFIXES - {".py", ".pyi"}]
    if not targets:
        return []
    runner = ["node", str(REPO / "node_modules/eslint/bin/eslint.js")]
    completed = execute([*runner, "--format", "json", "--no-warn-ignored", *targets])
    try:
        reports = json.loads(completed.stdout or "[]")
    except json.JSONDecodeError as exc:
        raise PolicyError(f"invalid ESLint output: {completed.stderr}") from exc
    if completed.returncode not in (0, 1):
        raise PolicyError(f"ESLint execution failed: {completed.stderr}")
    rules = {"complexity": "FUNCTION_COMPLEXITY", "max-lines-per-function": "FUNCTION_LINES", "@typescript-eslint/no-unused-vars": "DEAD_CODE_LOCAL", "no-unused-vars": "DEAD_CODE_LOCAL"}
    output: list[Diagnostic] = []
    for report in reports:
        relative = posix(Path(report["filePath"]), root)
        for item in report["messages"]:
            if item.get("fatal"):
                raise PolicyError(f"ESLint configuration failed: {item['message']}")
            if item.get("ruleId") in rules:
                output.append(normalized_tool(relative, language(Path(relative), config), rules[item["ruleId"]], item["message"], item["line"], item.get("endLine") or item["line"]))
    return output


def duplicate_checks(root: Path, config: Config) -> list[Diagnostic]:
    policy, roots = table(config["duplication"], "duplication"), table(config["roots"], "roots")
    runner = ["node", str(REPO / "node_modules/jscpd/run-jscpd.js")]
    version = execute([*runner, "--version"])
    if version.returncode or version.stdout.strip() != f"cpd {policy['version']}":
        raise PolicyError(f"jscpd version mismatch: {version.stdout.strip()}")
    targets = [str(root / item) for group in ("blocking", "tooling") for item in words(roots[group], group, empty=group == "tooling") if (root / item).is_dir()]
    with tempfile.TemporaryDirectory(prefix="found-0004-jscpd-") as temporary:
        formats = ",".join(table(config["extensions"], "extensions"))
        command = [*runner, "--min-lines", str(policy["min_lines"]), "--min-tokens", str(policy["min_tokens"]), "--threshold", "0", "--format", formats, "--absolute", "--reporters", "json", "--output", temporary, "--silent", "--no-tips"]
        excludes = tuple(str(root / exact(item, "duplicate exclude")) for item in words(policy["exact_excludes"], "excludes", empty=True))
        if excludes:
            command.extend(["--ignore", ",".join(excludes)])
        completed = execute([*command, *targets])
        report_path = Path(temporary) / "jscpd-report.json"
        if not report_path.is_file():
            if completed.returncode:
                raise PolicyError(f"jscpd execution failed: {completed.stderr or completed.stdout}")
            return []
        report = json.loads(report_path.read_text(encoding="utf-8"))
    if completed.returncode not in (0, 1):
        raise PolicyError(f"jscpd execution failed: {completed.stderr}")
    output = []
    excluded = {exact(item, "duplicate exclude") for item in words(policy["exact_excludes"], "excludes", empty=True)}
    excluded.update(exact(item, "generated path") for item in words(config["generated_paths"], "generated", empty=True))
    for clone in report.get("duplicates", []):
        first, second = clone["firstFile"], clone["secondFile"]
        first_path, second_path = posix(reported_path(first["name"]), root), posix(reported_path(second["name"]), root)
        if first_path in excluded or second_path in excluded:
            continue
        output.append(diagnostic(first_path, clone["format"], "DUPLICATION", clone["lines"], policy["min_lines"], f"qualified clone with {second_path}", line=first["start"], end=first["end"]))
    return output


def tool_checks(root: Path, files: list[Path], config: Config, changed: set[str]) -> list[Diagnostic]:
    raw = [*ruff_checks(root, files, config), *eslint_checks(root, files, config), *duplicate_checks(root, config)]
    return [normalized for item in raw if (normalized := apply_policy(item, config, changed)) is not None]


def ordered(items: list[Diagnostic]) -> list[Diagnostic]:
    rank = {"ERROR": 0, "WARNING": 1}
    return sorted(set(items), key=lambda item: (rank[item.severity], item.rule_id, item.path, item.start_line, item.symbol))


def parser() -> argparse.ArgumentParser:
    value = argparse.ArgumentParser(description=__doc__)
    value.add_argument("--root", type=Path, default=REPO)
    value.add_argument("--config", type=Path, default=CONFIG)
    return value


def main(argv: Sequence[str] | None = None) -> int:
    arguments = parser().parse_args(argv)
    try:
        config = load_policy(arguments.config)
        files = discover(arguments.root, config)
        if not files:
            print(diagnostic(".", "none", "ZERO_TARGETS", 0, 1, "no targets found").render())
            print('SUMMARY {"errors":1,"files":0,"warnings":0}')
            return 3
        changed = changed_paths(arguments.root, config)
        diagnostics = [item for path in files for item in local_checks(path, arguments.root, config, changed)]
        diagnostics.extend(tool_checks(arguments.root, files, config, changed))
    except PolicyError as exc:
        print(diagnostic(".", "configuration", "CONFIGURATION", str(exc), "valid", str(exc)).render())
        print('SUMMARY {"errors":1,"files":0,"warnings":0}')
        return 2
    results = ordered(diagnostics)
    for item in results:
        print(item.render())
    errors = sum(item.severity == "ERROR" for item in results)
    warnings = sum(item.severity == "WARNING" for item in results)
    print("SUMMARY " + json.dumps({"errors": errors, "files": len(files), "warnings": warnings}, separators=(",", ":"), sort_keys=True))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
