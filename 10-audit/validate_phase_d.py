#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import csv
import json
import re
import subprocess
import sys
from collections import Counter
from urllib.parse import unquote
from repository_scan import iter_repository_files

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "10-audit"
ADR_DIR = ROOT / "03-architecture" / "adrs"
with (AUDIT / "PHASE_D_ADR_MATRIX.csv").open(encoding="utf-8-sig", newline="") as f:
    current_matrix = list(csv.DictReader(f))
EXPECTED_IDS = list(range(1, len(current_matrix) + 1))
EXPECTED_ACCEPTED = sum(row["status"] == "Accepted" for row in current_matrix)
EXPECTED_SUPERSEDED = sum(row["status"].startswith("Superseded") for row in current_matrix)
EXPECTED_GAPS = 35
EXPECTED_REVALIDATION_FINDINGS = 9
SCOPES = {
    "PLATFORM", "Identity", "Projects", "Catalog", "Raster", "Editing",
    "Segmentation", "AI", "Storage", "Processing", "Analysis",
}
METADATA = [
    "Status", "Data", "Decisores", "Fase", "Escopo", "Classe", "Issues",
    "Depende de", "Supersede / Amends", "Registro",
]
SECTIONS = [
    "Contexto", "Drivers", "Opções avaliadas", "Decisão", "Consequências",
    "Invariantes e restrições", "Migração e rollback", "Evidências e validação",
    "Rastreabilidade",
]
errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def metadata_values(text: str, key: str) -> list[str]:
    return re.findall(rf"^- \*\*{re.escape(key)}:\*\* (.*)$", text, re.M)


# Issue registry
with (ROOT / "08-delivery" / "issue-register.csv").open(encoding="utf-8", newline="") as f:
    issue_ids = {row["issue_id"].strip() for row in csv.DictReader(f)}

adr_files = sorted(ADR_DIR.glob("ADR-[0-9][0-9][0-9]-*.md"))
adr_by_id: dict[str, Path] = {}
adr_text: dict[str, str] = {}
status_by_id: dict[str, str] = {}
dep_graph: dict[str, set[str]] = {}
sequence: list[int] = []

for path in adr_files:
    text = path.read_text(encoding="utf-8")
    heading = re.search(r"^# (ADR-(\d{3})) — (.+)$", text, re.M)
    if not heading:
        fail(f"heading missing or invalid: {path.relative_to(ROOT)}")
        continue
    aid, number = heading.group(1), int(heading.group(2))
    sequence.append(number)
    adr_by_id[aid] = path
    adr_text[aid] = text
    if not path.name.startswith(f"{aid}-"):
        fail(f"filename/heading mismatch: {path.name} vs {aid}")

    for key in METADATA:
        values = metadata_values(text, key)
        if len(values) != 1:
            fail(f"{aid}: metadata '{key}' count={len(values)}, expected 1")

    status_values = metadata_values(text, "Status")
    status = status_values[0] if len(status_values) == 1 else ""
    status_by_id[aid] = status
    if not re.fullmatch(r"Accepted|Superseded by ADR-\d{3}", status):
        fail(f"{aid}: invalid status '{status}'")

    scope_values = metadata_values(text, "Escopo")
    scope = scope_values[0] if len(scope_values) == 1 else ""
    if scope not in SCOPES:
        fail(f"{aid}: invalid scope '{scope}'")

    for section in SECTIONS:
        count = len(re.findall(rf"^## {re.escape(section)}$", text, re.M))
        if count != 1:
            fail(f"{aid}: section '## {section}' count={count}, expected 1")

    issues_values = metadata_values(text, "Issues")
    if len(issues_values) == 1:
        listed = [x.strip() for x in issues_values[0].split(",") if x.strip()]
        if not listed:
            fail(f"{aid}: empty Issues")
        for iid in listed:
            if iid not in issue_ids:
                fail(f"{aid}: unknown issue '{iid}'")

    depends_values = metadata_values(text, "Depende de")
    dependencies: set[str] = set()
    if len(depends_values) == 1:
        dependencies = set(re.findall(r"ADR-\d{3}", depends_values[0]))
        if aid in dependencies:
            fail(f"{aid}: self dependency")
    dep_graph[aid] = dependencies

if sequence != EXPECTED_IDS:
    fail(f"ADR sequence invalid: count={len(sequence)}, first/last={sequence[:3]}/{sequence[-3:] if sequence else []}")

