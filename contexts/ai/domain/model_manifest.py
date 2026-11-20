"""Model Manifest Contract domain: frozen, fail-closed values.

Model-agnostic: no backend, model or provider type is imported. A manifest is
execution-eligible only with a VERIFIED checkpoint hash and a project-verified
benchmark that is promotion eligible.
"""

from dataclasses import dataclass

MOVING_TAGS = ("latest", "main", "master")
HASH_VERIFIED = "VERIFIED"
HASH_UNVERIFIED = "UNVERIFIED"
BENCHMARK_PROJECT_VERIFIED = "PROJECT_VERIFIED"
UNPROMOTED_MATURITY = ("EXPERIMENTAL", "BLOCKED")
REQUIRED_DIMENSIONS = (
    "latency",
    "throughput",
    "ram",
    "storage",
    "cold_start",
    "operational_cost",
)


@dataclass(frozen=True)
class ModelManifestView:
    """Immutable projection of the manifest facts that gate execution."""

    provider: str
    model_id: str
    revision: str
    checkpoint_hash: str | None
    checkpoint_hash_attestation: str
    runtime_revision: str
    capability_maturity: str
    benchmark_status: str
    promotion_eligible: bool
    execution_eligible: bool

    def __post_init__(self) -> None:
        if self.revision in MOVING_TAGS:
            raise ValueError("revision must be immutable, not a moving tag")
        if self.checkpoint_hash_attestation == HASH_VERIFIED and not self.checkpoint_hash:
            raise ValueError("VERIFIED requires a factual SHA-256")
        if self.checkpoint_hash_attestation == HASH_UNVERIFIED and self.checkpoint_hash:
            raise ValueError("UNVERIFIED requires a null checkpoint_hash")


def is_execution_allowed(view: ModelManifestView) -> bool:
    """Fail-closed: all three conditions are cumulative."""
    return (
        view.checkpoint_hash_attestation == HASH_VERIFIED
        and view.benchmark_status == BENCHMARK_PROJECT_VERIFIED
        and view.promotion_eligible
    )
