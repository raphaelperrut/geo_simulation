"""Offline conformance for the experimental text planner and its local runtime port."""

import json
import sys
import time
from dataclasses import FrozenInstanceError, dataclass, replace
from pathlib import Path
from typing import Any

import pytest

from contexts.ai.adapters.kimi_k3_in_c import KimiK3InCBackend, KimiRuntimeFailure, LocalKimiRuntime
from contexts.ai.domain.ai_backend import AIBackend, BackendRequest
from contexts.ai.domain.planner_result import PlannerResult, PlannerResultInvalid

pytestmark = pytest.mark.ai_conformance
_EXAMPLES = Path(__file__).resolve().parents[2] / "contracts-public/examples"
_REQUEST_ID = "req_01KIMI000001"


@dataclass
class FixtureRuntime:
    output: bytes
    prompt: bytes | None = None

    def run(self, prompt: bytes, timeout_seconds: float) -> bytes:
        self.prompt = prompt
        return self.output


def _example(kind: str = "valid") -> bytes:
    return (_EXAMPLES / kind / "planner-result.json").read_bytes()


def _request(method: str = "execute", **fields: Any) -> BackendRequest:
    payload = {
        "operation": "edit.intent.interpret.v1",
        "request": "pedido privado de teste",
        "selection": {"aoi_ref": "aoi_123"},
        "structured_context": {"summary": "solo exposto na área selecionada"},
    }
    payload.update(fields)
    return BackendRequest(method, _REQUEST_ID, "tenant_a", "idem_123", payload)


def _backend(output: bytes) -> KimiK3InCBackend:
    return KimiK3InCBackend(FixtureRuntime(output), timeout_seconds=1)


def test_valid_result_and_read_only_publication() -> None:
    runtime = FixtureRuntime(_example())
    backend: AIBackend = KimiK3InCBackend(runtime, timeout_seconds=1)
    response = backend.execute(_request())
    assert response.status == "OK"
    assert response.reason_code is None
    result = response.payload["planner_result"]
    assert isinstance(result, PlannerResult)
    assert result.schema_version == "1.0.0"
    assert result.status == "READY"
    assert result.intent["targets"]
    assert result.provenance["fallback_used"] is False
    assert result.provenance["planner_backend_id"] == "backend_kimi_k3_c"
    assert result.provenance["model_manifest_id"] == "model_kimi_k3_c_117e9d29"
    assert runtime.prompt and b"aoi_123" in runtime.prompt
    assert "solo exposto na área selecionada".encode() in runtime.prompt
    with pytest.raises(FrozenInstanceError):
        result.status = "REJECTED"  # type: ignore[misc]
    with pytest.raises(TypeError):
        result.intent["targets"] = ()  # type: ignore[index]
    for method in ("validate", "publish"):
        invocation = BackendRequest(method, _REQUEST_ID, "tenant_a", None, response.payload)
        assert getattr(backend, method)(invocation).status == "OK"


def test_descriptor_supports_text_operations_and_estimate() -> None:
    backend = _backend(_example())
    descriptor = backend.descriptor
    assert descriptor.backend_id == "AnalysisBackend"
    assert descriptor.supported_operations == (
        "edit.intent.interpret.v1",
        "edit.plan.generate.v1",
        "mask.plan.generate.v1",
        "prompt.plan.generate.v1",
    )
    assert descriptor.supported_modalities == ("TEXT", "STRUCTURED_CONTEXT")
    assert descriptor.capability_manifest_id == "cap_kimi_k3_planner_v1"
    assert descriptor.model_manifest_id == "model_kimi_k3_c_117e9d29"
    assert descriptor.production_status == "EXPERIMENTAL"
    for operation in descriptor.supported_operations:
        assert backend.supports(
            _request("supports", operation=operation, modalities=["TEXT", "STRUCTURED_CONTEXT"])
        ).payload["supported"]
    assert not backend.supports(_request("supports", modalities=["TEXT", "RASTER"])).payload[
        "supported"
    ]
    assert (
        backend.estimate(_request("estimate", modalities=["TEXT"])).payload["timeout_seconds"] == 1
    )


