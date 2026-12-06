"""The shared identity derivation preserves persisted GEO-0901 identifiers."""

from hashlib import sha256
from uuid import UUID

import pytest

from contexts.processing.domain.geo_0901_identidade_derivada import derive_uuid7


@pytest.mark.geo
@pytest.mark.parametrize(
    ("kind", "value"),
    [
        ("tenant", "tenant-a"),
        ("tenant", "tenant-b"),
        ("organization", "organização"),
        ("project", "019a91b1-0550-787e-be09-0e8b119cbb3d"),
    ],
)
def test_identity_matches_original_formula(kind: str, value: str) -> None:
    raw = bytearray(sha256(f"geo-0901:{kind}:{value}".encode()).digest()[:16])
    raw[6] = (raw[6] & 0x0F) | 0x70
    raw[8] = (raw[8] & 0x3F) | 0x80
    assert derive_uuid7(kind, value) == UUID(bytes=bytes(raw))
