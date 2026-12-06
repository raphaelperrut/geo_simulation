"""Stable Processing identifiers for GEO-0901."""

from hashlib import sha256
from uuid import UUID


def derive_uuid7(kind: str, value: str) -> UUID:
    """Preserve the UUIDv7-shaped identifier derived from a GEO-0901 ID."""
    raw = bytearray(sha256(f"geo-0901:{kind}:{value}".encode()).digest()[:16])
    raw[6] = (raw[6] & 0x0F) | 0x70
    raw[8] = (raw[8] & 0x3F) | 0x80
    return UUID(bytes=bytes(raw))
