"""Model selection policy for GEO-1201. No checkpoints or loaders are accessed."""

import re
from dataclasses import dataclass, field
from typing import Literal

SELECTED_VERSION = "Qwen-Image-Edit-2511"
OFFICIAL_REPOSITORY = f"https://huggingface.co/Qwen/{SELECTED_VERSION}"
ALLOWED_LICENSES = frozenset({"Apache-2.0"})
DENIED_LICENSES = frozenset({"Qwen Research License", "qwen-research"})


def licenses_allowed(license: str, *, runtime_engine_license: str) -> bool:
    """Require independent license admission for the weights and their loader."""
    licenses = {license, runtime_engine_license}
    return licenses.isdisjoint(DENIED_LICENSES) and licenses <= ALLOWED_LICENSES


def derivative_allowed(
    origin: str | None,
    sha256: str | None,
    *,
    upstream_repository: str,
    registered_origins: frozenset[str],
) -> bool:
    """Check a separate derivative record against reviewed, attributed origins."""
    return (
        upstream_repository == OFFICIAL_REPOSITORY
        and origin is not None
        and bool(origin.strip())
        and origin in registered_origins
        and sha256 is not None
        and re.fullmatch(r"[a-f0-9]{64}", sha256) is not None
    )


@dataclass(frozen=True)
class VramEstimate:
    layer: str
    vram_gb: str
    evidence: Literal["ESTIMATIVA"] = field(default="ESTIMATIVA", init=False)


VRAM_ESTIMATES = (
    VramEstimate("BF16", "≥24"),
    VramEstimate("FP8", "~16"),
    VramEstimate("GGUF Q4", "~11–12"),
    VramEstimate("GGUF Q2_K", "~8"),
)


@dataclass(frozen=True)
class QwenModelRegistration:
    """Registration of the official selection while the checkpoint pin is pending."""

    version: str = SELECTED_VERSION
    upstream_repository: str = OFFICIAL_REPOSITORY
    license: str = "Apache-2.0"
    runtime_engine_license: str = "Apache-2.0"
    checkpoint_hash: str | None = None
    checkpoint_hash_attestation: str = "UNVERIFIED"
    execution_eligible: bool = False
    vram_estimates: tuple[VramEstimate, ...] = field(default=VRAM_ESTIMATES, init=False)
    viability_status: str = field(default="VIABILIDADE_A_PROVAR", init=False)
    checkpoint_pin_status: str = field(default="PENDING_CHECKPOINT_PIN", init=False)
    capability_maturity: str = field(default="EXPERIMENTAL", init=False)

    def __post_init__(self) -> None:
        if self.version != SELECTED_VERSION or self.upstream_repository != OFFICIAL_REPOSITORY:
            raise ValueError("MODEL_NOT_SELECTED")
        if not licenses_allowed(self.license, runtime_engine_license=self.runtime_engine_license):
            raise ValueError("LICENSE_DENIED")
        if (
            self.checkpoint_hash is not None
            or self.checkpoint_hash_attestation != "UNVERIFIED"
            or self.execution_eligible is not False
        ):
            raise ValueError(self.checkpoint_pin_status)


# Registration of this selection is distinct from the Model Manager runtime record.
ModelRegistration = QwenModelRegistration
