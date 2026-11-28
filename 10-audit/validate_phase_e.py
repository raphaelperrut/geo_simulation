#!/usr/bin/env python3
from __future__ import annotations

import ast
import copy
import csv
import hashlib
import json
import re
import unicodedata
import subprocess
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource
from repository_scan import iter_repository_files

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "10-audit"
errors: list[str] = []


class UniqueKeyLoader(yaml.SafeLoader):
    """Safe YAML loader that rejects duplicate mapping keys."""


def _construct_unique_mapping(loader: UniqueKeyLoader, node: yaml.nodes.MappingNode, deep: bool = False):
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in mapping:
            raise ValueError(f"duplicate YAML key: {key!r}")
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_unique_mapping
)


def _pointer_get(document: object, pointer: str):
    current = document
    for token in pointer[1:].split("/"):
        token = token.replace("~1", "/").replace("~0", "~")
        current = current[int(token)] if isinstance(current, list) else current[token]
    return current



def _pointer_set(document: dict, pointer: str, value) -> None:
    tokens = [token.replace("~1", "/").replace("~0", "~") for token in pointer[1:].split("/")]
    current = document
    for token in tokens[:-1]:
        current = current.setdefault(token, {})
    current[tokens[-1]] = copy.deepcopy(value)


def _normalize_json(value):
    if isinstance(value, str):
        return unicodedata.normalize("NFC", value)
    if isinstance(value, list):
        return [_normalize_json(item) for item in value]
    if isinstance(value, dict):
        return {_normalize_json(key): _normalize_json(item) for key, item in value.items()}
    return value