def test_non_json_output_is_inert_and_redacted(tmp_path: Path) -> None:
    marker = tmp_path / "executed"
    data = f"__import__('pathlib').Path({str(marker)!r}).touch() # pedido privado de teste"
    response = _backend(data.encode()).execute(_request())
    assert response.status == "FAILED"
    assert response.reason_code == "OUTPUT_INVALID"
    assert response.payload == {}
    assert not marker.exists()


def test_invalid_fallback_fixture() -> None:
    response = _backend(_example("invalid")).execute(_request())
    assert response.status == "FAILED"
    assert response.reason_code == "OUTPUT_INVALID"
    assert response.payload == {}


@pytest.mark.parametrize(
    "error",
    [RuntimeError("pedido privado de teste"), KimiRuntimeFailure("private runtime detail")],
)
def test_runtime_errors_are_typed_and_redacted(error: Exception) -> None:
    class FailingRuntime:
        def run(self, prompt: bytes, timeout_seconds: float) -> bytes:
            raise error

    response = KimiK3InCBackend(FailingRuntime(), timeout_seconds=1).execute(_request())
    assert response.status == "FAILED"
    assert response.reason_code == "INFERENCE_FAILED"
    assert response.payload == {}


@pytest.mark.parametrize(
    "case",
    ["extra", "empty_targets", "duplicate", "nonfinite", "invalid_date", "wrong_provenance"],
)
def test_invalid_output_variants(case: str) -> None:
    record = json.loads(_example())
    if case == "extra":
        record["intent"]["unexpected"] = "private"
    elif case == "empty_targets":
        record["intent"]["targets"] = []
    elif case == "nonfinite":
        record["execution_preferences"]["number"] = float("inf")
    elif case == "invalid_date":
        record["provenance"]["generated_at"] = "2026-02-31T12:00:00Z"
    elif case == "wrong_provenance":
        record["provenance"]["planner_backend_id"] = "AnalysisBackend"
    raw = json.dumps(record).encode()
    if case == "duplicate":
        raw = b'{"schema_version":"1.0.0",' + raw[1:]
    response = _backend(raw).execute(_request())
    assert response.status == "FAILED"
    assert response.reason_code == "OUTPUT_INVALID"
    assert response.payload == {}


@pytest.mark.parametrize("status", ["VISUAL_CONTEXT_REQUIRED", "REJECTED"])
def test_non_ready_result_with_empty_targets(status: str) -> None:
    record = json.loads(_example())
    record["status"] = status
    record["intent"]["targets"] = []
    response = _backend(json.dumps(record).encode()).execute(_request())
    assert response.status == "OK"
    assert response.payload["planner_result"].intent["targets"] == ()
    assert response.reason_code == (status if status == "VISUAL_CONTEXT_REQUIRED" else None)


def test_missing_context_and_image_payload_do_not_call_runtime() -> None:
    runtime = FixtureRuntime(_example())
    backend = KimiK3InCBackend(runtime, timeout_seconds=1)
    assert backend.execute(_request(structured_context={})).reason_code == (
        "VISUAL_CONTEXT_REQUIRED"
    )
    assert backend.execute(_request(image=b"pixels")).reason_code == "INVALID_REQUEST"
    assert runtime.prompt is None


@pytest.mark.parametrize("case", ["explicit", "missing_reason", "null_reason", "empty_warnings"])
def test_fallback_rules(case: str) -> None:
    record = json.loads(_example())
    record["provenance"].update(fallback_used=True, fallback_reason="planner unavailable")
    record["warnings"] = ["direct request plan used"]
    if case == "missing_reason":
        del record["provenance"]["fallback_reason"]
    elif case == "null_reason":
        record["provenance"]["fallback_reason"] = None
    elif case == "empty_warnings":
        record["warnings"] = []
    response = _backend(json.dumps(record).encode()).execute(_request())
    if case == "explicit":
        assert response.status == "OK"
        assert response.payload["planner_result"].provenance["fallback_used"] is True
    else:
        assert response.status == "FAILED"
        assert response.reason_code == "OUTPUT_INVALID"
        assert response.payload == {}


