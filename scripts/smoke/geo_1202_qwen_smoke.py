"""GEO-1202 real-hardware smoke for QwenImageEditBackend (Windows / PowerShell).

Run manually on the target PC (RTX 4060 Laptop, 8 GB VRAM); never in CI or the sandbox:

    $env:PYTHONPATH = "."
    uv run python scripts/smoke/geo_1202_qwen_smoke.py --checkpoint D:\\models\\qwen-edit.zip

The checkpoint is ONE archive (zip/tar) of the diffusers pipeline directory of
Qwen/Qwen-Image-Edit-2511. A LOCAL manifest (git-ignored output folder) with
execution_eligible=true is generated from the file's own SHA-256 so that the real
ModelManager path (verify -> load) is used. The printed SHA-256 is what the owner pins in
the public manifest AFTER reviewing the result; this script pins nothing and uses no mock.
"""

import argparse
import importlib
import json
import os
import sys
from hashlib import file_digest
from pathlib import Path
from shutil import copyfile
from time import perf_counter
from typing import Any

import numpy as np

from contexts.ai.adapters.geo_1202_qwen_image_edit_backend import (
    DEFAULT_MODEL_ID,
    QwenImageEditBackend,
    QwenImageEditLoader,
    QwenMemoryConfig,
)
from contexts.ai.adapters.model_manifest import validate_model_manifest_record
from contexts.ai.application.geo_1007_model_manager import ModelManager
from contexts.ai.domain.ai_backend import BackendRequest

REPO = Path(__file__).resolve().parents[2]
TENANT = "dev-local"
EXAMPLE = REPO / "contexts/ai/contracts-public/examples/valid/model-manifest.json"


def peak_ram_mb() -> float:
    try:
        psutil: Any = importlib.import_module("psutil")
        return float(psutil.Process().memory_info().rss) / 2**20
    except ImportError:
        pass
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        class Counters(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + [
                (name, ctypes.c_size_t)
                for name in (
                    "PeakWorkingSetSize",
                    "WorkingSetSize",
                    "QuotaPeakPagedPoolUsage",
                    "QuotaPagedPoolUsage",
                    "QuotaPeakNonPagedPoolUsage",
                    "QuotaNonPagedPoolUsage",
                    "PagefileUsage",
                    "PeakPagefileUsage",
                )
            ]

        counters = Counters()
        counters.cb = ctypes.sizeof(counters)
        process = ctypes.windll.kernel32.GetCurrentProcess()  # type: ignore[attr-defined]
        ctypes.windll.psapi.GetProcessMemoryInfo(  # type: ignore[attr-defined]
            process, ctypes.byref(counters), counters.cb
        )
        return float(counters.PeakWorkingSetSize) / 2**20
    import resource

    return float(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) / 1024


def local_manifest(checkpoint: Path) -> dict[str, Any]:
    with checkpoint.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    manifest: dict[str, Any] = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    manifest.update(
        model_id=DEFAULT_MODEL_ID,
        provider="Qwen",
        revision="LOCAL_SMOKE",
        license="Apache-2.0",
        checkpoint_hash=digest,
        checkpoint_hash_attestation="VERIFIED",
        capability_maturity="CANARY",
        execution_eligible=True,
    )
    manifest["benchmark"].update(status="PROJECT_VERIFIED", promotion_eligible=True)
    manifest["upstream_model"]["repository"] = "https://huggingface.co/Qwen/Qwen-Image-Edit-2511"
    manifest["runtime_engine"].update(name="diffusers", license="Apache-2.0")
    manifest["fallback_policy"]["on_unavailable"] = "REJECT"
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--workdir", type=Path, default=REPO / ".smoke-output/geo-1202")
    parser.add_argument("--size", type=int, nargs=2, default=(512, 512), metavar=("H", "W"))
    parser.add_argument("--prompt", default="transform the area into a paved yard")
    args = parser.parse_args()

    root = args.workdir / "models"
    folder = root / TENANT / DEFAULT_MODEL_ID
    folder.mkdir(parents=True, exist_ok=True)
    manifest = local_manifest(args.checkpoint)
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    if not (folder / "checkpoint").exists():
        copyfile(args.checkpoint, folder / "checkpoint")

    config = QwenMemoryConfig.from_env(os.environ)
    manager: ModelManager[Any] = ModelManager(
        root, TENANT, validate_model_manifest_record, QwenImageEditLoader(config)
    )
    backend = QwenImageEditBackend(manager, config=config)

    height, width = args.size
    rng = np.random.default_rng(0)
    patch = rng.integers(0, 256, (height, width, 3), dtype=np.uint8)
    mask = np.zeros((height, width), dtype=bool)
    mask[height // 4 : 3 * height // 4, width // 4 : 3 * width // 4] = True
    bundle = {"prompts": {"internal_prompt": args.prompt, "negative_prompt": ""}}
    request = BackendRequest(
        "execute",
        "smoke-1",
        TENANT,
        "geo-1202-smoke",
        {"patch": patch, "mask": mask, "prompt_bundle": bundle},
    )

    torch: Any = None
    try:
        torch = importlib.import_module("torch")
        torch.cuda.reset_peak_memory_stats()
    except Exception:
        torch = None
    started = perf_counter()
    response = backend.execute(request)
    elapsed = perf_counter() - started
    report: dict[str, Any] = {
        "status": response.status,
        "reason_code": response.reason_code,
        "variant": config.variant,
        "sha256_checkpoint": manifest["checkpoint_hash"],
        "latency_s": round(elapsed, 2),
        "peak_vram_mb": (
            round(torch.cuda.max_memory_allocated() / 2**20, 1)
            if torch is not None and torch.cuda.is_available()
            else None
        ),
        "peak_ram_mb": round(peak_ram_mb(), 1),
        "patch_dimensions": [height, width],
    }
    if response.status == "OK":
        image = response.payload["image"]
        report["output_dimensions"] = list(image.shape[:2])
        report["outside_mask_preserved"] = bool(np.array_equal(image[~mask], patch[~mask]))
        report["model_version"] = response.payload["model_version"]
        np.save(args.workdir / "geo_1202_output.npy", image)
    else:
        report["diagnostics"] = response.payload.get("diagnostics", [])
    args.workdir.mkdir(parents=True, exist_ok=True)
    (args.workdir / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if response.status == "OK" else 1


if __name__ == "__main__":
    sys.exit(main())
