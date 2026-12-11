from dataclasses import replace

import pytest

from contexts.ai.application.geo_1201_selecionar_versao_e_licenca import (
    OFFICIAL_REPOSITORY,
    ModelRegistration,
    derivative_allowed,
    licenses_allowed,
)

pytestmark = pytest.mark.ai_conformance


@pytest.mark.parametrize(
    ("model_license", "loader_license", "allowed"),
    [
        ("Apache-2.0", "Apache-2.0", True),
        ("Qwen Research License", "Apache-2.0", False),  # Qwen-Image-2.1
        ("qwen-research", "Apache-2.0", False),
        ("Apache-2.0", "Qwen Research License", False),
        ("unknown", "Apache-2.0", False),
        ("Apache-2.0", "unknown", False),
    ],
)
def test_both_licenses_must_be_allowed(
    model_license: str, loader_license: str, allowed: bool
) -> None:
    assert licenses_allowed(model_license, runtime_engine_license=loader_license) is allowed
    if not allowed:
        with pytest.raises(ValueError, match="^LICENSE_DENIED$"):
            ModelRegistration(license=model_license, runtime_engine_license=loader_license)


@pytest.mark.parametrize("version", ["Qwen-Image-Edit", "Qwen-Image-Edit-2509"])
def test_fallback_does_not_inherit_approval(version: str) -> None:
    with pytest.raises(ValueError, match="^MODEL_NOT_SELECTED$"):
        ModelRegistration(version=version)


def test_selection_and_estimates() -> None:
    registration = ModelRegistration()
    assert registration.version == "Qwen-Image-Edit-2511"
    assert registration.upstream_repository == OFFICIAL_REPOSITORY
    assert registration.viability_status == "VIABILIDADE_A_PROVAR"
    assert [(layer.layer, layer.vram_gb) for layer in registration.vram_estimates] == [
        ("BF16", "≥24"),
        ("FP8", "~16"),
        ("GGUF Q4", "~11–12"),
        ("GGUF Q2_K", "~8"),
    ]
    assert all(layer.evidence == "ESTIMATIVA" for layer in registration.vram_estimates)


def test_pending_pin_remains_experimental_and_ineligible() -> None:
    registration = ModelRegistration()
    assert registration.checkpoint_pin_status == "PENDING_CHECKPOINT_PIN"
    assert registration.capability_maturity == "EXPERIMENTAL"
    assert registration.checkpoint_hash is None
    assert registration.checkpoint_hash_attestation == "UNVERIFIED"
    assert registration.execution_eligible is False

    with pytest.raises(ValueError, match="^PENDING_CHECKPOINT_PIN$"):
        replace(registration, checkpoint_hash_attestation="VERIFIED")
    with pytest.raises(ValueError, match="^PENDING_CHECKPOINT_PIN$"):
        replace(registration, execution_eligible=True)
    with pytest.raises(ValueError, match="^PENDING_CHECKPOINT_PIN$"):
        replace(registration, checkpoint_hash_attestation="VERIFIED", execution_eligible=True)
    with pytest.raises(ValueError, match="^PENDING_CHECKPOINT_PIN$"):
        replace(registration, checkpoint_hash="a" * 64)


def test_derivative_requires_registered_origin_official_upstream_and_sha256() -> None:
    origin = "https://huggingface.co/test-publisher/test-derivative"
    digest = "a" * 64
    registered = frozenset({origin})
    assert derivative_allowed(
        origin, digest, upstream_repository=OFFICIAL_REPOSITORY, registered_origins=registered
    )
    assert not derivative_allowed(
        None, digest, upstream_repository=OFFICIAL_REPOSITORY, registered_origins=registered
    )
    assert not derivative_allowed(
        "https://huggingface.co/mirror",
        digest,
        upstream_repository=OFFICIAL_REPOSITORY,
        registered_origins=registered,
    )
    assert not derivative_allowed(
        origin, None, upstream_repository=OFFICIAL_REPOSITORY, registered_origins=registered
    )
    assert not derivative_allowed(
        origin, digest, upstream_repository="unknown", registered_origins=registered
    )
    with pytest.raises(ValueError, match="^MODEL_NOT_SELECTED$"):
        ModelRegistration(upstream_repository=origin)
