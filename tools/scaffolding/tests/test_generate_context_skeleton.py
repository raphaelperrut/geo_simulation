from __future__ import annotations

import importlib
import io
import shutil
import types
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.scaffolding import generate_context_skeleton as generator


class ContextSkeletonGeneratorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def _create_structure(self) -> None:
        for context in generator._CONTEXTS:
            for layer in ("", *generator._LAYERS):
                (self.root / "contexts" / context / layer).mkdir(parents=True, exist_ok=True)

    def _run(self, mode: str) -> tuple[int, str, str]:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            result = generator.main([mode], root=self.root)
        return result, stdout.getvalue(), stderr.getvalue()

    def test_canonical_plan_contains_exactly_31_markers(self) -> None:
        contexts = {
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
        }
        expected = {Path("contexts/__init__.py")}
        expected.update(
            Path("contexts") / context / layer / "__init__.py"
            for context in contexts
            for layer in ("", "domain", "application")
        )
        self.assertEqual(31, len(generator._MARKER_PATHS))
        self.assertEqual(expected, set(generator._MARKER_PATHS))

    def test_check_detects_missing_markers(self) -> None:
        self._create_structure()
        result, _, stderr = self._run("--check")
        self.assertEqual(1, result)
        self.assertIn("marker missing: contexts/__init__.py", stderr)

    def test_write_creates_exactly_authorized_markers(self) -> None:
        self._create_structure()
        result, stdout, _ = self._run("--write")
        files = {path.relative_to(self.root) for path in self.root.rglob("*") if path.is_file()}
        self.assertEqual(0, result)
        self.assertIn("markers=31 created=31", stdout)
        self.assertEqual(set(generator._MARKER_PATHS), files)

    def test_second_write_is_idempotent(self) -> None:
        self._create_structure()
        self.assertEqual(0, self._run("--write")[0])
        mtimes = {
            relative: (self.root / relative).stat().st_mtime_ns
            for relative in generator._MARKER_PATHS
        }
        result, stdout, _ = self._run("--write")
        self.assertEqual(0, result)
        self.assertIn("created=0", stdout)
        self.assertEqual(
            mtimes,
            {relative: (self.root / relative).stat().st_mtime_ns for relative in mtimes},
        )

    def test_write_refuses_to_overwrite_content(self) -> None:
        self._create_structure()
        marker = self.root / "contexts/identity/domain/__init__.py"
        marker.write_text("VALUE = 1\n", encoding="utf-8")
        result, _, stderr = self._run("--write")
        self.assertEqual(1, result)
        self.assertIn("marker contains unauthorized content", stderr)
        self.assertEqual("VALUE = 1\n", marker.read_text(encoding="utf-8"))
        self.assertFalse((self.root / "contexts/__init__.py").exists())

    def test_write_fails_when_root_or_layer_is_missing(self) -> None:
        result, _, stderr = self._run("--write")
        self.assertEqual(1, result)
        self.assertIn("required directory missing: contexts", stderr)
        self._create_structure()
        shutil.rmtree(self.root / "contexts/raster/application")
        result, _, stderr = self._run("--write")
        self.assertEqual(1, result)
        self.assertIn("required directory missing: contexts/raster/application", stderr)

    def test_real_packages_import_without_premature_symbols(self) -> None:
        repository_root = Path(__file__).resolve().parents[3]
        for relative in generator._MARKER_PATHS:
            module_name = ".".join(relative.parent.parts)
            if relative == Path("contexts/__init__.py"):
                module_name = "contexts"
            module = importlib.import_module(module_name)
            public = {
                name
                for name, value in vars(module).items()
                if not name.startswith("_") and not isinstance(value, types.ModuleType)
            }
            self.assertEqual(set(), public, module_name)
            self.assertEqual(b"", (repository_root / relative).read_bytes())

    def test_check_rejects_unexpected_marker_in_canonical_scope(self) -> None:
        self._create_structure()
        self.assertEqual(0, self._run("--write")[0])
        unexpected = self.root / "contexts/identity/domain/nested/__init__.py"
        unexpected.parent.mkdir()
        unexpected.write_bytes(b"")
        result, _, stderr = self._run("--check")
        self.assertEqual(1, result)
        self.assertIn("unexpected marker in canonical scope", stderr)

    def test_whitespace_content_is_never_conforming(self) -> None:
        self._create_structure()
        self.assertEqual(0, self._run("--write")[0])
        marker = self.root / "contexts/identity/domain/__init__.py"
        for content in (b"\n", b" \t"):
            with self.subTest(content=content):
                marker.write_bytes(content)
                result, _, stderr = self._run("--check")
                self.assertEqual(1, result)
                self.assertIn("marker contains unauthorized content", stderr)
                errors, conforming, created = generator._write(self.root)
                self.assertTrue(errors)
                self.assertEqual(30, conforming)
                self.assertEqual(0, created)

    def test_non_regular_marker_path_is_rejected_without_destruction(self) -> None:
        self._create_structure()
        self.assertEqual(0, self._run("--write")[0])
        marker = self.root / "contexts/identity/domain/__init__.py"
        marker.unlink()
        marker.mkdir()
        sentinel = marker / "preserve.txt"
        sentinel.write_bytes(b"preserve")

        check_result, _, check_stderr = self._run("--check")
        write_result, _, write_stderr = self._run("--write")
        errors, conforming, created = generator._write(self.root)

        self.assertEqual(1, check_result)
        self.assertIn("marker path is not a regular file", check_stderr)
        self.assertEqual(1, write_result)
        self.assertIn("marker path is not a regular file", write_stderr)
        self.assertTrue(errors)
        self.assertEqual(30, conforming)
        self.assertEqual(0, created)
        self.assertTrue(marker.is_dir())
        self.assertEqual(b"preserve", sentinel.read_bytes())


if __name__ == "__main__":
    unittest.main()
