"""AC-GEO-1007-FR-01 application conformance with a fake load port."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter_ns
from typing import Any, BinaryIO

import pytest

from contexts.ai.adapters.model_manifest import validate_model_manifest_record
from contexts.ai.application.geo_1007_model_manager import (
    Device,
    DeviceUnavailable,
    LocalEnvironment,
    ModelManager,
    ModelRegistration,
    probe_local_environment,
)

pytestmark = pytest.mark.ai_conformance
FIXTURE = (
    Path(__file__).resolve().parents[2] / "contracts-public/examples/valid/model-manifest.json"
)
MODEL_ID = "model_kimi_k3_c_117e9d29"
PAYLOAD = b"GEO-1007 synthetic checkpoint\n"
CPU_ONLY = LocalEnvironment(None, (), None, None)
WITH_CUDA = LocalEnvironment("12.8", ("synthetic GPU",), "3.10", "9.5")


class FakeLoader:
    def __init__(self, errors: dict[Device, Exception] | None = None) -> None:
        self.calls: list[tuple[str, Device, bytes]] = []
        self.errors = errors or {}

    def __call__(
        self, registration: ModelRegistration, stream: BinaryIO, device: Device, /
    ) -> bytes:
        content = stream.read()
        self.calls.append((registration.tenant_id, device, content))
        if device in self.errors:
            raise self.errors[device]
        return content


def install(
    root: Path,
    tenant: str = "tenant-a",
    payload: bytes = PAYLOAD,
    *,
    eligible: bool = True,
    alternative: bool = True,
) -> tuple[Path, dict[str, Any]]:
    folder = root / tenant / MODEL_ID
    folder.mkdir(parents=True)
    manifest = json.loads(FIXTURE.read_text(encoding="utf-8"))
    if eligible:
        manifest.update(
            checkpoint_hash=sha256(payload).hexdigest(),
            checkpoint_hash_attestation="VERIFIED",
            capability_maturity="CANARY",
            execution_eligible=True,
        )
        manifest["benchmark"].update(status="PROJECT_VERIFIED", promotion_eligible=True)
    if alternative:
        manifest["fallback_policy"]["on_unavailable"] = "EXPLICIT_ALTERNATIVE"
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (folder / "checkpoint").write_bytes(payload)
    return folder, manifest


def manager(
    root: Path,
    loader: FakeLoader,
    environment: LocalEnvironment = CPU_ONLY,
    tenant: str = "tenant-a",
) -> ModelManager[bytes]:
    return ModelManager(root, tenant, validate_model_manifest_record, loader, lambda: environment)


def test_status_config_validate_and_first_use(tmp_path: Path) -> None:
    folder, manifest = install(tmp_path)
    loader = FakeLoader()
    models = manager(tmp_path, loader)

    start = perf_counter_ns()
    status = models.status(MODEL_ID)
    config = models.config(MODEL_ID)
    inspect_ns = perf_counter_ns() - start
    assert status.checkpoint == "UNCHECKED"
    assert status.loaded_devices == ()
    assert status.registration == config.registration
    assert config.device == "cpu"
    assert config.diagnostics == (
        "CUDA_UNAVAILABLE",
        "GDAL_UNAVAILABLE",
        "PROJ_UNAVAILABLE",
        "CPU_FALLBACK",
    )
    registration = config.registration
    assert registration is not None
    assert registration.tenant_id == "tenant-a"
    assert registration.schema_version == manifest["schema_version"]
    assert registration.revision == manifest["revision"]
    assert registration.provider == manifest["provider"]
    assert registration.upstream_repository == manifest["upstream_model"]["repository"]
    assert registration.created_at == manifest["created_at"]
    assert registration.checkpoint_hash == sha256(PAYLOAD).hexdigest()
    assert loader.calls == []
    assert models.validate(MODEL_ID).checkpoint == "HASH_OK"
    assert loader.calls == []

    start = perf_counter_ns()
    result = models.load(MODEL_ID)
    first_use_ns = perf_counter_ns() - start
    assert (result.device, result.model, result.diagnostics) == ("cpu", PAYLOAD, config.diagnostics)
    start = perf_counter_ns()
    assert models.load(MODEL_ID) == result
    cached_use_ns = perf_counter_ns() - start
    assert models.status(MODEL_ID).loaded_devices == ("cpu",)
    assert models.validate(MODEL_ID).checkpoint == "HASH_OK"
    assert loader.calls == [("tenant-a", "cpu", PAYLOAD)]

    (folder / "checkpoint").write_bytes(b"corruption")
    assert models.status(MODEL_ID).loaded_devices == ()
    assert models.validate(MODEL_ID).checkpoint == "HASH_MISMATCH"
    assert models.load(MODEL_ID).diagnostics[-1] == "HASH_MISMATCH"
    assert len(loader.calls) == 1
    # Timing is observational. Call counts establish laziness without a clock threshold.
    print(
        f"GEO-1007 fake port latency ns: status+config={inspect_ns} "
        f"first_use={first_use_ns} cached_use={cached_use_ns} "
        f"first_minus_cached={first_use_ns - cached_use_ns}"
    )


@pytest.mark.parametrize(
    ("model_id", "diagnostic"),
    [("../tenant-b", "INVALID_MODEL_ID"), ("model_missing_0001", "MANIFEST_ABSENT")],
)
def test_invalid_or_unregistered_model(tmp_path: Path, model_id: str, diagnostic: str) -> None:
    loader = FakeLoader()
    models = manager(tmp_path, loader)
    assert models.status(model_id).checkpoint == diagnostic
    assert models.config(model_id).device is None
    assert models.validate(model_id).registration is None
    assert models.load(model_id).diagnostics[-1] == diagnostic
    assert loader.calls == []


def test_absent_checkpoint_and_invalid_manifest(tmp_path: Path) -> None:
    folder, manifest = install(tmp_path)
    (folder / "checkpoint").unlink()
    loader = FakeLoader()
    models = manager(tmp_path, loader)
    assert models.validate(MODEL_ID).checkpoint == "CHECKPOINT_ABSENT"
    assert models.load(MODEL_ID).diagnostics[-1] == "CHECKPOINT_ABSENT"
    manifest["model_id"] = "model_other_0001"
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    assert models.status(MODEL_ID).checkpoint == "MANIFEST_MODEL_ID_MISMATCH"
    (folder / "manifest.json").write_text("{}", encoding="utf-8")
    assert models.config(MODEL_ID).diagnostics[-1] == "MANIFEST_INVALID"
    assert loader.calls == []


def test_bound_unverified_manifest_cannot_load(tmp_path: Path) -> None:
    folder, manifest = install(tmp_path, eligible=False, alternative=False)
    record = {
        "manifest": manifest,
        "pinning": {
            "moving_tags_forbidden": True,
            "mutable_after_publication": False,
            "unverified_hash_blocks_execution": True,
        },
    }
    (folder / "manifest.json").write_text(json.dumps(record), encoding="utf-8")
    loader = FakeLoader()
    models = manager(tmp_path, loader)
    assert models.validate(MODEL_ID).checkpoint == "HASH_UNVERIFIED"
    assert models.config(MODEL_ID, "cpu").device is None
    assert models.load(MODEL_ID, "cpu").diagnostics[-1] == "MANIFEST_EXECUTION_INELIGIBLE"
    assert loader.calls == []


@pytest.mark.parametrize("error", [MemoryError(), DeviceUnavailable()])
def test_cuda_failure_falls_back_once_to_cpu(tmp_path: Path, error: Exception) -> None:
    install(tmp_path)
    loader = FakeLoader({"cuda": error})
    models = manager(tmp_path, loader, WITH_CUDA)
    assert models.config(MODEL_ID).device == "cuda"
    result = models.load(MODEL_ID)
    assert (result.device, result.model) == ("cpu", PAYLOAD)
    failure = "CUDA_OUT_OF_MEMORY" if isinstance(error, MemoryError) else "CUDA_DEVICE_UNAVAILABLE"
    assert result.diagnostics == (failure, "CPU_FALLBACK")
    assert models.status(MODEL_ID).diagnostics == result.diagnostics
    assert models.load(MODEL_ID) == result
    assert loader.calls == [("tenant-a", "cuda", PAYLOAD), ("tenant-a", "cpu", PAYLOAD)]


def test_unavailable_cuda_and_oom_respect_reject_policy(tmp_path: Path) -> None:
    install(tmp_path, alternative=False)
    loader = FakeLoader({"cuda": MemoryError()})
    assert manager(tmp_path, loader).load(MODEL_ID).diagnostics[-1] == "FALLBACK_REJECTED"
    models = manager(tmp_path, loader, WITH_CUDA)
    result = models.load(MODEL_ID)
    assert (result.model, result.device, result.diagnostics) == (
        None,
        None,
        ("CUDA_OUT_OF_MEMORY",),
    )
    assert models.status(MODEL_ID).diagnostics == ("CUDA_OUT_OF_MEMORY",)
    assert loader.calls == [("tenant-a", "cuda", PAYLOAD)]


def test_cpu_oom_is_degraded_without_partial_load(tmp_path: Path) -> None:
    install(tmp_path)
    loader = FakeLoader({"cuda": MemoryError(), "cpu": MemoryError()})
    models = manager(tmp_path, loader, WITH_CUDA)
    result = models.load(MODEL_ID)
    assert (result.model, result.device) == (None, None)
    assert result.diagnostics == ("CUDA_OUT_OF_MEMORY", "CPU_FALLBACK", "CPU_OUT_OF_MEMORY")
    status = models.status(MODEL_ID)
    assert status.loaded_devices == ()
    assert status.degraded
    assert status.diagnostics == result.diagnostics


def test_tenant_artifacts_and_cache_are_isolated(tmp_path: Path) -> None:
    install(tmp_path)
    folder_b, _ = install(tmp_path, "tenant-b", b"second tenant")
    loader = FakeLoader()
    first = manager(tmp_path, loader)
    second = manager(tmp_path, loader, tenant="tenant-b")

    with ThreadPoolExecutor(max_workers=2) as executor:
        loads = executor.map(first.load, (MODEL_ID, MODEL_ID))
        assert [load.model for load in loads] == [PAYLOAD, PAYLOAD]
    assert second.status(MODEL_ID).loaded_devices == ()
    assert second.load(MODEL_ID).model == b"second tenant"
    assert loader.calls == [("tenant-a", "cpu", PAYLOAD), ("tenant-b", "cpu", b"second tenant")]

    (folder_b / "checkpoint").unlink()
    (folder_b / "checkpoint").symlink_to(tmp_path / "tenant-a" / MODEL_ID / "checkpoint")
    assert second.load(MODEL_ID).diagnostics[-1] == "ARTIFACT_PATH_ALIAS"
    assert first.validate(MODEL_ID).checkpoint == "HASH_OK"
    assert len(loader.calls) == 2


def test_local_probe_reports_absent_tools(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PATH", "")
    assert probe_local_environment() == CPU_ONLY