def _prompt_bundle_hash(document: dict) -> str:
    projected: dict = {}
    for pointer in document["integrity"]["covered_fields"]:
        _pointer_set(projected, pointer, _pointer_get(document, pointer))
    # The fixture domain deliberately uses JSON values whose serialization is
    # identical under this constrained encoder and RFC 8785/JCS. Production
    # implementations still require a dedicated, reviewed JCS implementation.
    canonical = json.dumps(
        _normalize_json(projected), ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _contains_non_json_type(value) -> bool:
    if value is None or isinstance(value, (str, int, float, bool)):
        return False
    if isinstance(value, list):
        return any(_contains_non_json_type(item) for item in value)
    if isinstance(value, dict):
        return any(not isinstance(key, str) or _contains_non_json_type(item) for key, item in value.items())
    return True


def fail(message: str) -> None:
    errors.append(message)


# 1. Producer-owned sources and release bundle must be synchronized.
sync = subprocess.run(
    [sys.executable, str(AUDIT / "sync_contract_registry.py"), "--check"],
    cwd=ROOT,
    capture_output=True,
    text=True,
)
if sync.returncode:
    fail("contract registry sync failed: " + (sync.stdout + sync.stderr)[-1500:])

# 2. Validate every release schema and matching valid/invalid fixtures.
schema_dir = ROOT / "05-contracts" / "schemas"
valid_dir = ROOT / "05-contracts" / "examples" / "valid"
invalid_dir = ROOT / "05-contracts" / "examples" / "invalid"
schemas = {p.name.removesuffix(".schema.json"): p for p in schema_dir.glob("*.schema.json")}
schema_registry = Registry().with_resources(
    (schema["$id"], Resource.from_contents(schema))
    for schema in (json.loads(path.read_text(encoding="utf-8")) for path in schemas.values())
)
for key, schema_path in sorted(schemas.items()):
    try:
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
    except Exception as exc:  # pragma: no cover - audit path
        fail(f"invalid schema {schema_path.name}: {exc}")
        continue
    validator = Draft202012Validator(schema, registry=schema_registry, format_checker=FormatChecker())
    valid_path = valid_dir / f"{key}.json"
    invalid_path = invalid_dir / f"{key}.json"
    if not valid_path.exists():
        fail(f"missing valid fixture for {key}")
    else:
        valid_instance = json.loads(valid_path.read_text(encoding="utf-8"))
        fixture_errors = list(validator.iter_errors(valid_instance))
        if fixture_errors:
            fail(f"valid fixture failed {valid_path.name}: {fixture_errors[0].message}")
    if not invalid_path.exists():
        fail(f"missing invalid fixture for {key}")
    else:
        invalid_instance = json.loads(invalid_path.read_text(encoding="utf-8"))
        if not list(validator.iter_errors(invalid_instance)):
            fail(f"invalid fixture passed {invalid_path.name}")

# 3. Phase E contract versions and minimum substantive coverage.
expected = {
    "PROMPT_BUNDLE.md": ("2.0.0", 3500, [
        "estrutura", "JSON", "YAML", "Versionamento", "Assinatura", "Hash",
        "Herança", "Composição", "Template", "Validação", "Backward compatibility",
    ]),
    "EDIT_CASE_REGISTRY.md": ("2.0.0", 1200, [
        "Estados", "Workflow", "Validação", "Versionamento", "Rollback", "Artefatos",
    ]),
    "AI_BACKEND.md": ("2.1.0", 1300, [
        "supports()", "estimate()", "execute()", "validate()", "publish()",
    ]),
    "TEMPLATE_CONTRACT.md": ("1.0.0", 950, [
        "Slots", "Prompt fragments", "Herança", "Composição", "Compilação", "Conformance",
    ]),
    "TEMPLATE_LIFECYCLE.md": ("2.0.0", 250, [
        "Estados", "Gates", "Rollback",
    ]),
    "ARTIFACTS.md": ("2.1.0", 1200, [
        "COG", "GeoTIFF", "Mask", "Vector", "Audit", "Report", "Thumbnail", "Preview",
    ]),
}
for name, (version, min_words, terms) in expected.items():
    path = ROOT / "05-contracts" / name
    if not path.exists():
        fail(f"missing Phase E document {name}")
        continue
    text = path.read_text(encoding="utf-8")
    word_count = len(re.findall(r"\b\w+[\w.-]*\b", text, flags=re.UNICODE))
    if word_count < min_words:
        fail(f"{name} too short: {word_count} words, expected >= {min_words}")
    if f"**Versão normativa:** `{version}`" not in text:
        fail(f"{name} missing normative version {version}")
    lower = text.lower()
    for term in terms:
        if term.lower() not in lower:
            fail(f"{name} missing required topic: {term}")

schema_versions = {
    "prompt-bundle.schema.json": "2.0.0",
    "edit-case-registry.schema.json": "2.0.0",
    "ai-backend.schema.json": "2.1.0",
    "planner-result.schema.json": "1.0.0",
    "capability-registry.schema.json": "1.2.0",
    "model-manifest.schema.json": "2.0.0",
    "template-contract.schema.json": "1.0.0",
    "template-lifecycle.schema.json": "2.0.0",
    "artifact.schema.json": "2.1.0",
}
for filename, version in schema_versions.items():
    data = json.loads((schema_dir / filename).read_text(encoding="utf-8"))
    version_schema = data.get("properties", {}).get("schema_version", {})
    versions = version_schema.get("enum", [version_schema.get("const")])
    if not versions or versions[-1] != version:
        fail(f"{filename} schema_version={versions!r}, expected current {version}")

# 4. YAML authoring fixture: safe subset and schema-equivalent validation.
yaml_path = ROOT / "05-contracts" / "examples" / "yaml" / "prompt-bundle.yaml"
if not yaml_path.exists():
    fail("missing PromptBundle YAML example")
else:
    raw_yaml = yaml_path.read_text(encoding="utf-8")
    # Reject anchors, aliases, custom tags and merge keys in the normative sample.
    forbidden_patterns = [r"(^|\s)&[A-Za-z0-9_-]+", r"(^|\s)\*[A-Za-z0-9_-]+", r"(^|\s)![^\s]+", r"^\s*<<:"]
    for pattern in forbidden_patterns:
        if re.search(pattern, raw_yaml, flags=re.M):
            fail(f"unsafe YAML feature found: {pattern}")
    try:
        yaml_instance = yaml.load(raw_yaml, Loader=UniqueKeyLoader)
        if _contains_non_json_type(yaml_instance):
            fail("YAML PromptBundle contains implicit non-JSON types")
        pb_schema = json.loads((schema_dir / "prompt-bundle.schema.json").read_text(encoding="utf-8"))
        yaml_errors = list(Draft202012Validator(pb_schema, format_checker=FormatChecker()).iter_errors(yaml_instance))
        if yaml_errors:
            fail(f"YAML PromptBundle does not validate: {yaml_errors[0].message}")
    except Exception as exc:
        fail(f"YAML parsing failed: {exc}")

# 5. Python reference protocol must expose exactly the five public async methods.
protocol_path = ROOT / "05-contracts" / "reference" / "ai_backend_protocol.py"
if not protocol_path.exists():
    fail("missing AIBackend reference protocol")
else:
    tree = ast.parse(protocol_path.read_text(encoding="utf-8"), filename=str(protocol_path))
    backend_classes = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "AIBackend"]
    if len(backend_classes) != 1:
        fail(f"AIBackend protocol class count={len(backend_classes)}, expected 1")
    else:
        methods = [n.name for n in backend_classes[0].body if isinstance(n, ast.AsyncFunctionDef)]
        expected_methods = ["supports", "estimate", "execute", "validate", "publish"]
        if methods != expected_methods:
            fail(f"AIBackend methods={methods}, expected {expected_methods}")
    compile(protocol_path.read_text(encoding="utf-8"), str(protocol_path), "exec")

