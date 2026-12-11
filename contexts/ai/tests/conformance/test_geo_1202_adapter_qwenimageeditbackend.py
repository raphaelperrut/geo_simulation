"""AC-GEO-1202-FR-01: QwenImageEditBackend conformance. The fake pipeline lives only here."""

import json
import zipfile
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Any, BinaryIO

import numpy as np
import pytest

from contexts.ai.adapters.geo_1202_qwen_image_edit_backend import (
    ADAPTER_VERSION,
    BACKEND_ID,
    OPERATION,
    QwenImageEditBackend,
    QwenImageEditLoader,
    QwenMemoryConfig,
    reason_from_diagnostics,
)
from contexts.ai.adapters.model_manifest import validate_model_manifest_record
from contexts.ai.application.geo_1007_model_manager import (
    Device,
    LocalEnvironment,
    ModelManager,
    ModelRegistration,
)
from contexts.ai.domain.ai_backend import AIBackend, BackendRequest

pytestmark = pytest.mark.ai_conformance
FIXTURE = (
    Path(__file__).resolve().parents[2] / "contracts-public/examples/valid/model-manifest.json"
)
MODEL_ID = "Qwen-Image-Edit-2511"
WITH_CUDA = LocalEnvironment("12.8", ("synthetic GPU",), "3.10", "9.5")
CPU_ONLY = LocalEnvironment(None, (), None, None)
PROMPT_BUNDLE = {"prompts": {"internal_prompt": "pave the yard", "negative_prompt": "blur"}}


@dataclass
class FakeResult:
    images: list[Any]


class FakePipeline:
    """Test-only stand-in for QwenImageEditPlusPipeline; never registered as a backend."""

    def __init__(self, output: Any = None, error: Exception | None = None) -> None:
        self.output, self.error = output, error
        self.calls: list[dict[str, Any]] = []

    def __call__(self, **kwargs: Any) -> FakeResult:
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        return FakeResult([self.output])


def install(root: Path, *, eligible: bool = True, payload: bytes = b"ckpt") -> None:
    folder = root / "tenant-a" / MODEL_ID
    folder.mkdir(parents=True)
    manifest = json.loads(FIXTURE.read_text(encoding="utf-8"))
    manifest.update(model_id=MODEL_ID, revision="rev-test")
    if eligible:
        manifest.update(
            checkpoint_hash=sha256(payload).hexdigest(),
            checkpoint_hash_attestation="VERIFIED",
            capability_maturity="CANARY",
            execution_eligible=True,
        )
        manifest["benchmark"].update(status="PROJECT_VERIFIED", promotion_eligible=True)
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (folder / "checkpoint").write_bytes(payload)


def backend(
    root: Path, pipeline: Any, env: LocalEnvironment = WITH_CUDA, *, eligible: bool = True
) -> QwenImageEditBackend:
    install(root, eligible=eligible)

    def loader(registration: ModelRegistration, stream: BinaryIO, device: Device, /) -> Any:
        return pipeline

    manager = ModelManager(root, "tenant-a", validate_model_manifest_record, loader, lambda: env)
    return QwenImageEditBackend(
        manager, model_id=MODEL_ID, to_image=lambda a: a, from_image=lambda a: a
    )


def request(method: str = "execute", key: str | None = "k1", /, **payload: Any) -> BackendRequest:
    return BackendRequest(method, "req-1", "tenant-a", key, payload)


def inputs(h: int = 4, w: int = 6) -> dict[str, Any]:
    patch = np.arange(h * w * 3, dtype=np.uint8).reshape(h, w, 3)
    mask = np.zeros((h, w), dtype=bool)
    mask[1:3, 2:5] = True
    return {"patch": patch, "mask": mask, "prompt_bundle": PROMPT_BUNDLE}


