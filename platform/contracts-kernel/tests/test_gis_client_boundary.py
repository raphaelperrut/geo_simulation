"""FOUND-0052: conformance of the GIS client boundary contract (markdown, no runtime)."""

import json
import re
import unittest
from pathlib import Path

import pytest

pytestmark = pytest.mark.contract_api

ROOT = Path(__file__).resolve().parents[3]
CONTRACT = ROOT / "platform/contracts-kernel/contracts-public/GIS-CLIENT-BOUNDARY.md"
PROJECTION = ROOT / "05-contracts/GIS-CLIENT-BOUNDARY.md"
MANIFEST = ROOT / "platform/contracts-kernel/contracts-manifest.json"
PRIVILEGED = re.compile(
    r"(BEGIN [A-Z ]*PRIVATE|password\s*[:=]|secret\s*[:=]|localhost|127\.0\.0\.1|\.internal\b|"
    r"s3://|amqp://|redis://|postgres(ql)?://|Traceback)",
    re.IGNORECASE,
)


class GisClientBoundaryTest(unittest.TestCase):
    def setUp(self) -> None:
        self.text = CONTRACT.read_text(encoding="utf-8")

    def test_normative_references_present(self) -> None:
        for ref in ("ADR-040", "ADR-069", "ADR-037", "API.md"):
            self.assertIn(ref, self.text)

    def test_allowed_surfaces_declared(self) -> None:
        for surface in ("/api/v1", "WMS", "WMTS", "WFS", "STAC", "Anti-Corruption Layer"):
            self.assertIn(surface, self.text)

    def test_boundary_rules_declared(self) -> None:
        for rule in (
            "Descoberta ≠ ingestão",
            "write ownership",
            "external:<provider>:<id>",
            "SSRF",
            "não toca o núcleo",
        ):
            self.assertIn(rule, self.text)

    def test_no_privileged_surface_in_contract(self) -> None:
        self.assertIsNone(PRIVILEGED.search(self.text))

    def test_projection_is_byte_equal(self) -> None:
        self.assertEqual(CONTRACT.read_bytes(), PROJECTION.read_bytes())

    def test_manifest_entry(self) -> None:
        entries = json.loads(MANIFEST.read_text(encoding="utf-8"))["entries"]
        match = [e for e in entries if e["id"] == "platform-gis-client-boundary-md"]
        self.assertEqual(len(match), 1)
        self.assertEqual(match[0]["owner"], "PLATFORM")
        self.assertEqual(match[0]["format"], "markdown")


if __name__ == "__main__":
    unittest.main()