backend_fixture = json.loads((valid_dir / "ai-backend.json").read_text(encoding="utf-8"))
if backend_fixture.get("interface_methods") != ["supports", "estimate", "execute", "validate", "publish"]:
    fail("AI backend fixture does not declare exact method sequence")

# The Protocol must not leak additional public sync or async methods.
if protocol_path.exists() and backend_classes:
    public_methods = [
        node.name for node in backend_classes[0].body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_")
    ]
    if public_methods != ["supports", "estimate", "execute", "validate", "publish"]:
        fail(f"AIBackend public methods={public_methods}, expected exact five-method contract")

# 5.1 Validate all ten wire messages, not only the static descriptor.
invocation_schema_path = schema_dir / "ai-backend-invocation.schema.json"
scenario_dir = ROOT / "05-contracts" / "examples" / "scenarios"
expected_scenarios = {
    f"{method}-{direction}.json"
    for method in ("supports", "estimate", "execute", "validate", "publish")
    for direction in ("request", "response")
}
wire_scenarios = {path.name for path in scenario_dir.glob("*.json")}
if wire_scenarios != expected_scenarios:
    fail(f"AIBackend wire scenarios={sorted(wire_scenarios)}, expected={sorted(expected_scenarios)}")
if not invocation_schema_path.exists():
    fail("missing ai-backend-invocation.schema.json")
else:
    invocation_schema = json.loads(invocation_schema_path.read_text(encoding="utf-8"))
    invocation_validator = Draft202012Validator(
        invocation_schema, registry=schema_registry, format_checker=FormatChecker()
    )
    for scenario_name in sorted(expected_scenarios):
        scenario = json.loads((scenario_dir / scenario_name).read_text(encoding="utf-8"))
        scenario_errors = list(invocation_validator.iter_errors(scenario))
        if scenario_errors:
            first = scenario_errors[0]
            fail(f"AIBackend scenario failed {scenario_name}: {first.json_path} {first.message}")

# 5.2 PromptBundle hashes and canonicalization vector are executable evidence.
prompt_json = json.loads((valid_dir / "prompt-bundle.json").read_text(encoding="utf-8"))
if _prompt_bundle_hash(prompt_json) != prompt_json["integrity"]["payload_hash"]:
    fail("PromptBundle JSON fixture payload_hash does not match covered fields")
if yaml_path.exists() and 'yaml_instance' in locals():
    if _prompt_bundle_hash(yaml_instance) != yaml_instance["integrity"]["payload_hash"]:
        fail("PromptBundle YAML fixture payload_hash does not match converted JSON model")
golden_path = ROOT / "05-contracts" / "examples" / "conformance" / "prompt-bundle-hash-vector.json"
if not golden_path.exists():
    fail("missing PromptBundle hash golden vector")