def test_dataclass_enforces_ready_and_fallback_invariants() -> None:
    result = PlannerResult.parse(_example())
    with pytest.raises(PlannerResultInvalid):
        replace(result, intent={**result.intent, "targets": []})
    with pytest.raises(PlannerResultInvalid):
        replace(result, provenance={**result.provenance, "fallback_used": True})


def _executable(path: Path, source: str) -> Path:
    path.write_text(f"#!{sys.executable}\n{source}", encoding="utf-8")
    path.chmod(0o700)
    return path


def _assert_child_stopped(pid: int) -> None:
    child_status = Path(f"/proc/{pid}/stat")
    for _ in range(100):
        try:
            if child_status.read_text().rsplit(")", 1)[1].split()[0] == "Z":
                return
        except FileNotFoundError:
            return
        time.sleep(0.01)
    pytest.fail("runtime child survived process group cleanup")


def test_local_runtime_times_out_kills_group_and_discards_partial_output(tmp_path: Path) -> None:
    trace = tmp_path / "processes.json"
    executable = _executable(
        tmp_path / "k3",
        f"""
import json, os, subprocess, sys, time
from pathlib import Path
prompt = Path(sys.argv[sys.argv.index("--prompt-file") + 1])
assert prompt.stat().st_mode & 0o777 == 0o600
assert all("pedido privado de teste" not in value for value in sys.argv)
assert "PATH" not in os.environ
child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
output = Path(sys.argv[sys.argv.index("--out") + 1])
output.write_text(json.dumps({{"generated_text": {_example().decode()!r}}}))
Path({str(trace)!r}).write_text(json.dumps([os.getpid(), child.pid, str(prompt.parent)]))
time.sleep(60)
""",
    )
    runtime = LocalKimiRuntime(executable, tmp_path, tmp_path)
    response = KimiK3InCBackend(runtime, timeout_seconds=1).execute(_request())
    assert response.status == "FAILED"
    assert response.reason_code == "TIMED_OUT"
    assert response.payload == {}
    parent, child, scratch = json.loads(trace.read_text())
    assert not Path(scratch).exists()
    assert not Path(f"/proc/{parent}").exists()
    _assert_child_stopped(child)


def test_local_runtime_extracts_generated_text_and_cleans_group(tmp_path: Path) -> None:
    trace = tmp_path / "child.pid"
    executable = _executable(
        tmp_path / "k3",
        f"""
import json, subprocess, sys
from pathlib import Path
child = subprocess.Popen(
    [sys.executable, "-c", "import time; time.sleep(5)"],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)
Path({str(trace)!r}).write_text(str(child.pid))
output = Path(sys.argv[sys.argv.index("--out") + 1])
output.write_text(json.dumps({{"generated_text": {_example().decode()!r}}}))
print("runtime diagnostics")
""",
    )
    local = LocalKimiRuntime(executable, tmp_path, tmp_path)
    result = KimiK3InCBackend(local, timeout_seconds=1).execute(_request())
    assert result.status == "OK"
    assert result.payload["planner_result"].intent["targets"]
    _assert_child_stopped(int(trace.read_text()))


@pytest.mark.parametrize(("fd", "reason"), [(1, "OUTPUT_INVALID"), (2, "RESOURCE_EXHAUSTED")])
def test_local_runtime_bounds_diagnostics(tmp_path: Path, fd: int, reason: str) -> None:
    executable = _executable(
        tmp_path / "k3",
        f"import os\nos.write({fd}, b'x' * (300 * 1024))\n",
    )
    local = LocalKimiRuntime(executable, tmp_path, tmp_path)
    response = KimiK3InCBackend(local, timeout_seconds=1).execute(_request())
    assert response.reason_code == reason
    assert response.payload == {}


def test_missing_executable_reports_dependency_unavailable(tmp_path: Path) -> None:
    local = LocalKimiRuntime(tmp_path / "missing", tmp_path, tmp_path)
    response = KimiK3InCBackend(local, timeout_seconds=1).execute(_request())
    assert response.status == "FAILED"
    assert response.reason_code == "DEPENDENCY_UNAVAILABLE"
    assert response.payload == {}
