"""GEO-1007@0.2 local model management over the immutable manifest v2."""

import json
import os
import re
import stat
from collections.abc import Callable
from dataclasses import dataclass, field
from hashlib import file_digest
from pathlib import Path
from shutil import which
from subprocess import SubprocessError, run
from threading import Lock
from typing import Any, BinaryIO, Literal, Protocol

Device = Literal["cpu", "cuda"]


@dataclass(frozen=True)
class LocalEnvironment:
    cuda: str | None
    gpu: tuple[str, ...]
    gdal: str | None
    proj: str | None

    @property
    def diagnostics(self) -> tuple[str, ...]:
        return tuple(
            f"{name}_UNAVAILABLE"
            for name, available in (
                ("CUDA", self.cuda and self.gpu),
                ("GDAL", self.gdal),
                ("PROJ", self.proj),
            )
            if not available
        )


def _tool_output(name: str, *args: str) -> str:
    program = which(name)
    if program is None:
        return ""
    try:
        result = run(
            [program, *args],
            capture_output=True,
            text=True,
            errors="replace",
            timeout=3,
            check=False,
        )
    except (OSError, SubprocessError):
        return ""
    # PROJ prints its release banner to stderr when invoked without arguments.
    if result.returncode == 0 or name == "proj":
        return result.stdout + result.stderr
    return ""


def _version(output: str, pattern: str) -> str | None:
    match = re.search(pattern, output)
    return match[1] if match else None


def probe_local_environment() -> LocalEnvironment:
    """Report tool versions and GPUs visible to the NVIDIA driver."""
    cuda = _version(_tool_output("nvidia-smi"), r"CUDA Version:\s+([\d.]+)")
    gpu = tuple(
        line for line in _tool_output("nvidia-smi", "-L").splitlines() if line.startswith("GPU ")
    )
    return LocalEnvironment(
        cuda,
        gpu,
        _version(_tool_output("gdalinfo", "--version"), r"GDAL ([\d.]+)"),
        _version(_tool_output("proj"), r"Rel\. ([\d.]+)"),
    )


@dataclass(frozen=True)
class ModelRegistration:
    tenant_id: str
    model_id: str
    schema_version: str
    revision: str
    provider: str
    upstream_repository: str
    runtime_revision: str
    created_at: str
    checkpoint_hash: str | None
    execution_eligible: bool
    allow_alternative: bool


class DeviceUnavailable(RuntimeError):
    """The loader cannot use the selected device."""


class ModelLoader[ModelT](Protocol):
    def __call__(
        self, registration: ModelRegistration, checkpoint: BinaryIO, device: Device, /
    ) -> ModelT:
        """Synchronously consume the verified stream. The manager owns its lifetime."""
        ...


@dataclass(frozen=True)
class ModelStatus:
    registration: ModelRegistration | None
    checkpoint: str
    loaded_devices: tuple[Device, ...]
    diagnostics: tuple[str, ...]

    @property
    def degraded(self) -> bool:
        return bool(self.diagnostics)


@dataclass(frozen=True)
class ModelConfig:
    registration: ModelRegistration | None
    environment: LocalEnvironment
    device: Device | None
    diagnostics: tuple[str, ...]


@dataclass(frozen=True)
class LoadResult[ModelT]:
    model: ModelT | None
    device: Device | None
    diagnostics: tuple[str, ...]


class _LocalModelError(ValueError):
    pass


type _Fingerprint = tuple[int, int, int, int, int]


def _fingerprint(info: os.stat_result) -> _Fingerprint:
    if not stat.S_ISREG(info.st_mode):
        raise _LocalModelError("ARTIFACT_NOT_REGULAR")
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _path_component(value: str) -> bool:
    return bool(value and value not in {".", ".."} and not any(c in value for c in "/\\\0"))


@dataclass
class _CheckpointState[ModelT]:
    registration: ModelRegistration
    fingerprint: _Fingerprint
    verdict: str = "UNCHECKED"
    loaded: dict[Device, LoadResult[ModelT]] = field(default_factory=dict)
    diagnostics: tuple[str, ...] = ()