else:
    golden = json.loads(golden_path.read_text(encoding="utf-8"))
    canonical = json.dumps(golden["payload"], ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    if canonical != golden.get("canonical_utf8") or digest != golden.get("sha256"):
        fail("PromptBundle hash golden vector is inconsistent")

# 6. Required artifact profiles must be represented in schema and documentation.
artifact_schema = json.loads((schema_dir / "artifact.schema.json").read_text(encoding="utf-8"))
artifact_types = set(artifact_schema.get("properties", {}).get("artifact_type", {}).get("enum", []))
required_artifact_types = {"COG", "GEOTIFF", "MASK", "VECTOR", "AUDIT", "REPORT", "THUMBNAIL", "PREVIEW"}
if not required_artifact_types.issubset(artifact_types):
    fail(f"artifact schema missing profiles: {sorted(required_artifact_types - artifact_types)}")

# 6.1 Every required profile has positive and negative conformance evidence.
profile_root = scenario_dir / "artifact-profiles"
profile_slugs = {name.lower() for name in required_artifact_types}
valid_profiles = {path.stem for path in (profile_root / "valid").glob("*.json")}
invalid_profiles = {path.stem for path in (profile_root / "invalid").glob("*.json")}
if valid_profiles != profile_slugs or invalid_profiles != profile_slugs:
    fail(
        f"artifact profile corpus incomplete: valid={sorted(valid_profiles)}, "
        f"invalid={sorted(invalid_profiles)}, expected={sorted(profile_slugs)}"
    )
artifact_validator = Draft202012Validator(artifact_schema, format_checker=FormatChecker())
for slug in sorted(profile_slugs):
    good = json.loads((profile_root / "valid" / f"{slug}.json").read_text(encoding="utf-8"))
    good_errors = list(artifact_validator.iter_errors(good))
    if good_errors:
        fail(f"valid artifact profile failed {slug}: {good_errors[0].json_path} {good_errors[0].message}")
    bad = json.loads((profile_root / "invalid" / f"{slug}.json").read_text(encoding="utf-8"))
    if not list(artifact_validator.iter_errors(bad)):
        fail(f"invalid artifact profile passed {slug}")

# 6.2 Negative semantic mutations protect conditionals described by Markdown.
def must_reject(schema_name: str, fixture_name: str, mutate, label: str) -> None:
    schema = json.loads((schema_dir / schema_name).read_text(encoding="utf-8"))
    instance = json.loads((valid_dir / fixture_name).read_text(encoding="utf-8"))
    mutate(instance)
    if not list(Draft202012Validator(
        schema, registry=schema_registry, format_checker=FormatChecker()
    ).iter_errors(instance)):
        fail(f"semantic negative mutation passed: {label}")

must_reject("ai-backend.schema.json", "ai-backend.json", lambda d: d["integrity"].update(signature_required=True, signature_ref=None), "AIBackend signature")
must_reject("artifact.schema.json", "artifact.json", lambda d: d["integrity"].update(signature_required=True, signature_ref=None), "Artifact signature")
must_reject("template-contract.schema.json", "template-contract.json", lambda d: d["integrity"].update(signature_required=True, signature_ref=None), "Template signature")
must_reject("edit-case-registry.schema.json", "edit-case-registry.json", lambda d: d["integrity"].update(signature_required=True, signature_ref=None), "EditCase signature")
must_reject("template-lifecycle.schema.json", "template-lifecycle.json", lambda d: d.update(policy_review="PENDING"), "Template APPROVED gate")
must_reject("template-lifecycle.schema.json", "template-lifecycle.json", lambda d: d.update(state="BLOCKED", blocked_reason=None), "Template BLOCKED reason")
must_reject("edit-case-registry.schema.json", "edit-case-registry.json", lambda d: d["lifecycle"].update(state="BLOCKED", blocked_reason=None), "EditCase BLOCKED reason")
must_reject("artifact.schema.json", "artifact.json", lambda d: d["validation"].update(status="FAILED"), "Artifact AVAILABLE validation")

# 6.3 Directed Artifact v2.1 synthetic-provenance conformance.
def clone_json(value):
    return json.loads(json.dumps(value))


def artifact_must_accept(instance, label: str) -> None:
    instance_errors = list(artifact_validator.iter_errors(instance))
    if instance_errors:
        fail(
            f"valid synthetic-provenance case failed: {label}: "
            f"{instance_errors[0].json_path} {instance_errors[0].message}"
        )


def artifact_must_reject(instance, label: str) -> None:
    if not list(artifact_validator.iter_errors(instance)):
        fail(f"synthetic-provenance negative mutation passed: {label}")


artifact_base = json.loads((valid_dir / "artifact.json").read_text(encoding="utf-8"))
artifact_must_accept(clone_json(artifact_base), "embedded AI-modified visual")

generated = clone_json(artifact_base)
generated["content_provenance_class"] = "AI_GENERATED_VISUAL_IMAGE"
generated["synthetic_status"] = "SYNTHETIC"
generated["synthetic_provenance"]["c2pa"]["action"] = "createdWithTrainedAlgorithmicMedia"
generated["synthetic_provenance"]["c2pa"]["source_type"] = "AI_GENERATED"
generated["synthetic_provenance"]["verifier"]["status"] = "VERIFIED_AI_GENERATED"
artifact_must_accept(generated, "embedded AI-generated visual")

external = clone_json(artifact_base)
external["synthetic_provenance"]["c2pa"]["embedding_mode"] = "EXTERNAL_SIDELOAD"
external["synthetic_provenance"]["c2pa"]["manifest_resolution"] = "SIDELOAD_REFERENCE"
artifact_must_accept(external, "external/sideload AI-modified visual")

missing_manifest = clone_json(artifact_base)
missing_manifest["synthetic_provenance"]["c2pa"].update(
    manifest_version=None,
    manifest_ref=None,
)
artifact_must_reject(missing_manifest, "valid C2PA statuses without material manifest")

crossed_resolution = clone_json(artifact_base)
crossed_resolution["synthetic_provenance"]["c2pa"].update(
    embedding_mode="EXTERNAL_SIDELOAD",
    manifest_resolution="EMBEDDED",
)
artifact_must_reject(crossed_resolution, "external embedding with embedded resolution")

action_as_assertion = clone_json(artifact_base)
action_as_assertion["synthetic_provenance"]["c2pa"]["watermark_action"][
    "soft_binding_assertion"
] = "c2pa.watermarked.bound"
artifact_must_reject(action_as_assertion, "watermark action used as soft-binding assertion")

missing_assertion = clone_json(artifact_base)
missing_assertion["synthetic_provenance"]["c2pa"]["watermark_action"].pop(
    "soft_binding_assertion"
)
artifact_must_reject(missing_assertion, "bound watermark action without assertion")

incompatible_assertion = clone_json(artifact_base)
incompatible_assertion["synthetic_provenance"]["c2pa"]["watermark_action"][
    "soft_binding_assertion"
]["label"] = "c2pa.watermarked.bound"
artifact_must_reject(incompatible_assertion, "incompatible soft-binding assertion label")

missing_visual_marking = clone_json(artifact_base)
missing_visual_marking["synthetic_provenance"] = None
artifact_must_reject(missing_visual_marking, "final synthetic visual without marking")

analytical = json.loads(
    (profile_root / "valid" / "geotiff.json").read_text(encoding="utf-8")
)
artifact_must_accept(clone_json(analytical), "analytical raster with non-destructive C2PA")
analytical_watermarked = clone_json(analytical)
analytical_watermarked["synthetic_provenance"]["c2pa"]["watermark_action"] = clone_json(
    artifact_base["synthetic_provenance"]["c2pa"]["watermark_action"]
)
analytical_watermarked["synthetic_provenance"]["invisible_watermark"].update(
    status="EMBEDDED_AND_VERIFIED",
    self_verification="PASS",
)
artifact_must_reject(analytical_watermarked, "analytical raster with pixel watermark")

mask_watermarked = json.loads(
    (profile_root / "valid" / "mask.json").read_text(encoding="utf-8")
)
mask_watermarked["synthetic_provenance"] = clone_json(
    artifact_base["synthetic_provenance"]
)
artifact_must_reject(mask_watermarked, "mask with pixel watermark")

# 7. Matrix completeness and traceability.
matrix_path = AUDIT / "PHASE_E_SPECIFICATION_MATRIX.csv"
if not matrix_path.exists():
    fail("missing Phase E specification matrix")
    matrix_rows = []
else:
    with matrix_path.open(encoding="utf-8", newline="") as f:
        matrix_rows = list(csv.DictReader(f))
    if len(matrix_rows) != 6:
        fail(f"Phase E matrix rows={len(matrix_rows)}, expected 6")
    expected_ids = {f"E-SPEC-{i:03d}" for i in range(1, 7)}
    ids = {row.get("specification_id", "") for row in matrix_rows}
    if ids != expected_ids:
        fail(f"Phase E matrix IDs={sorted(ids)}, expected {sorted(expected_ids)}")
    for row in matrix_rows:
        for key in ("source_document", "release_document", "schema", "valid_fixture", "invalid_fixture"):
            target = ROOT / row[key]
            if not target.exists():
                fail(f"matrix {row.get('specification_id')}: missing {key}={row[key]}")
        if row.get("status") != "APPROVED":
            fail(f"matrix {row.get('specification_id')}: status is not APPROVED")

# 8. No compiled/cache artifacts may leak into the repository archive.
for path in iter_repository_files(ROOT):
    if path.suffix == ".pyc":
        fail(f"compiled cache file present: {path.relative_to(ROOT)}")

# 9. Status and manifest must advertise Phase E without claiming implementation.
manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
if manifest.get("phase_e") != "complete-revalidated":
    fail("manifest phase_e must be complete-revalidated")
if manifest.get("phase_e_status") != "approved":
    fail("manifest phase_e_status must be approved")
if manifest.get("implementation") != "foundation-ready-product-blocked-until-a0-exit-pass":
    fail("manifest must preserve split foundation/product implementation gate")
if manifest.get("foundation_implementation") != "READY_TO_START_A0.1_WITH_OWNER_AUTHORIZATION":
    fail("manifest foundation implementation status mismatch")
if manifest.get("product_implementation") != "BLOCKED_UNTIL_A0_EXIT_PASS":
    fail("manifest product implementation status mismatch")
if manifest.get("phase_e_specifications") != 6:
    fail("manifest phase_e_specifications must be 6")
if manifest.get("contract_schemas") != len(schemas):
    fail(f"manifest contract_schemas={manifest.get('contract_schemas')}, actual={len(schemas)}")
if manifest.get("phase_e_revalidation") != "complete":
    fail("manifest phase_e_revalidation must be complete")
if manifest.get("phase_e_revalidation_findings_resolved") != 8:
    fail("manifest phase_e_revalidation_findings_resolved must be 8")

status_text = (ROOT / "09-status" / "PROJECT_STATUS.md").read_text(encoding="utf-8")
for literal in ["**SPECIFICATIONS:** `COMPLETE / REVALIDATED / APPROVED`", "**FOUNDATION_IMPLEMENTATION:** `READY_TO_START_A0.1_WITH_OWNER_AUTHORIZATION`", "**PRODUCT_IMPLEMENTATION:** `BLOCKED_UNTIL_A0_EXIT_PASS`"]:
    if literal not in status_text:
        fail(f"PROJECT_STATUS missing literal: {literal}")

# 10. Previous phases are validated independently before Phase E.
# Reading their signed-off result files avoids recursive validator execution
# (E -> D -> A/B/C), which can deadlock or exceed process limits in constrained
# CI environments. Phase F additionally protects scripts and result files by SHA-256.
legacy: dict[str, str] = {}
for phase in ("a", "b", "c", "d"):
    script = f"validate_phase_{phase}.py"
    result_path = AUDIT / f"phase-{phase}-validation.json"
    script_path = AUDIT / script
    status = "FAIL"
    if not script_path.exists():
        fail(f"missing legacy validator: {script}")
    elif not result_path.exists():
        fail(f"missing independent legacy result: {result_path.name}")
    else:
        try:
            prior = json.loads(result_path.read_text(encoding="utf-8"))
            status = prior.get("status", "FAIL")
            if status != "PASS":
                fail(f"{script} independent result status={status!r}")
            if result_path.stat().st_mtime_ns < script_path.stat().st_mtime_ns:
                fail(f"{result_path.name} is older than {script}")
                status = "FAIL"
        except Exception as exc:
            fail(f"cannot verify {result_path.name}: {exc}")
            status = "FAIL"
    legacy[script] = status

result = {
    "phase": "E",
    "review": "SPECIFICATIONS_REVALIDATION_V2",
    "status": "PASS" if not errors else "FAIL",
    "specifications": 6,
    "schema_count": len(schemas),
    "valid_fixtures": len(list(valid_dir.glob("*.json"))),
    "invalid_fixtures": len(list(invalid_dir.glob("*.json"))),
    "yaml_examples": len(list((ROOT / "05-contracts" / "examples" / "yaml").glob("*.yaml"))),
    "hash_golden_vectors": len(list((ROOT / "05-contracts" / "examples" / "conformance").glob("*.json"))),
    "ai_backend_methods": ["supports", "estimate", "execute", "validate", "publish"],
    "ai_backend_wire_messages": len(expected_scenarios),
    "artifact_profiles": sorted(required_artifact_types),
    "artifact_profile_valid_fixtures": len(valid_profiles),
    "artifact_profile_invalid_fixtures": len(invalid_profiles),
    "semantic_negative_mutations": 16,
    "matrix_rows": len(matrix_rows),
    "legacy_validators": legacy,
    "errors": errors,
}
(AUDIT / "phase-e-validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
sys.exit(1 if errors else 0)
