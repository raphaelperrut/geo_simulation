"""Experimental text-only implementation of the AIBackend port."""

import json
import math
import os
import signal
import subprocess
from collections.abc import Mapping
from contextlib import suppress
from dataclasses import asdict, dataclass, replace
from hashlib import sha256
from pathlib import Path
from selectors import EVENT_READ, DefaultSelector
from tempfile import TemporaryDirectory
from time import monotonic
from typing import Any, Protocol

from contexts.ai.domain.ai_backend import (
    METHODS,
    REASON_CODES,
    VISUAL_CONTEXT_REQUIRED,
    AIBackendDescriptor,
    BackendIntegrity,
    BackendRequest,
    BackendResponse,
    MethodBinding,
)
from contexts.ai.domain.planner_result import (
    PlannerResult,
    PlannerResultInvalid,
    decode_planner_json,
    planner_result_schema,
)

BACKEND_ID = "AnalysisBackend"
# TODO(GEO-1003): reconcile the capability example's concrete backend ID with
# the catalog role when binding admission. Keep the concrete ID in provenance.
PLANNER_BACKEND_ID = "backend_kimi_k3_c"
CAPABILITY_MANIFEST_ID = "cap_kimi_k3_planner_v1"
MODEL_MANIFEST_ID = "model_kimi_k3_c_117e9d29"
OPERATIONS = (
    "edit.intent.interpret.v1",
    "edit.plan.generate.v1",
    "mask.plan.generate.v1",
    "prompt.plan.generate.v1",
)
MODALITIES = ("TEXT", "STRUCTURED_CONTEXT")
_MAX_PROMPT_BYTES = 32 * 1024
_MAX_OUTPUT_BYTES = 256 * 1024
_INPUT_FIELDS = {"operation", "request", "selection", "structured_context"}


@dataclass(frozen=True)
class KimiPlannerDescriptor(AIBackendDescriptor):
    capability_manifest_id: str = CAPABILITY_MANIFEST_ID
    model_manifest_id: str = MODEL_MANIFEST_ID
    production_status: str = "EXPERIMENTAL"


def _descriptor() -> KimiPlannerDescriptor:
    bindings = tuple(
        MethodBinding(method, effects, idempotency, f"{method}_ms")
        for method, (effects, idempotency) in zip(
            METHODS,
            (
                ("NONE", "NATURAL"),
                ("NONE", "NATURAL"),
                ("TEMPORARY_LOCAL_FILES", "OPERATION_FINGERPRINT_AND_ATTEMPT"),
                ("NONE", "NATURAL"),
                ("NONE", "NATURAL"),
            ),
            strict=True,
        )
    )
    descriptor = KimiPlannerDescriptor(
        backend_id=BACKEND_ID,
        adapter_version="0.1.0",
        bindings=bindings,
        supported_operations=OPERATIONS,
        supported_modalities=MODALITIES,
        integrity=BackendIntegrity("", False, None),
    )
    record = asdict(descriptor)
    del record["integrity"]
    digest = sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()
    return replace(descriptor, integrity=BackendIntegrity(digest, False, None))


class KimiRuntimeFailure(Exception):
    """Runtime failure with a public AIBackend reason code."""

    def __init__(self, reason_code: str) -> None:
        super().__init__(reason_code)
        self.reason_code = reason_code


class KimiRuntime(Protocol):
    def run(self, prompt: bytes, timeout_seconds: float) -> bytes: ...


