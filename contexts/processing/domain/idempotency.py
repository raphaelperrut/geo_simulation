"""FOUND-0021: idempotency semantics (key/fingerprint, dedup window, replay, output CAS).

Adds semantics over fields declared by FOUND-0020 (Job); it does not redeclare Job/TaskAttempt.
Pure domain: no ORM, driver or clock; the caller passes ``now``.
"""

import json
import re
import unicodedata
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from hashlib import sha256
from typing import Literal
from uuid import UUID

from contexts.processing.domain.unit_of_work import (
    OperationRecord,
    OutboxMessage,
    UnitOfWork,
)
from contexts.processing.domain.workflow_run import (
    _require_aware,
    _require_text,
    _require_uuid7,
)

IDEMPOTENCY_KEY_MIN_LENGTH = 8
IDEMPOTENCY_KEY_MAX_LENGTH = 255
FINGERPRINT_MIN_LENGTH = 16
DEFAULT_DEDUP_WINDOW_SECONDS = 86_400
SHA256_HEX = re.compile(r"^[a-f0-9]{64}$")

DedupOutcome = Literal["NEW", "REPLAY", "CONFLICT"]


def _canonical(value: str, name: str, min_length: int, max_length: int) -> str:
    _require_text(value, name)
    text = unicodedata.normalize("NFC", value).strip()
    if any(unicodedata.category(c).startswith("C") or c.isspace() for c in text):
        raise ValueError(f"{name} must not contain whitespace or control characters")
    if not min_length <= len(text) <= max_length:
        raise ValueError(f"{name} length must be within {min_length}..{max_length}")
    return text


def normalize_idempotency_key(value: str) -> str:
    """Canonical key: NFC, trimmed, no inner whitespace/control, case preserved, min 8."""
    return _canonical(
        value, "idempotency_key", IDEMPOTENCY_KEY_MIN_LENGTH, IDEMPOTENCY_KEY_MAX_LENGTH
    )


def normalize_operation_fingerprint(value: str) -> str:
    """Canonical fingerprint: NFC, trimmed, lowercase, min 16."""
    return _canonical(
        value, "operation_fingerprint", FINGERPRINT_MIN_LENGTH, IDEMPOTENCY_KEY_MAX_LENGTH
    ).lower()


def validate_input_hash(value: str) -> str:
    """input_hash is a lowercase sha256 hex digest (^[a-f0-9]{64}$)."""
    if not SHA256_HEX.fullmatch(value):
        raise ValueError("input_hash must be a lowercase sha256 hex digest")
    return value


def compute_input_hash(payload: object) -> str:
    """sha256 of the canonical JSON (sorted keys, compact) of a JSON-serializable input."""
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return sha256(text.encode("utf-8")).hexdigest()


def compute_operation_fingerprint(operation_type: str, input_hash: str) -> str:
    """Deterministic fingerprint (sha256 hex) of operation type + input_hash."""
    _require_text(operation_type, "operation_type")
    validate_input_hash(input_hash)
    return sha256(f"{operation_type.strip()}\n{input_hash}".encode()).hexdigest()


@dataclass(frozen=True)
class DedupScope:
    """Isolation scope of a key: the same key in another scope never collides (ADR-018)."""

    tenant_id: UUID
    organization_id: UUID
    project_id: UUID | None

    def __post_init__(self) -> None:
        _require_uuid7(self.tenant_id, "tenant_id")
        _require_uuid7(self.organization_id, "organization_id")
        if self.project_id is not None:
            _require_uuid7(self.project_id, "project_id")


@dataclass(frozen=True)
class DedupKey:
    """Composite dedup identity: scope + normalized idempotency_key."""

    scope: DedupScope
    idempotency_key: str

    def __post_init__(self) -> None:
        if self.idempotency_key != normalize_idempotency_key(self.idempotency_key):
            raise ValueError("idempotency_key must be normalized")

    @classmethod
    def of(cls, scope: DedupScope, raw_key: str) -> "DedupKey":
        return cls(scope, normalize_idempotency_key(raw_key))


@dataclass(frozen=True)
class DedupPolicy:
    """Retention window of processed keys and replay rule (policy only, no runtime)."""

    window_seconds: int = DEFAULT_DEDUP_WINDOW_SECONDS
    replay_returns_original: bool = True

    def __post_init__(self) -> None:
        if self.window_seconds < 1:
            raise ValueError("window_seconds must be positive")
        if not self.replay_returns_original:
            raise ValueError("replay must return the original result, never re-execute effects")