class ModelManager[ModelT]:
    """Read-only use cases bound to one caller-provided tenant scope.

    The local layout is root / tenant_id / model_id / {manifest.json, checkpoint}.
    The caller supplies the existing contract validator and the future load port.
    """

    def __init__(
        self,
        root: Path,
        tenant_id: str,
        validate_manifest: Callable[[dict[str, Any]], None],
        loader: ModelLoader[ModelT],
        environment: Callable[[], LocalEnvironment] = probe_local_environment,
    ) -> None:
        if not _path_component(tenant_id):
            raise ValueError("INVALID_TENANT_ID")
        self._root = root.resolve()
        self._tenant_id = tenant_id
        self._validate_manifest = validate_manifest
        self._loader = loader
        self._environment = environment
        self._lock = Lock()
        self._states: dict[str, _CheckpointState[ModelT]] = {}

    def _path(self, model_id: str, filename: str) -> Path:
        if not _path_component(model_id):
            raise _LocalModelError("INVALID_MODEL_ID")
        path = self._root / self._tenant_id / model_id / filename
        if path.resolve() != path:
            raise _LocalModelError("ARTIFACT_PATH_ALIAS")
        return path

    def _registration(self, model_id: str) -> ModelRegistration:
        path = self._path(model_id, "manifest.json")
        try:
            _fingerprint(path.stat())
            record = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(record, dict) and "schema_version" in record:
                record = {
                    "manifest": record,
                    "pinning": {
                        "moving_tags_forbidden": True,
                        "mutable_after_publication": False,
                        "unverified_hash_blocks_execution": True,
                    },
                }
            self._validate_manifest(record)
        except FileNotFoundError as exc:
            raise _LocalModelError("MANIFEST_ABSENT") from exc
        except Exception as exc:
            # The contract validator can raise schema-specific validation errors.
            raise _LocalModelError("MANIFEST_INVALID") from exc
        manifest = record["manifest"]
        if manifest["model_id"] != model_id:
            raise _LocalModelError("MANIFEST_MODEL_ID_MISMATCH")
        if not all(manifest[key].strip() for key in ("provider", "revision", "license")):
            raise _LocalModelError("MANIFEST_PROVENANCE_INCOMPLETE")
        return ModelRegistration(
            tenant_id=self._tenant_id,
            model_id=model_id,
            schema_version=manifest["schema_version"],
            revision=manifest["revision"],
            provider=manifest["provider"],
            upstream_repository=manifest["upstream_model"]["repository"],
            runtime_revision=manifest["runtime_engine"]["revision"],
            created_at=manifest["created_at"],
            checkpoint_hash=manifest["checkpoint_hash"],
            execution_eligible=manifest["execution_eligible"],
            allow_alternative=manifest["fallback_policy"]["on_unavailable"]
            == "EXPLICIT_ALTERNATIVE",
        )

    def _checkpoint(self, model_id: str) -> tuple[Path, _Fingerprint]:
        try:
            path = self._path(model_id, "checkpoint")
            return path, _fingerprint(path.stat())
        except FileNotFoundError as exc:
            raise _LocalModelError("CHECKPOINT_ABSENT") from exc
        except OSError as exc:
            raise _LocalModelError("CHECKPOINT_UNREADABLE") from exc

    def _state(
        self, registration: ModelRegistration, fingerprint: _Fingerprint
    ) -> _CheckpointState[ModelT]:
        state = self._states.get(registration.model_id)
        if state is None or (state.registration, state.fingerprint) != (registration, fingerprint):
            state = _CheckpointState(registration, fingerprint)
            self._states[registration.model_id] = state
        return state

    def _verify(self, state: _CheckpointState[ModelT], stream: BinaryIO) -> None:
        if _fingerprint(os.fstat(stream.fileno())) != state.fingerprint:
            raise _LocalModelError("CHECKPOINT_CHANGED")
        expected = state.registration.checkpoint_hash
        if expected is None:
            state.verdict = "HASH_UNVERIFIED"
            return
        actual = file_digest(stream, "sha256").hexdigest()  # type: ignore[arg-type]
        if _fingerprint(os.fstat(stream.fileno())) != state.fingerprint:
            raise _LocalModelError("CHECKPOINT_CHANGED")
        state.verdict = "HASH_OK" if actual == expected else "HASH_MISMATCH"
        if state.verdict != "HASH_OK":
            state.loaded.clear()
            state.diagnostics = ()
        stream.seek(0)

    def _status(self, model_id: str, environment: LocalEnvironment, *, verify: bool) -> ModelStatus:
        registration = None
        try:
            registration = self._registration(model_id)
            path, fingerprint = self._checkpoint(model_id)
            state = self._state(registration, fingerprint)
            if verify:
                with path.open("rb") as stream:
                    self._verify(state, stream)
        except (ValueError, OSError, RuntimeError) as exc:
            self._states.pop(model_id, None)
            reason = str(exc) if isinstance(exc, _LocalModelError) else "LOCAL_ARTIFACT_UNREADABLE"
            return ModelStatus(registration, reason, (), (*environment.diagnostics, reason))

        devices = {result.device for result in state.loaded.values() if result.device is not None}
        diagnostics = tuple(dict.fromkeys((*environment.diagnostics, *state.diagnostics)))
        if state.verdict in {"HASH_MISMATCH", "HASH_UNVERIFIED"}:
            diagnostics = (*diagnostics, state.verdict)
        if not registration.execution_eligible:
            diagnostics = (*diagnostics, "MANIFEST_EXECUTION_INELIGIBLE")
        return ModelStatus(registration, state.verdict, tuple(sorted(devices)), diagnostics)

    def status(self, model_id: str) -> ModelStatus:
        """Inspect registration, checkpoint and cache without hashing or loading."""
        environment = self._environment()
        with self._lock:
            return self._status(model_id, environment, verify=False)

    def validate(self, model_id: str) -> ModelStatus:
        """Recompute the local checkpoint digest without invoking the loader."""
        environment = self._environment()
        with self._lock:
            return self._status(model_id, environment, verify=True)

    def config(self, model_id: str, requested: Device = "cuda") -> ModelConfig:
        """Resolve device selection against the manifest policy and local diagnostics."""
        environment = self._environment()
        diagnostics = environment.diagnostics
        try:
            registration = self._registration(model_id)
        except (ValueError, OSError, RuntimeError) as exc:
            reason = str(exc) if isinstance(exc, _LocalModelError) else "MANIFEST_INVALID"
            return ModelConfig(None, environment, None, (*diagnostics, reason))
        if not registration.execution_eligible:
            return ModelConfig(
                registration, environment, None, (*diagnostics, "MANIFEST_EXECUTION_INELIGIBLE")
            )
        if requested not in ("cpu", "cuda"):
            return ModelConfig(registration, environment, None, (*diagnostics, "INVALID_DEVICE"))
        if requested == "cpu" or (environment.cuda and environment.gpu):
            return ModelConfig(registration, environment, requested, diagnostics)
        if registration.allow_alternative:
            return ModelConfig(registration, environment, "cpu", (*diagnostics, "CPU_FALLBACK"))
        return ModelConfig(registration, environment, None, (*diagnostics, "FALLBACK_REJECTED"))

    def load(self, model_id: str, requested: Device = "cuda") -> LoadResult[ModelT]:
        """Verify at first use and cache successful loads within this tenant."""
        config = self.config(model_id, requested)
        registration, device = config.registration, config.device
        diagnostics = config.diagnostics
        if registration is None or device is None:
            return LoadResult(None, None, diagnostics)

        with self._lock:
            try:
                path, fingerprint = self._checkpoint(model_id)
                state = self._state(registration, fingerprint)
                cached = state.loaded.get(device)
                if cached:
                    return LoadResult(
                        cached.model, cached.device, (*diagnostics, *cached.diagnostics)
                    )
                with path.open("rb") as stream:
                    self._verify(state, stream)
                    if state.verdict != "HASH_OK":
                        return LoadResult(None, None, (*diagnostics, state.verdict))
                    result = self._load_verified(registration, stream, device)
                    if _fingerprint(os.fstat(stream.fileno())) != state.fingerprint:
                        raise _LocalModelError("CHECKPOINT_CHANGED")
            except (OSError, ValueError, RuntimeError) as exc:
                self._states.pop(model_id, None)
                reason = str(exc) if isinstance(exc, _LocalModelError) else "CHECKPOINT_UNREADABLE"
                return LoadResult(None, None, (*diagnostics, reason))

            state.diagnostics = (*diagnostics, *result.diagnostics)
            if result.device is not None:
                state.loaded[device] = result
            return LoadResult(result.model, result.device, state.diagnostics)

    def _load_verified(
        self, registration: ModelRegistration, stream: BinaryIO, device: Device
    ) -> LoadResult[ModelT]:
        candidates: tuple[Device, ...] = (device,)
        if device == "cuda" and registration.allow_alternative:
            candidates = ("cuda", "cpu")
        diagnostics: tuple[str, ...] = ()
        for candidate in candidates:
            if candidate != device:
                stream.seek(0)
                diagnostics = (*diagnostics, "CPU_FALLBACK")
            try:
                model = self._loader(registration, stream, candidate)
            except MemoryError:
                diagnostics = (*diagnostics, f"{candidate.upper()}_OUT_OF_MEMORY")
            except DeviceUnavailable:
                diagnostics = (*diagnostics, f"{candidate.upper()}_DEVICE_UNAVAILABLE")
            except Exception:
                return LoadResult(None, None, (*diagnostics, f"{candidate.upper()}_LOAD_FAILED"))
            else:
                return LoadResult(model, candidate, diagnostics)
        return LoadResult(None, None, diagnostics)