@dataclass(frozen=True)
class LocalKimiRuntime:
    """Pinned k3 CLI, configured by the composition root with local absolute paths."""

    executable: Path
    model_dir: Path
    trunk_dir: Path

    def __post_init__(self) -> None:
        for name in ("executable", "model_dir", "trunk_dir"):
            path = getattr(self, name)
            if not path.is_absolute():
                raise ValueError("Kimi runtime requires absolute configuration paths")
            object.__setattr__(self, name, path.resolve())

    def run(self, prompt: bytes, timeout_seconds: float) -> bytes:
        if not (self.model_dir.is_dir() and self.trunk_dir.is_dir()):
            raise KimiRuntimeFailure("DEPENDENCY_UNAVAILABLE")
        try:
            with TemporaryDirectory() as scratch:
                prompt_file = Path(scratch) / "prompt.txt"
                output_file = Path(scratch) / "result.json"
                prompt_file.touch(mode=0o600)
                prompt_file.write_bytes(prompt)
                args = [
                    str(self.executable),
                    str(self.model_dir),
                    "--trunk",
                    str(self.trunk_dir),
                    "--preset",
                    "ultra",
                    "--tok",
                    str(self.model_dir),
                    "--prompt-file",
                    str(prompt_file),
                    "--gen",
                    "4096",
                    "--incremental",
                    "--out",
                    str(output_file),
                ]
                self._execute(args, scratch, timeout_seconds)
                return self._read_result(output_file)
        except (FileNotFoundError, PermissionError) as exc:
            raise KimiRuntimeFailure("DEPENDENCY_UNAVAILABLE") from exc
        except OSError as exc:
            raise KimiRuntimeFailure("INFERENCE_FAILED") from exc

    @staticmethod
    def _execute(args: list[str], scratch: str, timeout_seconds: float) -> None:
        deadline = monotonic() + timeout_seconds
        with subprocess.Popen(
            args,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=scratch,
            env={"LANG": "C", "TMPDIR": scratch},
            start_new_session=True,
        ) as process:
            assert process.stdout is not None and process.stderr is not None
            try:
                with DefaultSelector() as streams:
                    for stream in (process.stdout, process.stderr):
                        streams.register(stream, EVENT_READ)
                    sizes = dict.fromkeys(streams.get_map(), 0)
                    while streams.get_map():
                        remaining = deadline - monotonic()
                        if remaining <= 0:
                            raise subprocess.TimeoutExpired(args, timeout_seconds)
                        for key, _ in streams.select(remaining):
                            chunk = os.read(key.fd, 8192)
                            sizes[key.fd] += len(chunk)
                            if sizes[key.fd] > _MAX_OUTPUT_BYTES:
                                reason = (
                                    "OUTPUT_INVALID"
                                    if key.fileobj is process.stdout
                                    else "RESOURCE_EXHAUSTED"
                                )
                                raise KimiRuntimeFailure(reason)
                            if not chunk:
                                streams.unregister(key.fileobj)
                if process.wait(timeout=max(0, deadline - monotonic())) != 0:
                    raise KimiRuntimeFailure("INFERENCE_FAILED")
            except subprocess.TimeoutExpired as exc:
                raise KimiRuntimeFailure("TIMED_OUT") from exc
            finally:
                with suppress(ProcessLookupError):
                    os.killpg(process.pid, signal.SIGKILL)
                process.wait()

    @staticmethod
    def _read_result(output_file: Path) -> bytes:
        try:
            with output_file.open("rb") as output:
                raw = output.read(_MAX_OUTPUT_BYTES + 1)
            if len(raw) > _MAX_OUTPUT_BYTES:
                raise PlannerResultInvalid("runtime output exceeds size limit")
            record = decode_planner_json(raw)
            generated = record.get("generated_text") if isinstance(record, dict) else None
            if not isinstance(generated, str):
                raise PlannerResultInvalid("generated text is missing")
            return generated.encode("utf-8")
        except (FileNotFoundError, UnicodeError, PlannerResultInvalid) as exc:
            raise KimiRuntimeFailure("OUTPUT_INVALID") from exc