def test_port_and_identity(tmp_path: Path) -> None:
    adapter: AIBackend = backend(tmp_path, FakePipeline())
    assert BACKEND_ID == "ImageEditBackend"
    assert ADAPTER_VERSION
    ok = adapter.supports(request("supports", operation=OPERATION, modalities=["RASTER"]))
    assert ok.payload["supported"] is True
    for payload in (
        {"operation": "mask.segment.v1", "modalities": ["RASTER"]},
        {"operation": OPERATION, "modalities": ["VECTOR"]},
    ):
        denied = adapter.supports(request("supports", **payload))
        assert denied.payload["supported"] is False
        assert denied.payload["reason_codes"] == ["UNSUPPORTED"]


def test_estimate_per_variant_without_loading(tmp_path: Path) -> None:
    adapter = backend(tmp_path, FakePipeline())
    response = adapter.estimate(request("estimate"))
    rows = {row["variant"]: row for row in response.payload["estimates"]}
    assert set(rows) == {"bf16", "fp8", "gguf_q4", "gguf_q2k"}
    assert rows["gguf_q2k"]["vram_gb"] == "~8" and rows["gguf_q2k"]["loadable"] is False
    assert response.payload["selected_variant"] == "fp8"
    assert all(row["evidence"] == "ESTIMATIVA" for row in rows.values())


def test_execute_overlay_preserves_outside_mask_and_base(tmp_path: Path) -> None:
    data = inputs()
    base = data["patch"].copy()
    edited = np.full((8, 12, 3), 200, dtype=np.uint8)  # pipeline size != patch size
    pipe = FakePipeline(edited)
    adapter = backend(tmp_path, pipe)
    response = adapter.execute(request(**data))
    assert response.status == "OK", response.reason_code
    out = response.payload["image"]
    assert out.shape == base.shape == (4, 6, 3)
    mask = data["mask"]
    assert np.array_equal(out[~mask], base[~mask])
    assert (out[mask] == 200).all()
    assert np.array_equal(data["patch"], base)  # base never mutated
    assert response.payload["backend_id"] == "ImageEditBackend"
    assert response.payload["model_version"] == "Qwen-Image-Edit-2511@rev-test"
    assert response.payload["dimensions"] == {"height": 4, "width": 6}
    assert response.payload["overlay"]["base_sha256"] == sha256(base.tobytes()).hexdigest()
    assert pipe.calls[0]["prompt"] == "pave the yard"
    assert adapter.validate(request("validate", **{**data, "image": out})).status == "OK"
    published = adapter.publish(request("publish", **response.payload))
    assert published.status == "OK"
    assert published.payload["model_version"] and published.payload["backend_id"]


@pytest.mark.parametrize(
    ("drop", "reason"),
    [("patch", "VISUAL_CONTEXT_REQUIRED"), ("mask", "VISUAL_CONTEXT_REQUIRED")],
)
def test_missing_visual_context(tmp_path: Path, drop: str, reason: str) -> None:
    data = inputs()
    del data[drop]
    response = backend(tmp_path, FakePipeline()).execute(request(**data))
    assert (response.status, response.reason_code) == ("FAILED", reason)


def test_invalid_requests(tmp_path: Path) -> None:
    adapter = backend(tmp_path, FakePipeline())
    bad_mask = {**inputs(), "mask": np.zeros((3, 3), dtype=bool)}  # no silent resize
    assert adapter.execute(request(**bad_mask)).reason_code == "INVALID_REQUEST"
    no_prompt = {**inputs(), "prompt_bundle": {}}
    assert adapter.execute(request(**no_prompt)).reason_code == "INVALID_REQUEST"
    with pytest.raises(ValueError):
        request("execute", None, **inputs())
    blank = request(**inputs())
    object.__setattr__(blank, "idempotency_key", " ")
    assert adapter.execute(blank).reason_code == "INVALID_REQUEST"


@pytest.mark.parametrize(
    ("error", "reason"),
    [
        (MemoryError(), "RESOURCE_EXHAUSTED"),
        (RuntimeError("secret prompt pave the yard"), "INFERENCE_FAILED"),
    ],
)
def test_inference_errors_are_typed_and_redacted(
    tmp_path: Path, error: Exception, reason: str
) -> None:
    response = backend(tmp_path, FakePipeline(error=error)).execute(request(**inputs()))
    assert response.reason_code == reason
    assert "pave the yard" not in repr(response.payload) + repr(response.reason_code)


