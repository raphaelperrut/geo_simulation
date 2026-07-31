"""Focused positive, negative, portability, and tool-characterization tests."""

from __future__ import annotations

import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import yaml

from tools.architecture import check_modularity as modularity


def base_config(root: str = "src") -> dict[str, object]:
    return {
        "schema_version": 1,
        "roots": {"blocking": [root], "tooling": []},
        "extensions": {
            "python": [".py", ".pyi"],
            "typescript": [".ts", ".tsx"],
            "javascript": [".js", ".jsx", ".mjs", ".cjs"],
            "sql": [".sql"],
        },
        "file_line_limit": 400,
        "function_line_limit": 50,
        "complexity_limit": 10,
        "test_policy": {"path_markers": ["tests"], "file_size_severity": "WARNING"},
        "tooling_policy": {"base_refs": ["main"], "legacy_rule_id": "LEGACY_TOOLING_DEBT"},
        "generic_name_denylist": ["utils", "helpers", "common", "misc", "general"],
        "generic_name_warning_list": ["shared", "base", "core", "service", "services", "manager", "managers", "types", "constants", "models", "index", "support"],
        "duplication": {"version": "5.0.14", "min_lines": 5, "min_tokens": 50, "threshold_percent": 0, "exact_excludes": []},
        "generated_paths": [],
        "classified_names": [],
        "exceptions": [],
        "diagnostic_order": ["severity", "rule_id", "path", "start_line", "symbol"],
    }


class Fixture:
    def __init__(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="found-0004-test-")
        self.root = Path(self.temporary.name)
        self.config = base_config()
        (self.root / "src").mkdir()

    def close(self) -> None:
        self.temporary.cleanup()

    def policy(self) -> dict[str, object]:
        path = self.root / "policy.yaml"
        path.write_text(yaml.safe_dump(self.config, sort_keys=False), encoding="utf-8", newline="\n")
        return modularity.load_policy(path)

    def source(self, relative: str, content: str | bytes) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content, encoding="utf-8", newline="")
        return path


class PhysicalLineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture = Fixture()

    def tearDown(self) -> None:
        self.fixture.close()

    def test_file_boundaries_398_399_pass_and_400_401_fail(self) -> None:
        policy = self.fixture.policy()
        for count, fails in ((398, False), (399, False), (400, True), (401, True)):
            with self.subTest(count=count):
                path = self.fixture.source("src/module.py", "\n".join("# line" for _ in range(count)))
                rules = {item.rule_id for item in modularity.local_checks(path, self.fixture.root, policy, {"src/module.py"})}
                self.assertEqual("FILE_LINES" in rules, fails)

    def test_lf_crlf_and_final_newline_have_identical_counts(self) -> None:
        lf = self.fixture.source("src/lf.py", b"a\nb\n")
        crlf = self.fixture.source("src/crlf.py", b"a\r\nb\r\n")
        self.assertEqual(modularity.read_source(lf)[1], 2)
        self.assertEqual(modularity.read_source(crlf)[1], 2)

    def test_bom_and_invalid_utf8_fail_closed(self) -> None:
        for name, content in (("bom.py", b"\xef\xbb\xbfpass\n"), ("invalid.py", b"\xff\n")):
            with self.subTest(name=name), self.assertRaises(modularity.PolicyError):
                modularity.read_source(self.fixture.source(f"src/{name}", content))

    def test_function_boundaries_48_49_pass_and_50_51_fail(self) -> None:
        policy = self.fixture.policy()
        for count, fails in ((48, False), (49, False), (50, True), (51, True)):
            with self.subTest(count=count):
                text = "def operation():\n" + "    pass\n" * (count - 1)
                path = self.fixture.source("src/module.py", text)
                rules = {item.rule_id for item in modularity.local_checks(path, self.fixture.root, policy, {"src/module.py"})}
                self.assertEqual("FUNCTION_LINES" in rules, fails)

    def test_python_function_forms_are_counted(self) -> None:
        forms = {
            "async": "async def operation():\n",
            "method": "class A:\n    def operation(self):\n",
            "staticmethod": "class A:\n    @staticmethod\n    def operation():\n",
            "classmethod": "class A:\n    @classmethod\n    def operation(cls):\n",
            "constructor": "class A:\n    def __init__(self):\n",
            "property": "class A:\n    @property\n    def operation(self):\n",
            "setter": "class A:\n    @property\n    def operation(self):\n        return 1\n    @operation.setter\n    def operation(self, value):\n",
            "decorator": "@decorator\n@other\ndef operation():\n",
            "nested": "def outer():\n    def operation():\n",
        }
        policy = self.fixture.policy()
        for name, prefix in forms.items():
            with self.subTest(name=name):
                indent = "        " if prefix.startswith("class") or name == "nested" else "    "
                path = self.fixture.source("src/module.py", prefix + "".join(f"{indent}pass\n" for _ in range(55)))
                symbols = {item.symbol for item in modularity.local_checks(path, self.fixture.root, policy, {"src/module.py"}) if item.rule_id == "FUNCTION_LINES"}
                self.assertIn("__init__" if name == "constructor" else "operation", symbols)


class PolicyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture = Fixture()

    def tearDown(self) -> None:
        self.fixture.close()

    def test_generic_deny_specific_classified_and_warning_names(self) -> None:
        policy = self.fixture.policy()
        denied = self.fixture.source("src/utils.py", "VALUE = 1\n")
        specific = self.fixture.source("src/coordinates.py", "VALUE = 1\n")
        warned = self.fixture.source("src/service.py", "VALUE = 1\n")
        self.assertIn("GENERIC_NAME_DENYLIST", {item.rule_id for item in modularity.local_checks(denied, self.fixture.root, policy, {"src/utils.py"})})
        self.assertFalse(modularity.local_checks(specific, self.fixture.root, policy, {"src/coordinates.py"}))
        self.assertIn("GENERIC_NAME_WARNING", {item.rule_id for item in modularity.local_checks(warned, self.fixture.root, policy, {"src/service.py"})})
        self.fixture.config["classified_names"] = [
            {"path": "src/utils.py", "classification": "composition_root", "owner": "PLATFORM"},
            {"path": "src/index.ts", "classification": "public_barrel", "owner": "PLATFORM"},
        ]
        self.assertNotIn("GENERIC_NAME_DENYLIST", {item.rule_id for item in modularity.local_checks(denied, self.fixture.root, self.fixture.policy(), {"src/utils.py"})})
        for invalid in ({"path": "src/utils.py", "classification": None, "owner": "PLATFORM"}, {"path": "src/utils.py", "classification": "composition_root", "owner": True}):
            self.fixture.config["classified_names"] = [invalid]
            with self.subTest(invalid=invalid), self.assertRaises(modularity.PolicyError):
                self.fixture.policy()

    def test_valid_exception_suppresses_only_exact_observation(self) -> None:
        self.fixture.config["exceptions"] = [
            {
                "path": "src/module.py",
                "rule_id": "FILE_LINES",
                "observed": 400,
                "limit": 400,
                "justification": "bounded temporary case",
                "owner": "PLATFORM",
                "follow_up": "FOUND-0004",
                "risk": "reduced readability",
                "approver": "Owner",
                "expires": "2099-01-01",
            }
        ]
        path = self.fixture.source("src/module.py", "\n".join("# line" for _ in range(400)))
        self.assertFalse(modularity.local_checks(path, self.fixture.root, self.fixture.policy(), {"src/module.py"}))

    def test_expired_and_wildcard_exceptions_fail_configuration(self) -> None:
        template = {
            "path": "src/module.py",
            "rule_id": "FILE_LINES",
            "observed": 400,
            "limit": 400,
            "justification": "temporary",
            "owner": "PLATFORM",
            "follow_up": "FOUND-0004",
            "risk": "readability",
            "approver": "Owner",
            "expires": "2020-01-01",
        }
        invalid_empty = {**template, "justification": "", "expires": "", "removal": True}
        for mutation in (template, {**template, "path": "src/*.py", "expires": "2099-01-01"}, invalid_empty, {**template, "expires": 123}):
            self.fixture.config["exceptions"] = [mutation]
            with self.subTest(mutation=mutation), self.assertRaises(modularity.PolicyError):
                self.fixture.policy()

    def test_responsibility_signals_are_warnings_not_semantic_proof(self) -> None:
        mixed = "from contexts.raster import value\nfrom contexts.ai import other\n"
        domain_infra = "from contexts.raster.adapters import repository\n"
        depot = "\n".join(f"def operation_{index}(): pass" for index in range(20))
        self.assertTrue(modularity.responsibility_signals("contexts/raster/application/x.py", mixed))
        self.assertTrue(modularity.responsibility_signals("contexts/raster/domain/x.py", domain_infra))
        self.assertTrue(modularity.responsibility_signals("contexts/raster/application/x.py", depot))
        self.assertFalse(modularity.responsibility_signals("contexts/raster/domain/coordinate.py", "VALUE = 1\n"))
        self.assertFalse(modularity.responsibility_signals("apps/api/index.ts", mixed))

    def test_missing_invalid_unknown_config_and_zero_targets(self) -> None:
        with self.assertRaises(modularity.PolicyError):
            modularity.load_policy(self.fixture.root / "missing.yaml")
        self.fixture.config["typo_limit"] = 10
        with self.assertRaises(modularity.PolicyError):
            self.fixture.policy()
        self.fixture.config.pop("typo_limit")
        (self.fixture.root / "src").rmdir()
        stream = io.StringIO()
        config_path = self.fixture.root / "policy.yaml"
        config_path.write_text(yaml.safe_dump(self.fixture.config), encoding="utf-8")
        with redirect_stdout(stream):
            self.assertEqual(modularity.main(["--root", str(self.fixture.root), "--config", str(config_path)]), 3)
        self.assertIn("ZERO_TARGETS", stream.getvalue())


class ToolCharacterizationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture = Fixture()
        self.policy = self.fixture.policy()

    def tearDown(self) -> None:
        self.fixture.close()

    def test_ruff_complexity_9_10_pass_and_11_fails(self) -> None:
        for branches, fails in ((8, False), (9, False), (10, True)):
            body = "def operation(value):\n" + "".join(f"    if value == {index}: return {index}\n" for index in range(branches)) + "    return -1\n"
            path = self.fixture.source("src/complexity.py", body)
            rules = {item.rule_id for item in modularity.ruff_checks(self.fixture.root, [path], self.policy)}
            self.assertEqual("FUNCTION_COMPLEXITY" in rules, fails)

    def test_eslint_normalization_covers_ts_js_function_forms(self) -> None:
        forms = ("callback", "arrow function", "function expression", "constructor", "React component", "hook")
        for symbol in forms:
            with self.subTest(symbol=symbol):
                item = modularity.normalized_tool("src/module.tsx", "typescript", "FUNCTION_LINES", f"{symbol} has 50 lines. Maximum allowed is 49.", 1, 50)
                self.assertEqual((item.observed, item.limit), (50, 49))
        for complexity, fails in ((9, False), (10, False), (11, True)):
            message = f"Function has a complexity of {complexity}. Maximum allowed is 10."
            item = modularity.normalized_tool("src/module.ts", "typescript", "FUNCTION_COMPLEXITY", message, 1, 1)
            self.assertEqual(item.observed > item.limit, fails)
        completed = subprocess.run(
            ["node", str(modularity.REPO / "node_modules/eslint/bin/eslint.js"), "--stdin", "--stdin-filename", "tools/review_sample.ts"],
            cwd=modularity.REPO,
            input="export function registered(value: string) { return value; }\n",
            text=True,
            check=False,
            capture_output=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr or completed.stdout)

    def test_python_dead_code_scope_and_framework_registration(self) -> None:
        unused = self.fixture.source("src/unused.py", "import os\n\ndef f():\n    value = 1\n    return 2\n")
        rules = [item.rule_id for item in modularity.ruff_checks(self.fixture.root, [unused], self.policy)]
        self.assertGreaterEqual(rules.count("DEAD_CODE_LOCAL"), 2)
        registered = self.fixture.source(
            "src/registered.py",
            "def route(app):\n    @app.get('/')\n    def endpoint():\n        return 1\n    return endpoint\n\ndef celery_task(app):\n    @app.task\n    def task():\n        return 1\n    return task\n",
        )
        self.assertNotIn("DEAD_CODE_LOCAL", {item.rule_id for item in modularity.ruff_checks(self.fixture.root, [registered], self.policy)})

    def test_typescript_unused_local_parameter_and_public_symbol(self) -> None:
        node = ["node", str(modularity.REPO / "node_modules/typescript/bin/tsc")]
        bad = self.fixture.source("src/unused.ts", "function operation(unusedParameter: string) { const unusedLocal = 1; return 2; }\noperation('x');\n")
        good = self.fixture.source("src/public.ts", "export function registered(value: string) { return value; }\n")
        flags = ["--noEmit", "--noUnusedLocals", "--noUnusedParameters", "--skipLibCheck", "--target", "es2022"]
        self.assertNotEqual(subprocess.run([*node, *flags, str(bad)], cwd=modularity.REPO, check=False, capture_output=True).returncode, 0)
        self.assertEqual(subprocess.run([*node, *flags, str(good)], cwd=modularity.REPO, check=False, capture_output=True).returncode, 0)

    def test_jscpd_threshold_cross_file_and_exact_generated_exclusion(self) -> None:
        block = "\n".join(f"const value_{index} = alpha + beta + gamma + delta + {index};" for index in range(6))
        self.fixture.source("src/first.js", block)
        self.fixture.source("src/second.js", block)
        self.assertTrue(modularity.duplicate_checks(self.fixture.root, self.policy))
        self.fixture.config["duplication"]["exact_excludes"] = ["src/second.js"]  # type: ignore[index]
        self.assertFalse(modularity.duplicate_checks(self.fixture.root, self.fixture.policy()))

    def test_jscpd_below_line_or_token_threshold_passes(self) -> None:
        short = "\n".join(f"const value_{index} = {index};" for index in range(4))
        self.fixture.source("src/first.js", short)
        self.fixture.source("src/second.js", short)
        self.assertFalse(modularity.duplicate_checks(self.fixture.root, self.policy))

    def test_tool_version_mismatch_and_diagnostic_order(self) -> None:
        for reported in ("0.0.0", "15.0.14", "5.0.140"):
            completed = subprocess.CompletedProcess(["node"], 0, f"{reported}\n", "")
            with self.subTest(reported=reported), patch.object(modularity, "execute", return_value=completed), self.assertRaises(modularity.PolicyError):
                modularity.duplicate_checks(self.fixture.root, self.policy)
        first = modularity.diagnostic("b.py", "python", "B", 1, 0, "b")
        second = modularity.diagnostic("a.py", "python", "A", 1, 0, "a")
        self.assertEqual([item.rule_id for item in modularity.ordered([first, second])], ["A", "B"])
        self.assertEqual(modularity.ordered([first, second]), modularity.ordered([second, first]))

    def test_posix_path_and_stdout_are_byte_deterministic(self) -> None:
        path = self.fixture.source("src/module.py", "VALUE = 1\n")
        relative = modularity.posix(path, self.fixture.root)
        self.assertEqual(relative, "src/module.py")
        diagnostic = modularity.diagnostic(relative, "python", "RULE", 1, 0, "message")
        self.assertEqual(diagnostic.render().encode(), diagnostic.render().encode())
        payload = json.loads(diagnostic.render().removeprefix("DIAGNOSTIC "))
        self.assertEqual(payload["path"], "src/module.py")


if __name__ == "__main__":
    unittest.main()