class KimiK3InCBackend:
    """Produce PlannerResult.v1 from text and structured context."""

    descriptor = _descriptor()
    backend_id = BACKEND_ID

    def __init__(self, runtime: KimiRuntime, *, timeout_seconds: float) -> None:
        if not math.isfinite(timeout_seconds) or timeout_seconds <= 0:
            raise ValueError("planner timeout must be finite and positive")
        self._runtime = runtime
        self._timeout_seconds = timeout_seconds

    @staticmethod
    def _response(
        request: BackendRequest,
        payload: Mapping[str, Any],
        reason: str | None = None,
        *,
        failed: bool = False,
    ) -> BackendResponse:
        return BackendResponse(
            request.method, request.request_id, "FAILED" if failed else "OK", payload, reason
        )

    def _fail(self, request: BackendRequest, reason: str) -> BackendResponse:
        return self._response(request, {}, reason, failed=True)

    def supports(self, request: BackendRequest) -> BackendResponse:
        operation = request.payload.get("operation")
        modalities = request.payload.get("modalities")
        supported = (
            operation in OPERATIONS
            and isinstance(modalities, (list, tuple))
            and "TEXT" in modalities
            and all(modality in MODALITIES for modality in modalities)
        )
        return self._response(
            request,
            {
                "supported": supported,
                "backend_id": self.backend_id,
                "reason_codes": [] if supported else ["UNSUPPORTED"],
                "matched_capabilities": [operation] if supported else [],
            },
        )

    def estimate(self, request: BackendRequest) -> BackendResponse:
        if not self.supports(request).payload["supported"]:
            return self._fail(request, "UNSUPPORTED")
        return self._response(
            request,
            {"backend_id": self.backend_id, "timeout_seconds": self._timeout_seconds},
        )

    def execute(self, request: BackendRequest) -> BackendResponse:
        payload = request.payload
        instruction = payload.get("request")
        if (
            not (request.idempotency_key or "").strip()
            or len(request.request_id) < 8
            or payload.keys() - _INPUT_FIELDS
            or not isinstance(instruction, str)
            or not instruction.strip()
        ):
            return self._fail(request, "INVALID_REQUEST")
        if payload.get("operation") not in OPERATIONS:
            return self._fail(request, "UNSUPPORTED")
        context = payload.get("structured_context")
        selection = payload.get("selection")
        if (context is not None and not isinstance(context, dict)) or (
            selection is not None and not isinstance(selection, dict)
        ):
            return self._fail(request, "INVALID_REQUEST")
        if not context:
            return self._fail(request, VISUAL_CONTEXT_REQUIRED)

        try:
            prompt = (
                "Produce exactly one JSON PlannerResult, without markdown. "
                "Use VISUAL_CONTEXT_REQUIRED if the supplied context cannot resolve the request. "
                f"Schema:\n{planner_result_schema()}\n"
                "Input data:\n"
                + json.dumps(
                    {
                        **payload,
                        "request_id": request.request_id,
                        "planner_backend_id": PLANNER_BACKEND_ID,
                        "model_manifest_id": MODEL_MANIFEST_ID,
                    },
                    ensure_ascii=False,
                    allow_nan=False,
                )
                + "\nPlannerResult:\n"
            ).encode("utf-8")
        except (TypeError, ValueError, RecursionError):
            return self._fail(request, "INVALID_REQUEST")
        if len(prompt) > _MAX_PROMPT_BYTES:
            return self._fail(request, "RESOURCE_EXHAUSTED")

        try:
            raw = self._runtime.run(prompt, self._timeout_seconds)
        except KimiRuntimeFailure as exc:
            code = exc.reason_code
            return self._fail(request, code if code in REASON_CODES else "INFERENCE_FAILED")
        except Exception:
            # The injected runtime is an external boundary. Its errors may contain input.
            return self._fail(request, "INFERENCE_FAILED")
        if not isinstance(raw, bytes) or len(raw) > _MAX_OUTPUT_BYTES:
            return self._fail(request, "OUTPUT_INVALID")
        try:
            result = PlannerResult.parse(raw)
            self._check_provenance(request, result)
        except PlannerResultInvalid:
            return self._fail(request, "OUTPUT_INVALID")
        reason = VISUAL_CONTEXT_REQUIRED if result.status == VISUAL_CONTEXT_REQUIRED else None
        return self._response(request, {"planner_result": result}, reason)

    @staticmethod
    def _check_provenance(request: BackendRequest, result: PlannerResult) -> None:
        expected = {
            "planner_backend_id": PLANNER_BACKEND_ID,
            "model_manifest_id": MODEL_MANIFEST_ID,
            "request_id": request.request_id,
        }
        if any(result.provenance.get(key) != value for key, value in expected.items()):
            raise PlannerResultInvalid("planner provenance does not match the invocation")

    def validate(self, request: BackendRequest) -> BackendResponse:
        result = request.payload.get("planner_result")
        if not isinstance(result, PlannerResult):
            return self._fail(request, "OUTPUT_INVALID")
        try:
            result.validate()
            self._check_provenance(request, result)
        except PlannerResultInvalid:
            return self._fail(request, "OUTPUT_INVALID")
        reason = VISUAL_CONTEXT_REQUIRED if result.status == VISUAL_CONTEXT_REQUIRED else None
        return self._response(request, {"valid": True}, reason)

    def publish(self, request: BackendRequest) -> BackendResponse:
        validation = self.validate(request)
        if validation.status == "FAILED":
            return validation
        return self._response(
            request, {"planner_result": request.payload["planner_result"]}, validation.reason_code
        )