@pytest.mark.parametrize(
    "output",
    [None, np.zeros((4, 6), dtype=np.uint8), np.zeros((4, 6, 3), dtype=np.float32)],
)
def test_malformed_output(tmp_path: Path, output: Any) -> None:
    response = backend(tmp_path, FakePipeline(output)).execute(request(**inputs()))
    assert response.reason_code == "OUTPUT_INVALID"


def test_policy_denied_when_ineligible_or_no_device(tmp_path: Path) -> None:
    out = np.zeros((4, 6, 3), dtype=np.uint8)
    ineligible = backend(tmp_path / "a", FakePipeline(out), eligible=False)
    assert ineligible.execute(request(**inputs())).reason_code == "POLICY_DENIED"
    assert reason_from_diagnostics(("FALLBACK_REJECTED",)) == "POLICY_DENIED"


def test_validate_rejects_changed_pixels_outside_mask(tmp_path: Path) -> None:
    data = inputs()
    tampered = data["patch"].copy()
    tampered[0, 0] = 255 - tampered[0, 0]
    adapter = backend(tmp_path, FakePipeline())
    response = adapter.validate(request("validate", **{**data, "image": tampered}))
    assert response.reason_code == "OUTPUT_INVALID"


def test_publish_requires_lineage(tmp_path: Path) -> None:
    adapter = backend(tmp_path, FakePipeline())
    image = np.zeros((2, 2, 3), dtype=np.uint8)
    for payload in (
        {"image": image, "model_version": "", "backend_id": BACKEND_ID},
        {"image": image, "model_version": "v", "backend_id": " "},
    ):
        assert adapter.publish(request("publish", **payload)).reason_code == "INVALID_REQUEST"


def test_real_loader_fails_typed_without_stack(tmp_path: Path) -> None:
    """Real load path (no fake): missing torch/diffusers/CUDA/checkpoint is never an image."""
    folder = tmp_path / "tenant-a" / MODEL_ID
    install(tmp_path, payload=b"not-a-diffusers-archive")
    loader = QwenImageEditLoader()
    manager = ModelManager(
        tmp_path, "tenant-a", validate_model_manifest_record, loader, lambda: WITH_CUDA
    )
    adapter = QwenImageEditBackend(manager, model_id=MODEL_ID)
    response = adapter.execute(request(**inputs()))
    assert response.status == "FAILED"
    assert response.reason_code in {"DEPENDENCY_UNAVAILABLE", "MODEL_LOAD_FAILED"}
    assert "image" not in response.payload
    (folder / "checkpoint").unlink()
    absent = adapter.execute(request(**inputs()))
    assert (absent.status, absent.reason_code) == ("FAILED", "DEPENDENCY_UNAVAILABLE")


def test_gguf_variants_are_not_loadable_and_config_defaults() -> None:
    config = QwenMemoryConfig()
    assert (config.variant, config.encoder_offload, config.vae_offload) == ("fp8", "cpu", "cpu")
    env = {"GEO_QWEN_VARIANT": "gguf_q2k", "GEO_QWEN_STEPS": "8"}
    assert QwenMemoryConfig.from_env(env).num_inference_steps == 8
    with pytest.raises(ValueError):
        QwenMemoryConfig(variant="int3")  # type: ignore[arg-type]
    loader = QwenImageEditLoader(QwenMemoryConfig.from_env(env))
    with pytest.raises(Exception, match="VARIANT_LOADER_NOT_WIRED"):
        loader(None, None, "cuda")  # type: ignore[arg-type]


def test_zip_extraction_rejects_path_escape(tmp_path: Path) -> None:
    from contexts.ai.adapters.geo_1202_qwen_image_edit_backend import _extract

    archive = tmp_path / "bad.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("../evil", "x")
    with archive.open("rb") as stream, pytest.raises(ValueError, match="ARCHIVE_PATH_ESCAPE"):
        _extract(stream, tmp_path / "out")
