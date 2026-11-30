"""Immutable Catalog metadata of a labelled synthetic simulation output."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Any
from uuid import UUID

from contexts.catalog.domain.provider_policy import (
    _require_aware,
    _require_text,
    _require_uuid7,
)

SYNTHETIC_LABEL = "SYNTHETIC"
MAX_PROMPT_CHARACTERS = 4000
MAX_PARAMETERS_BYTES = 16 * 1024
SECRET_KEY_MARKERS = {
    "key",
    "apikey",
    "token",
    "secret",
    "password",
    "passwd",
    "authorization",
    "auth",
    "credential",
    "credentials",
}
_KEY_PART_SEPARATOR = re.compile(r"[_.-]+|(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")
_SHA256 = re.compile(r"[0-9a-f]{64}")
_BIGINT_MIN, _BIGINT_MAX = -(2**63), 2**63 - 1


def prompt_digest(prompt_text: str) -> str:
    """SHA-256 of the exact UTF-8 bytes of the prompt (no trimming or normalisation)."""
    return hashlib.sha256(prompt_text.encode("utf-8")).hexdigest()


def _reject_secret_keys(value: Any) -> None:
    if isinstance(value, dict):
        for name, item in value.items():
            if not isinstance(name, str):
                raise ValueError("parameters keys must be text")
            if any(part.lower() in SECRET_KEY_MARKERS for part in _KEY_PART_SEPARATOR.split(name)):
                raise ValueError("parameters must not contain secret-like keys")
            _reject_secret_keys(item)
    elif isinstance(value, list | tuple):
        for item in value:
            _reject_secret_keys(item)


@dataclass(frozen=True, kw_only=True)
class SimulationMetadata:
    simulation_id: UUID
    project_id: str
    created_by: str
    created_at: datetime
    output_sha256: str
    output_media_type: str
    prompt_text: str
    prompt_sha256: str
    engine_name: str
    engine_version: str
    seed: int
    parameters: dict[str, Any]
    label: str = SYNTHETIC_LABEL
    source_id: str | None = None
    correlation_id: str | None = None

    def __post_init__(self) -> None:
        _require_uuid7(self.simulation_id, "simulation_id")
        _require_text(self, "project_id", "created_by")
        if not isinstance(self.created_at, datetime):
            raise ValueError("created_at must be a datetime")
        _require_aware(self.created_at, "created_at")
        if self.label != SYNTHETIC_LABEL:
            raise ValueError("label must be SYNTHETIC")
        _require_text(self, "prompt_text", "output_media_type", "engine_name", "engine_version")
        if len(self.prompt_text) > MAX_PROMPT_CHARACTERS:
            raise ValueError("prompt_text must have at most 4000 characters")
        self._require_digest("prompt_sha256")
        self._require_digest("output_sha256")
        if self.prompt_sha256 != prompt_digest(self.prompt_text):
            raise ValueError("prompt_sha256 does not match prompt_text")
        for field in ("source_id", "correlation_id"):
            if getattr(self, field) is not None:
                _require_text(self, field)
        if type(self.seed) is not int or not _BIGINT_MIN <= self.seed <= _BIGINT_MAX:
            raise ValueError("seed must be a 64-bit integer")
        if not isinstance(self.parameters, dict):
            raise ValueError("parameters must be a JSON object")
        _reject_secret_keys(self.parameters)
        try:
            encoded = json.dumps(self.parameters, allow_nan=False).encode("utf-8")
        except (TypeError, ValueError):
            raise ValueError("parameters must be JSON serializable") from None
        if len(encoded) > MAX_PARAMETERS_BYTES:
            raise ValueError("parameters must have at most 16 KB")

    def _require_digest(self, field: str) -> None:
        value = getattr(self, field)
        if not isinstance(value, str) or not _SHA256.fullmatch(value):
            raise ValueError(f"{field} must be a 64-character lowercase hexadecimal SHA-256 digest")
