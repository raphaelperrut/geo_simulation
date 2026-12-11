"""GEO-1202@1.9 QwenImageEditBackend: real diffusers inference behind the AIBackend port.

There is no mock backend here. Missing torch/diffusers/CUDA/checkpoint produce a typed
failure (reason_code), never a fake image. Download, cache, hash and eligibility are owned
by the GEO-1007 ModelManager; this module only supplies its ``ModelLoader`` and the five
AIBackend methods. Pixels outside the mask are copied from the base patch; the base is never
mutated. Prompts, stack traces and image bytes never appear in responses.

Checkpoint premise: the verified checkpoint stream is one archive (zip or tar) of a diffusers
pipeline directory. GGUF (llama.cpp format) is not native to diffusers: variants gguf_q4 and
gguf_q2k are estimated but the loader is not wired and fails with DEPENDENCY_UNAVAILABLE.
"""

import importlib
import tarfile
import tempfile
import zipfile
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from threading import Lock
from time import perf_counter
from typing import Any, BinaryIO, Literal

import numpy as np

from contexts.ai.application.geo_1007_model_manager import (
    Device,
    DeviceUnavailable,
    ModelManager,
    ModelRegistration,
)
from contexts.ai.application.geo_1201_selecionar_versao_e_licenca import (
    SELECTED_VERSION,
    VRAM_ESTIMATES,
)
from contexts.ai.domain.ai_backend import (
    VISUAL_CONTEXT_REQUIRED,
    BackendRequest,
    BackendResponse,
)

BACKEND_ID = "ImageEditBackend"
OPERATION = "image.edit.v1"
MODALITY = "RASTER"
ADAPTER_VERSION = "0.1.0"
DEFAULT_MODEL_ID = SELECTED_VERSION  # manager path component: <root>/<tenant>/<model_id>/

Variant = Literal["bf16", "fp8", "gguf_q4", "gguf_q2k"]
Offload = Literal["none", "cpu"]
VARIANTS: tuple[Variant, ...] = ("bf16", "fp8", "gguf_q4", "gguf_q2k")
LOADABLE_VARIANTS: frozenset[str] = frozenset({"bf16", "fp8"})
_VRAM_LAYER = {"bf16": "BF16", "fp8": "FP8", "gguf_q4": "GGUF Q4", "gguf_q2k": "GGUF Q2_K"}
# Conservative placeholders (seconds per denoising step) until the GEO-1202 smoke measures them.
_STEP_SECONDS = {"bf16": 3.0, "fp8": 6.0, "gguf_q4": 8.0, "gguf_q2k": 10.0}


class DependencyMissing(DeviceUnavailable):
    """torch, diffusers, CUDA or a loadable variant is unavailable."""


@dataclass(frozen=True)
class QwenMemoryConfig:
    """Memory/quality knobs. The default targets an 8 GB laptop GPU, not 24 GB."""

    variant: Variant = "fp8"
    encoder_offload: Offload = "cpu"
    vae_offload: Offload = "cpu"
    num_inference_steps: int = 20
    true_cfg_scale: float = 4.0
    seed: int | None = None

    def __post_init__(self) -> None:
        if self.variant not in VARIANTS:
            raise ValueError("unsupported variant")
        if self.encoder_offload not in ("none", "cpu") or self.vae_offload not in ("none", "cpu"):
            raise ValueError("unsupported offload")
        if self.num_inference_steps < 1:
            raise ValueError("num_inference_steps must be positive")

    @classmethod
    def from_env(cls, env: Mapping[str, str]) -> "QwenMemoryConfig":
        base = cls()
        seed = env.get("GEO_QWEN_SEED")
        return cls(
            variant=env.get("GEO_QWEN_VARIANT", base.variant),  # type: ignore[arg-type]
            encoder_offload=env.get("GEO_QWEN_ENCODER_OFFLOAD", base.encoder_offload),  # type: ignore[arg-type]
            vae_offload=env.get("GEO_QWEN_VAE_OFFLOAD", base.vae_offload),  # type: ignore[arg-type]
            num_inference_steps=int(env.get("GEO_QWEN_STEPS", base.num_inference_steps)),
            true_cfg_scale=float(env.get("GEO_QWEN_CFG", base.true_cfg_scale)),
            seed=int(seed) if seed else None,
        )