@dataclass(frozen=True)
class DedupRecord:
    """Processed key retained for the dedup window; immutable after creation."""

    key: DedupKey
    operation_fingerprint: str
    input_hash: str
    job_id: UUID
    first_seen_at: datetime
    expires_at: datetime

    def __post_init__(self) -> None:
        if self.operation_fingerprint != normalize_operation_fingerprint(
            self.operation_fingerprint
        ):
            raise ValueError("operation_fingerprint must be normalized")
        validate_input_hash(self.input_hash)
        _require_uuid7(self.job_id, "job_id")
        _require_aware(self.first_seen_at, "first_seen_at")
        _require_aware(self.expires_at, "expires_at")
        if self.expires_at <= self.first_seen_at:
            raise ValueError("expires_at must follow first_seen_at")

    @classmethod
    def create(
        cls,
        key: DedupKey,
        operation_fingerprint: str,
        input_hash: str,
        job_id: UUID,
        now: datetime,
        policy: DedupPolicy,
    ) -> "DedupRecord":
        return cls(
            key,
            normalize_operation_fingerprint(operation_fingerprint),
            validate_input_hash(input_hash),
            job_id,
            now,
            now + timedelta(seconds=policy.window_seconds),
        )

    def is_active(self, now: datetime) -> bool:
        return now < self.expires_at


@dataclass(frozen=True)
class DedupDecision:
    """NEW: execute; REPLAY: return job_id, zero new effects; CONFLICT: reject (key reuse)."""

    outcome: DedupOutcome
    job_id: UUID | None = None

    @property
    def emits_effects(self) -> bool:
        return self.outcome == "NEW"


def decide_dedup(
    existing: DedupRecord | None,
    key: DedupKey,
    operation_fingerprint: str,
    input_hash: str,
    now: datetime,
) -> DedupDecision:
    """Resolve a submission against the record found for the same scoped key (if any)."""
    fingerprint = normalize_operation_fingerprint(operation_fingerprint)
    validate_input_hash(input_hash)
    _require_aware(now, "now")
    if existing is None or not existing.is_active(now):
        return DedupDecision("NEW")
    if existing.key != key:
        raise ValueError("record belongs to another scope/key")
    if (existing.operation_fingerprint, existing.input_hash) != (fingerprint, input_hash):
        return DedupDecision("CONFLICT", existing.job_id)
    return DedupDecision("REPLAY", existing.job_id)


class StaleOutputPublicationError(Exception):
    """Compare-and-set lost: publication_version differs from the expected guard."""


@dataclass(frozen=True)
class OutputPublication:
    """Official output pointer guarded by a monotonic publication_version (starts at 0)."""

    job_id: UUID
    tenant_id: UUID
    official_output_artifact_id: str | None = None
    publication_version: int = 0

    def __post_init__(self) -> None:
        _require_uuid7(self.job_id, "job_id")
        _require_uuid7(self.tenant_id, "tenant_id")
        if self.publication_version < 0:
            raise ValueError("publication_version must not be negative")
        if self.official_output_artifact_id is not None:
            _require_text(self.official_output_artifact_id, "official_output_artifact_id")
        if (self.official_output_artifact_id is None) != (self.publication_version == 0):
            raise ValueError("artifact id is set iff publication_version > 0")


def promote_official_output(
    current: OutputPublication,
    expected_version: int,
    artifact_id: str,
    uow: UnitOfWork,
    message_id: UUID,
    now: datetime,
) -> OutputPublication:
    """Compare-and-set inside the UnitOfWork; the caller commits.

    - Same artifact already published: replay, returns ``current`` untouched, no effects.
    - Another artifact already published: immutable, rejected.
    - ``expected_version`` differs from the current guard: stale, rejected.
    - Otherwise publishes with version + 1, registers the operation and enqueues one
      outbox message whose idempotency_key is deterministic (redelivery-safe).
    """
    _require_text(artifact_id, "official_output_artifact_id")
    if current.official_output_artifact_id == artifact_id:
        return current
    if current.official_output_artifact_id is not None:
        raise ValueError("official_output_artifact_id is immutable once published")
    if expected_version != current.publication_version:
        raise StaleOutputPublicationError("publication_version guard mismatch")
    promoted = replace(
        current,
        official_output_artifact_id=artifact_id,
        publication_version=current.publication_version + 1,
    )
    uow.register(
        OperationRecord(current.tenant_id, "Job", current.job_id, "PROMOTE_OFFICIAL_OUTPUT", now)
    )
    uow.outbox.enqueue(
        OutboxMessage(
            message_id=message_id,
            tenant_id=current.tenant_id,
            aggregate_type="Job",
            aggregate_id=current.job_id,
            event_type="processing.job.official_output_published",
            schema_version="1.0.0",
            payload=json.dumps(
                {"artifact_id": artifact_id, "publication_version": promoted.publication_version},
                sort_keys=True,
            ),
            occurred_at=now,
            idempotency_key=f"output-published:{current.job_id}:{promoted.publication_version}",
        )
    )
    return promoted


def next_attempt_number(existing_numbers: tuple[int, ...]) -> int:
    """attempt_number is an int >= 1, incremented per attempt (FOUND-0020 invariant)."""
    if list(existing_numbers) != list(range(1, len(existing_numbers) + 1)):
        raise ValueError("attempt_number must be monotonic and unique per Job")
    return len(existing_numbers) + 1