all_ids = set(adr_by_id)
for aid, dependencies in dep_graph.items():
    for dep in dependencies:
        if dep not in all_ids:
            fail(f"{aid}: dependency does not exist: {dep}")

# Supersession references and status consistency
for aid, text in adr_text.items():
    sup_values = metadata_values(text, "Supersede / Amends")
    sup_refs = set(re.findall(r"ADR-\d{3}", sup_values[0])) if len(sup_values) == 1 else set()
    for ref in sup_refs:
        if ref not in all_ids:
            fail(f"{aid}: supersession/amendment target does not exist: {ref}")
    status = status_by_id.get(aid, "")
    if status.startswith("Superseded by "):
        target = status.removeprefix("Superseded by ")
        if target not in sup_refs:
            fail(f"{aid}: status target {target} missing from Supersede / Amends")

# Dependency DAG cycle check
visiting: set[str] = set()
visited: set[str] = set()
stack: list[str] = []
cycles: list[list[str]] = []

def dfs(node: str) -> None:
    if node in visited:
        return
    if node in visiting:
        if node in stack:
            i = stack.index(node)
            cycles.append(stack[i:] + [node])
        return
    visiting.add(node)
    stack.append(node)
    for dep in sorted(dep_graph.get(node, ())):
        dfs(dep)
    stack.pop()
    visiting.remove(node)
    visited.add(node)

for aid in sorted(all_ids):
    dfs(aid)
if cycles:
    for cycle in cycles:
        fail("dependency cycle: " + " -> ".join(cycle))

# Status counts
status_counts = Counter(status_by_id.values())
accepted = status_counts["Accepted"]
superseded = sum(1 for status in status_by_id.values() if status.startswith("Superseded by "))
if accepted != EXPECTED_ACCEPTED:
    fail(f"accepted count={accepted}, expected {EXPECTED_ACCEPTED}")
if superseded != EXPECTED_SUPERSEDED:
    fail(f"superseded count={superseded}, expected {EXPECTED_SUPERSEDED}")

# Decision register
register = (ROOT / "03-architecture" / "DECISION_REGISTER.md").read_text(encoding="utf-8")
register_ids = [int(x) for x in re.findall(r"\[ADR-(\d{3})\]\(adrs/ADR-", register)]
if register_ids != EXPECTED_IDS:
    fail(f"decision register sequence invalid: count={len(register_ids)}")
if f"{len(current_matrix)} registros; {EXPECTED_ACCEPTED} Accepted; {EXPECTED_SUPERSEDED} Superseded" not in register:
    fail("decision register summary is stale")

# ADR matrix
with (AUDIT / "PHASE_D_ADR_MATRIX.csv").open(encoding="utf-8-sig", newline="") as f:
    matrix = list(csv.DictReader(f))
matrix_ids = [int(row["adr_id"][-3:]) for row in matrix]
if matrix_ids != EXPECTED_IDS:
    fail(f"ADR matrix sequence invalid: count={len(matrix_ids)}")
if sum(row["status"] == "Accepted" for row in matrix) != EXPECTED_ACCEPTED:
    fail("ADR matrix accepted count invalid")
if sum(row["status"].startswith("Superseded") for row in matrix) != EXPECTED_SUPERSEDED:
    fail("ADR matrix superseded count invalid")
for row in matrix:
    aid = row["adr_id"]
    text = adr_text.get(aid, "")
    path = adr_by_id.get(aid)
    heading = re.search(r"^# ADR-\d{3} — (.+)$", text, re.M)
    expected = {
        "title": heading.group(1) if heading else "",
        "status": metadata_values(text, "Status")[0] if len(metadata_values(text, "Status")) == 1 else "",
        "phase": metadata_values(text, "Fase")[0] if len(metadata_values(text, "Fase")) == 1 else "",
        "scope": metadata_values(text, "Escopo")[0] if len(metadata_values(text, "Escopo")) == 1 else "",
        "decision_class": metadata_values(text, "Classe")[0] if len(metadata_values(text, "Classe")) == 1 else "",
        "issues": metadata_values(text, "Issues")[0] if len(metadata_values(text, "Issues")) == 1 else "",
        "depends_on": metadata_values(text, "Depende de")[0] if len(metadata_values(text, "Depende de")) == 1 else "",
        "path": str(path.relative_to(ROOT)).replace("\\", "/") if path else "",
    }
    for field, value in expected.items():
        if row.get(field, "") != value:
            fail(f"ADR matrix mismatch {aid}.{field}: {row.get(field)!r} != {value!r}")