def _extract(stream: BinaryIO, target: Path) -> None:
    """Safely unpack a zip/tar of a diffusers directory."""
    stream.seek(0)
    if zipfile.is_zipfile(stream):
        with zipfile.ZipFile(stream) as archive:
            for name in archive.namelist():
                resolved = (target / name).resolve()
                if not resolved.is_relative_to(target.resolve()):
                    raise ValueError("ARCHIVE_PATH_ESCAPE")
            archive.extractall(target)
        return
    stream.seek(0)
    with tarfile.open(fileobj=stream, mode="r:*") as tar:
        tar.extractall(target, filter="data")


class QwenImageEditLoader:
    """ModelLoader for the GEO-1007 ModelManager: archive -> QwenImageEditPlusPipeline."""

    def __init__(self, config: QwenMemoryConfig | None = None) -> None:
        self.config = config or QwenMemoryConfig()

    def __call__(
        self, registration: ModelRegistration, checkpoint: BinaryIO, device: Device, /
    ) -> Any:
        config = self.config
        if config.variant not in LOADABLE_VARIANTS:
            raise DependencyMissing("VARIANT_LOADER_NOT_WIRED")
        try:
            torch = importlib.import_module("torch")
            diffusers = importlib.import_module("diffusers")
            pipeline_class = diffusers.QwenImageEditPlusPipeline
        except (ImportError, AttributeError) as exc:
            raise DependencyMissing("DEPENDENCY_UNAVAILABLE") from exc
        if device != "cuda" or not torch.cuda.is_available():
            raise DependencyMissing("CUDA_UNAVAILABLE")
        try:
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
                _extract(checkpoint, Path(tmp))
                pipe = pipeline_class.from_pretrained(tmp, torch_dtype=torch.bfloat16)
            if config.variant == "fp8":
                pipe.transformer.enable_layerwise_casting(
                    storage_dtype=torch.float8_e4m3fn, compute_dtype=torch.bfloat16
                )
            if config.encoder_offload == "cpu" or config.vae_offload == "cpu":
                pipe.enable_model_cpu_offload()
                if config.vae_offload == "cpu":
                    pipe.vae.enable_tiling()
            else:
                pipe.to(device)
        except Exception as exc:
            if type(exc).__name__ == "OutOfMemoryError":
                raise MemoryError from exc
            raise
        return pipe


def _pil_from_array(array: Any) -> Any:
    return importlib.import_module("PIL.Image").fromarray(array)


def _array_from_image(image: Any) -> Any:
    return np.asarray(image)


def _generator(seed: int | None) -> Any:
    if seed is None:
        return None
    return importlib.import_module("torch").Generator("cpu").manual_seed(seed)


