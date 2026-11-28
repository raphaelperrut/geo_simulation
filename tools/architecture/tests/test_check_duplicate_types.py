"""Tests for the duplicate public class check, including the negative cases."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_duplicate_types as check  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]


def write(root: Path, relative: str, body: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


class DuplicateTypeCheckTest(unittest.TestCase):
    def test_repository_has_no_duplicates(self) -> None:
        self.assertEqual(check.find_duplicates(ROOT), [])

    def test_same_class_in_two_modules_of_one_context_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root, "contexts/c/domain/a.py", "class Thing:\n    pass\n")
            write(root, "contexts/c/application/b.py", "class Thing:\n    pass\n")
            problems = check.find_duplicates(root)
        self.assertEqual(len(problems), 1)
        self.assertIn("Thing", problems[0])

    def test_class_redefined_from_platform_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root, "contexts/c/domain/a.py", "class Thing:\n    pass\n")
            write(root, "platform/k/kernel.py", "class Thing:\n    pass\n")
            problems = check.find_duplicates(root)
        self.assertEqual(len(problems), 1)
        self.assertIn("platform", problems[0])

    def test_same_name_in_different_contexts_and_private_names_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root, "contexts/c1/domain/a.py", "class Scope:\n    pass\nclass _H:\n    pass\n")
            write(root, "contexts/c2/domain/a.py", "class Scope:\n    pass\nclass _H:\n    pass\n")
            write(root, "contexts/c2/domain/b.py", "class _H:\n    pass\n")
            self.assertEqual(check.find_duplicates(root), [])

    def test_allowlist_requires_justification(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root, "contexts/c/domain/a.py", "class Thing:\n    pass\n")
            write(root, "contexts/c/domain/b.py", "class Thing:\n    pass\n")
            self.assertEqual(check.find_duplicates(root, {("c", "Thing"): "documented"}), [])
            self.assertTrue(check.find_duplicates(root, {("c", "Thing"): " "}))


if __name__ == "__main__":
    unittest.main()
