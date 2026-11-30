"""Versioned internal source terms bound to a fail-closed license text hash (stdlib only)."""

from __future__ import annotations

import hashlib
import hmac
import re
from dataclasses import dataclass
from datetime import datetime

_HASH = re.compile(r"[0-9a-f]{64}")


def compute_license_text_hash(text: str, key: bytes) -> str:
    """HMAC-SHA-256 hex digest (64 chars) of the terms text."""
    if not isinstance(key, bytes) or not key:
        raise ValueError("hmac key must be non-empty bytes")
    return hmac.new(key, text.encode("utf-8"), hashlib.sha256).hexdigest()


@dataclass(frozen=True)
class SourceTerms:
    """One immutable version of the internal terms of a source."""

    terms_id: str
    version: int
    text: str
    license_text_hash: str | None
    effective_from: datetime

    def __post_init__(self) -> None:
        if not isinstance(self.terms_id, str) or not self.terms_id.strip():
            raise ValueError("terms_id must not be blank")
        if isinstance(self.version, bool) or not isinstance(self.version, int) or self.version < 1:
            raise ValueError("version must be a positive integer")
        if not isinstance(self.text, str) or not self.text.strip():
            raise ValueError("text must not be blank")
        if self.effective_from.tzinfo is None or self.effective_from.utcoffset() is None:
            raise ValueError("effective_from must be timezone-aware")

    def is_valid(self, key: bytes) -> bool:
        """Fail-closed: null, malformed or divergent hash is invalid."""
        h = self.license_text_hash
        if not isinstance(h, str) or not _HASH.fullmatch(h):
            return False
        return hmac.compare_digest(h, compute_license_text_hash(self.text, key))

    def require_valid(self, key: bytes) -> None:
        if not self.is_valid(key):
            raise ValueError("license_text_hash missing or diverges from text")

    @classmethod
    def create(
        cls, terms_id: str, version: int, text: str, effective_from: datetime, key: bytes
    ) -> SourceTerms:
        return cls(terms_id, version, text, compute_license_text_hash(text, key), effective_from)

    def new_version(self, text: str, effective_from: datetime, key: bytes) -> SourceTerms:
        """Changed text ⇒ next version with its own new hash."""
        if text == self.text:
            raise ValueError("text unchanged; no new version")
        return SourceTerms.create(self.terms_id, self.version + 1, text, effective_from, key)