def _resize_nearest(image: Any, height: int, width: int) -> Any:
    rows = (np.arange(height) * image.shape[0] // height).astype(np.intp)
    cols = (np.arange(width) * image.shape[1] // width).astype(np.intp)
    return image[rows][:, cols]


_POLICY = ("MANIFEST_EXECUTION_INELIGIBLE", "FALLBACK_REJECTED", "INVALID_DEVICE")
_HASH_POLICY = ("HASH_UNVERIFIED", "HASH_MISMATCH", "CHECKPOINT_CHANGED")


def reason_from_diagnostics(diagnostics: tuple[str, ...]) -> str:
    """Map ModelManager diagnostics to a typed reason_code (fail-closed)."""
    if any(code in diagnostics for code in (*_POLICY, *_HASH_POLICY)):
        return "POLICY_DENIED"
    if any(code.endswith("_OUT_OF_MEMORY") for code in diagnostics):
        return "RESOURCE_EXHAUSTED"
    if any(code.endswith("_LOAD_FAILED") for code in diagnostics):
        return "MODEL_LOAD_FAILED"
    return "DEPENDENCY_UNAVAILABLE"


class QwenImageEditBackend:
    """AIBackend adapter for image.edit.v1 over RASTER patches."""

    backend_id = BACKEND_ID

    def __init__(
        self,
        manager: ModelManager[Any],
        *,
        model_id: str = DEFAULT_MODEL_ID,
        config: QwenMemoryConfig | None = None,
        to_image: Callable[[Any], Any] = _pil_from_array,
        from_image: Callable[[Any], Any] = _array_from_image,
    ) -> None:
        self._manager = manager
        self._model_id = model_id
        self.config = config or QwenMemoryConfig()
        self._to_image = to_image
        self._from_image = from_image
        self._inference_lock = Lock()

    @staticmethod
    def _fail(request: BackendRequest, reason: str, **payload: Any) -> BackendResponse:
        return BackendResponse(request.method, request.request_id, "FAILED", payload, reason)

    @staticmethod
    def _ok(request: BackendRequest, payload: Mapping[str, Any]) -> BackendResponse:
        return BackendResponse(request.method, request.request_id, "OK", payload)

    def supports(self, request: BackendRequest) -> BackendResponse:
        payload = request.payload
        modalities = tuple(payload.get("modalities", ()))
        supported = payload.get("operation") == OPERATION and set(modalities) == {MODALITY}
        return self._ok(
            request,
            {
                "supported": supported,
                "backend_id": BACKEND_ID,
                "reason_codes": [] if supported else ["UNSUPPORTED"],
                "matched_capabilities": [OPERATION] if supported else [],
            },
        )

    def estimate(self, request: BackendRequest) -> BackendResponse:
        """Per-variant latency/VRAM without loading the model (ESTIMATIVA, not measured)."""
        vram = {item.layer: item.vram_gb for item in VRAM_ESTIMATES}
        steps = self.config.num_inference_steps
        estimates = [
            {
                "variant": variant,
                "vram_gb": vram[_VRAM_LAYER[variant]],
                "latency_ms": int(steps * _STEP_SECONDS[variant] * 1000),
                "loadable": variant in LOADABLE_VARIANTS,
                "evidence": "ESTIMATIVA",
            }
            for variant in VARIANTS
        ]
        return self._ok(
            request,
            {
                "backend_id": BACKEND_ID,
                "selected_variant": self.config.variant,
                "estimates": estimates,
            },
        )

    def _inputs(
        self, payload: Mapping[str, Any]
    ) -> tuple[Any, Any, str, str] | BackendResponse | str:
        """Return (patch, mask, prompt, negative) or the failing reason_code."""
        patch, mask = payload.get("patch"), payload.get("mask")
        if patch is None or mask is None:
            return VISUAL_CONTEXT_REQUIRED
        if not isinstance(patch, np.ndarray) or not isinstance(mask, np.ndarray):
            return "INVALID_REQUEST"
        if patch.ndim != 3 or patch.shape[2] != 3 or patch.dtype != np.uint8 or patch.size == 0:
            return "INVALID_REQUEST"
        if mask.ndim != 2 or mask.shape != patch.shape[:2]:
            return "INVALID_REQUEST"
        prompts = (payload.get("prompt_bundle") or {}).get("prompts") or {}
        prompt = prompts.get("internal_prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            return "INVALID_REQUEST"
        negative = prompts.get("negative_prompt")
        return patch, mask.astype(bool), prompt, negative if isinstance(negative, str) else ""

    def execute(self, request: BackendRequest) -> BackendResponse:
        if not (request.idempotency_key or "").strip():
            return self._fail(request, "INVALID_REQUEST")
        parsed = self._inputs(request.payload)
        if isinstance(parsed, str):
            return self._fail(request, parsed)
        patch, mask, prompt, negative = parsed  # type: ignore[misc]
        loaded = self._manager.load(self._model_id, "cuda")
        if loaded.model is None or loaded.device is None:
            return self._fail(
                request,
                reason_from_diagnostics(loaded.diagnostics),
                diagnostics=list(loaded.diagnostics),
            )
        started = perf_counter()
        try:
            with self._inference_lock:
                kwargs: dict[str, Any] = {
                    "image": [self._to_image(patch)],
                    "prompt": prompt,
                    "negative_prompt": negative or " ",
                    "num_inference_steps": self.config.num_inference_steps,
                    "true_cfg_scale": self.config.true_cfg_scale,
                }
                generator = _generator(self.config.seed)
                if generator is not None:
                    kwargs["generator"] = generator
                result = loaded.model(**kwargs)
        except MemoryError:
            return self._fail(request, "RESOURCE_EXHAUSTED")
        except Exception as exc:  # never leak message/stack: only the typed reason
            reason = (
                "RESOURCE_EXHAUSTED"
                if type(exc).__name__ == "OutOfMemoryError"
                else "INFERENCE_FAILED"
            )
            return self._fail(request, reason)
        latency_ms = int((perf_counter() - started) * 1000)
        try:
            edited = self._from_image(result.images[0])
        except Exception:
            return self._fail(request, "OUTPUT_INVALID")
        composed = self._compose(patch, mask, edited)
        if composed is None:
            return self._fail(request, "OUTPUT_INVALID")
        registration = self._manager.config(self._model_id).registration
        revision = registration.revision if registration else "UNKNOWN"
        return self._ok(
            request,
            {
                "image": composed,
                "mask": mask.copy(),
                "overlay": {
                    "mode": "REVERSIBLE_OVERLAY",
                    "base_sha256": sha256(patch.tobytes()).hexdigest(),
                },
                "dimensions": {"height": patch.shape[0], "width": patch.shape[1]},
                "backend_id": BACKEND_ID,
                "model_version": f"{SELECTED_VERSION}@{revision}",
                "variant": self.config.variant,
                "device": loaded.device,
                "latency_ms": latency_ms,
            },
        )

    @staticmethod
    def _compose(patch: Any, mask: Any, edited: Any) -> Any | None:
        """out = where(mask, edited, base); edited is resized to the patch, base untouched."""
        if not isinstance(edited, np.ndarray) or edited.ndim != 3 or edited.size == 0:
            return None
        if edited.shape[2] not in (3, 4) or edited.dtype != np.uint8:
            return None
        edited = edited[:, :, :3]
        if edited.shape != patch.shape:
            edited = _resize_nearest(edited, patch.shape[0], patch.shape[1])
        out = np.where(mask[..., None], edited, patch)
        return out if out.shape == patch.shape else None

    def validate(self, request: BackendRequest) -> BackendResponse:
        payload = request.payload
        image: Any = payload.get("image")
        patch: Any = payload.get("patch")
        mask: Any = payload.get("mask")
        if not all(isinstance(item, np.ndarray) for item in (image, patch, mask)):
            return self._fail(request, VISUAL_CONTEXT_REQUIRED)
        outside = ~mask.astype(bool)
        if image.shape != patch.shape or mask.shape != patch.shape[:2] or image.dtype != np.uint8:
            return self._fail(request, "OUTPUT_INVALID")
        if not np.array_equal(image[outside], patch[outside]):
            return self._fail(request, "OUTPUT_INVALID")
        return self._ok(request, {"valid": True, "backend_id": BACKEND_ID})

    def publish(self, request: BackendRequest) -> BackendResponse:
        if not (request.idempotency_key or "").strip():
            return self._fail(request, "INVALID_REQUEST")
        payload = request.payload
        image = payload.get("image")
        version, backend_id = payload.get("model_version"), payload.get("backend_id")
        if not isinstance(image, np.ndarray) or image.size == 0:
            return self._fail(request, "OUTPUT_INVALID")
        if not (
            isinstance(version, str)
            and version.strip()
            and isinstance(backend_id, str)
            and backend_id.strip()
        ):
            return self._fail(request, "INVALID_REQUEST")
        return self._ok(
            request,
            {"published": True, "image": image, "model_version": version, "backend_id": backend_id},
        )