# Gap and revalidation matrices
with (AUDIT / "PHASE_D_GAP_RESOLUTION_MATRIX.csv").open(encoding="utf-8-sig", newline="") as f:
    gaps = list(csv.DictReader(f))
if len(gaps) != EXPECTED_GAPS:
    fail(f"gap matrix rows={len(gaps)}, expected {EXPECTED_GAPS}")
if any(row.get("status") != "RESOLVED_IN_REPOSITORY" for row in gaps):
    fail("gap matrix has unresolved finding")

with (AUDIT / "PHASE_D_REVALIDATION_FINDINGS.csv").open(encoding="utf-8-sig", newline="") as f:
    findings = list(csv.DictReader(f))
if len(findings) != EXPECTED_REVALIDATION_FINDINGS:
    fail(f"revalidation findings rows={len(findings)}, expected {EXPECTED_REVALIDATION_FINDINGS}")
if any(row.get("status") != "RESOLVED" for row in findings):
    fail("revalidation findings contain unresolved item")

# Required topic mappings
required = {
    "Monorepo": "ADR-011",
    "FastAPI": "ADR-042",
    "PostgreSQL/PostGIS": "ADR-043",
    "Object Model": "ADR-044",
    "Edit Bundle": "ADR-046",
    "Prompt Bundle": "ADR-025",
    "AI Router": "ADR-030",
    "Inference Engine": "ADR-070",
    "Versioning": "ADR-048",
    "Audit": "ADR-049",
    "Raster Pipeline": "ADR-050",
    "CRS/grid/nodata": "ADR-023",
    "Jobs/workflows": "ADR-002",
    "Authentication/authorization": "ADR-007",
    "Cliente web": "ADR-073",
    "Toolchain": "ADR-074",
    "Governança proporcional/automação": "ADR-083",
    "Vetor/precisão/topologia/formatos": "ADR-075",
    "Publicação/exportação": "ADR-076",
}
mapping = (AUDIT / "AR_MANDATORY_ADR_MAPPING.md").read_text(encoding="utf-8")
for topic, aid in required.items():
    if topic not in mapping or aid not in mapping:
        fail(f"mandatory mapping missing: {topic} -> {aid}")

# Local Markdown links
link_pattern = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
for md in iter_repository_files(ROOT, "*.md"):
    text = md.read_text(encoding="utf-8")
    for raw in link_pattern.findall(text):
        target = raw.strip().split()[0].strip("<>")
        if not target or target.startswith(("http://", "https://", "mailto:", "#", "data:")):
            continue
        target = unquote(target.split("#", 1)[0].split("?", 1)[0])
        if not target:
            continue
        resolved = (md.parent / target).resolve()
        try:
            resolved.relative_to(ROOT.resolve())
        except ValueError:
            fail(f"link escapes repository: {md.relative_to(ROOT)} -> {raw}")
            continue
        if not resolved.exists():
            fail(f"broken local link: {md.relative_to(ROOT)} -> {raw}")

# Legacy validators
legacy: dict[str, str] = {}
for script in ["validate_phase_a.py", "validate_phase_b.py", "validate_phase_c.py"]:
    run = subprocess.run([sys.executable, str(AUDIT / script)], capture_output=True, text=True)
    legacy[script] = "PASS" if run.returncode == 0 else "FAIL"
    if run.returncode:
        fail(f"{script} failed: {(run.stdout + run.stderr)[-1000:]}")

result = {
    "phase": "D",
    "review": "ADR_DEFINITIVE_REVALIDATION_V2",
    "status": "PASS" if not errors else "FAIL",
    "adr_records": len(adr_files),
    "accepted": accepted,
    "superseded": superseded,
    "new_adrs_from_baseline_41": len(adr_files) - 41,
    "post_phase_d_cto_adrs": 4,
    "gap_findings": len(gaps),
    "revalidation_findings": len(findings),
    "template_conformance": len(adr_files) if not any("metadata" in e or "section" in e for e in errors) else None,
    "dependency_cycles": len(cycles),
    "markdown_link_errors": sum("link" in e for e in errors),
    "legacy_validators": legacy,
    "errors": errors,
}
(AUDIT / "phase-d-validation.json").write_text(
    json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
print(json.dumps(result, ensure_ascii=False, indent=2))
sys.exit(1 if errors else 0)
