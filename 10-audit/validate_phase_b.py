#!/usr/bin/env python3
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

from occurrence_dependencies import repository_model
from jsonschema import Draft202012Validator
from repository_scan import iter_repository_files

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "10-audit"
errors: list[str] = []


def read_csv(name: str) -> tuple[list[str], list[dict[str, str]]]:
    path = AUDIT / name
    if not path.exists():
        errors.append(f"missing matrix {name}")
        return [], []
    with path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        return list(reader.fieldnames or []), list(reader)


def section(text: str, heading: str) -> str:
    match = re.search(rf"^##\s+{re.escape(heading)}\s*$", text, re.M | re.I)
    if not match:
        return ""
    start = match.end()
    nxt = re.search(r"^##\s+", text[start:], re.M)
    return text[start : start + nxt.start()] if nxt else text[start:]


def checklist(section_text: str) -> list[str]:
    return [
        re.sub(r"\s+", " ", item.strip())
        for item in re.findall(r"^- \[[ xX]\]\s*(.+)$", section_text, re.M)
    ]


def detect_cycles(graph: dict[str, list[str]], label: str) -> list[list[str]]:
    seen: set[str] = set()
    stack: list[str] = []
    cycles: list[list[str]] = []

    def dfs(node: str) -> None:
        seen.add(node)
        stack.append(node)
        for dep in graph.get(node, []):
            if dep not in graph:
                errors.append(f"unknown {label} dependency {node}->{dep}")
                continue
            if dep not in seen:
                dfs(dep)
            elif dep in stack:
                cycles.append(stack[stack.index(dep) :] + [dep])
        stack.pop()

    for node in graph:
        if node not in seen:
            dfs(node)
    return cycles


issue_files = sorted((ROOT / "08-delivery/issues").glob("*.md"))
sprint_files = sorted((ROOT / "08-delivery/sprints").glob("*.md"))
adr_files_all = sorted((ROOT / "03-architecture/adrs").glob("ADR-[0-9][0-9][0-9]-*.md"))
adr_files = [p for p in adr_files_all if int(re.search(r"ADR-(\d{3})", p.name).group(1)) <= 40]

if len(issue_files) != 230:
    errors.append(f"issue file count {len(issue_files)} != 230")
if len(sprint_files) != 35:
    errors.append(f"sprint file count {len(sprint_files)} != 35")
if len(adr_files) != 40:
    errors.append(f"Phase B ADR baseline count {len(adr_files)} != 40")

# IDs and headings
issue_ids = [p.stem for p in issue_files]
if len(issue_ids) != len(set(issue_ids)):
    errors.append("duplicate issue file IDs")
for path in issue_files:
    heading = re.search(r"^#\s+((?:FOUND|GEO)-\d{4})\b", path.read_text(encoding="utf-8"), re.M)
    if not heading or heading.group(1) != path.stem:
        errors.append(f"issue heading/file mismatch {path.name}")

adr_ids: list[str] = []
for path in adr_files:
    text = path.read_text(encoding="utf-8")
    match = re.search(r"^#\s+(ADR-\d{3})\b", text, re.M)
    if not match:
        errors.append(f"ADR heading missing {path.name}")
        continue
    adr_ids.append(match.group(1))
    if not re.search(r"^- \*\*Status:\*\* (?:Accepted|Superseded by ADR-\d{3})\s*$", text, re.M):
        errors.append(f"ADR status invalid for preserved Phase B baseline {path.name}")
if adr_ids != [f"ADR-{i:03d}" for i in range(1, 41)]:
    errors.append("ADR IDs are not exactly ADR-001..ADR-040")

# Matrices
_, issue_matrix = read_csv("PHASE_B_ISSUE_MATRIX.csv")
_, sprint_matrix = read_csv("PHASE_B_SPRINT_MATRIX.csv")
_, adr_matrix = read_csv("PHASE_B_ADR_MATRIX.csv")
_, criterion_matrix = read_csv("PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv")
_, dependency_matrix = read_csv("PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv")

for name, rows, expected in [
    ("issue", issue_matrix, 230),
    ("sprint", sprint_matrix, 35),
    ("ADR", adr_matrix, 40),
    ("criterion", criterion_matrix, 1611),
    ("issue dependency", dependency_matrix, 230),
]:
    if len(rows) != expected:
        errors.append(f"{name} matrix rows {len(rows)} != {expected}")

issue_by_id = {row.get("issue_id", ""): row for row in issue_matrix}
sprint_by_id = {row.get("sprint", ""): row for row in sprint_matrix}
adr_by_id = {row.get("adr_id", ""): row for row in adr_matrix}
if set(issue_by_id) != set(issue_ids):
    errors.append("issue matrix IDs differ from issue files")
if set(adr_by_id) != set(adr_ids):
    errors.append("ADR matrix IDs differ from ADR files")

# Priority and finding status taxonomy
allowed_priorities = {"MUST-A0", "MUST-MVP", "MUST-OPS", "CONDITIONAL", "ADVANCED", "MUST-PROD"}
for row in issue_matrix:
    iid = row.get("issue_id", "")
    if row.get("priority") not in allowed_priorities:
        errors.append(f"invalid priority {iid}:{row.get('priority')}")
    if row.get("review_status") not in {"APPROVED", "APPROVED_WITH_AMENDMENT"}:
        errors.append(f"invalid review status {iid}:{row.get('review_status')}")
    if row.get("conflict") not in {"NONE", "RESOLVED"}:
        errors.append(f"unresolved conflict {iid}:{row.get('conflict')}")
    if row.get("redundancy") not in {"NONE", "RESOLVED"}:
        errors.append(f"unresolved redundancy {iid}:{row.get('redundancy')}")
    if row.get("missing_requirement") != "NONE" and not row.get("missing_requirement", "").startswith("RESOLVED_"):
        errors.append(f"unresolved missing requirement {iid}:{row.get('missing_requirement')}")
    if row.get("impossible") not in {"NO", "CONDITIONAL_GATE"}:
        errors.append(f"impossible requirement not gated {iid}:{row.get('impossible')}")
    if row.get("dependency_cycle") != "NO":
        errors.append(f"issue matrix cycle flag {iid}")

must_prod = [row for row in issue_matrix if row.get("priority") == "MUST-PROD"]
if len(must_prod) != 5 or any(row.get("sprints") != "3.5" for row in must_prod):
    errors.append("MUST-PROD must contain exactly the five Sprint 3.5 issues")

# Sprint issue links, counts and occurrence symmetry
sprint_linked_issues: dict[str, list[str]] = {}
for row in sprint_matrix:
    sid = row.get("sprint", "")
    file_name = row.get("file", "")
    path = ROOT / "08-delivery/sprints" / file_name
    if not path.exists():
        errors.append(f"missing sprint file {sid}:{file_name}")
        continue
    text = path.read_text(encoding="utf-8")
    links = re.findall(r"\[((?:FOUND|GEO)-\d{4})\]\(\.\./issues/([^)]+)\)", text)
    linked: list[str] = []
    for iid, target in links:
        linked.append(iid)
        if target != f"{iid}.md":
            errors.append(f"wrong issue link {sid}:{iid}->{target}")
        if iid not in issue_by_id:
            errors.append(f"unknown issue in sprint {sid}:{iid}")
    sprint_linked_issues[sid] = linked
    if len(linked) != int(row.get("issue_count") or -1):
        errors.append(f"sprint issue count mismatch {sid}:{len(linked)}!={row.get('issue_count')}")
    amended = sum(1 for iid in linked if issue_by_id.get(iid, {}).get("review_status") != "APPROVED")
    if amended != int(row.get("amended_issues") or -1):
        errors.append(f"sprint amended count mismatch {sid}:{amended}!={row.get('amended_issues')}")

for iid, row in issue_by_id.items():
    sprints = [x for x in row.get("sprints", "").split(";") if x]
    if not sprints:
        errors.append(f"issue without sprint {iid}")
    for sid in sprints:
        if sid not in sprint_by_id:
            errors.append(f"issue references unknown sprint {iid}:{sid}")
        elif iid not in sprint_linked_issues.get(sid, []):
            errors.append(f"issue occurrence missing from sprint {iid}:{sid}")
for sid, linked in sprint_linked_issues.items():
    for iid in linked:
        if sid not in issue_by_id.get(iid, {}).get("sprints", "").split(";"):
            errors.append(f"sprint occurrence missing from issue matrix {sid}:{iid}")

# Sprint dependency graph and A0 rules
sprint_graph = {row["sprint"]: [x for x in row.get("depends_on", "").split(";") if x] for row in sprint_matrix}
sprint_cycles = detect_cycles(sprint_graph, "sprint")
for cycle in sprint_cycles:
    errors.append("sprint cycle " + " -> ".join(cycle))
expected_a0 = {"A0.1": [], "A0.2": ["A0.1"], "A0.3": ["A0.1"], "A0.4": ["A0.2", "A0.3"], "0.1": ["A0.4"]}
for sid, deps in expected_a0.items():
    if sprint_graph.get(sid) != deps:
        errors.append(f"A0 dependency mismatch {sid}:{sprint_graph.get(sid)} != {deps}")

# ADR mapping and counts
mapped_counts: Counter[str] = Counter()
for row in issue_matrix:
    iid = row["issue_id"]
    mapped = [x for x in row.get("applicable_adrs", "").split(";") if x]
    if not mapped:
        errors.append(f"issue without ADR mapping {iid}")
    for aid in mapped:
        if aid not in adr_by_id:
            errors.append(f"unknown ADR mapping {iid}:{aid}")
        mapped_counts[aid] += 1
for aid, row in adr_by_id.items():
    if int(row.get("mapped_issue_count") or -1) != mapped_counts[aid]:
        errors.append(f"ADR mapped count mismatch {aid}:{row.get('mapped_issue_count')}!={mapped_counts[aid]}")
    if row.get("adr_status") != "Accepted":
        errors.append(f"ADR matrix status not Accepted {aid}")
    if row.get("requirements_review") not in {"COMPATIBLE", "COMPATIBLE_WITH_AMENDMENT"}:
        errors.append(f"ADR requirements review invalid {aid}:{row.get('requirements_review')}")
    if row.get("conflict") not in {"NONE", "RESOLVED"}:
        errors.append(f"ADR conflict unresolved {aid}:{row.get('conflict')}")

# Normative scope and criterion extraction counts
functional_count = 0
nonfunctional_count = 0
issue_gate_count = 0
clarified = {
    "GEO-0001", "GEO-0003", "GEO-0005", "GEO-0106", "GEO-0107", "GEO-0208",
    "GEO-0506", "GEO-1006", "GEO-1607", "GEO-2305", "GEO-2409", "GEO-2805",
}
for path in issue_files:
    text = path.read_text(encoding="utf-8")
    scope = checklist(section(text, "Escopo funcional verificável"))
    functional_count += len(scope)
    nonfunctional_count += len(checklist(section(text, "Requisito não funcional verificável")))
    if any("…" in item or item.rstrip().endswith("...") for item in scope):
        errors.append(f"normative scope still truncated {path.name}")
    gates = checklist(section(text, "Critérios de aceite") if path.stem.startswith("FOUND-") else section(text, "Critérios de aceite herdados dos sprints"))
    issue_gate_count += len(gates)
    if path.stem in clarified and "## Objetivo normativo aprovado — Revalidação Fase B" not in text:
        errors.append(f"missing normative truncation resolution {path.stem}")

sprint_gate_count = 0
for path in sprint_files:
    sprint_gate_count += len(checklist(section(path.read_text(encoding="utf-8"), "Critérios de aceite do sprint")))
if (functional_count, nonfunctional_count, issue_gate_count, sprint_gate_count) != (222, 4, 1206, 179):
    errors.append(f"source criterion counts {(functional_count, nonfunctional_count, issue_gate_count, sprint_gate_count)} != (222,4,1206,179)")

# Criterion matrix integrity
criterion_ids = [row.get("criterion_id", "") for row in criterion_matrix]
if len(criterion_ids) != len(set(criterion_ids)):
    errors.append("duplicate criterion IDs")
kind_counts = Counter(row.get("kind") for row in criterion_matrix)
if kind_counts != Counter({"FUNCTIONAL_REQUIREMENT": 222, "NON_FUNCTIONAL_REQUIREMENT": 4, "ISSUE_GATE": 1206, "SPRINT_GATE": 179}):
    errors.append(f"criterion kind counts invalid {dict(kind_counts)}")
for row in criterion_matrix:
    cid = row.get("criterion_id", "")
    for field in ("criterion_text", "oracle", "traceability", "review_status", "owner_id"):
        if not row.get(field):
            errors.append(f"criterion missing {field} {cid}")
    if "…" in row.get("criterion_text", ""):
        errors.append(f"truncated criterion {cid}")
    if row.get("kind") in {"FUNCTIONAL_REQUIREMENT", "NON_FUNCTIONAL_REQUIREMENT"}:
        if row.get("atomicity") != "ATOMIC" or row.get("review_status") != "APPROVED":
            errors.append(f"functional criterion status invalid {cid}")
    else:
        if row.get("atomicity") != "AGGREGATE_GATE" or row.get("review_status") != "APPROVED_AS_AGGREGATE_GATE":
            errors.append(f"aggregate gate status invalid {cid}")
    for aid in [x for x in row.get("applicable_adrs", "").split(";") if x]:
        if aid not in adr_by_id:
            errors.append(f"criterion unknown ADR {cid}:{aid}")

# Explicit issue dependency graph and dependency matrix
issue_graph: dict[str, list[str]] = {}
for path in issue_files:
    deps = []
    for dep in re.findall(r"(?:FOUND|GEO)-\d{4}", section(path.read_text(encoding="utf-8"), "Dependências")):
        if dep != path.stem and dep not in deps:
            deps.append(dep)
    issue_graph[path.stem] = deps
issue_cycles = detect_cycles(issue_graph, "issue")
for cycle in issue_cycles:
    errors.append("issue cycle " + " -> ".join(cycle))
if sum(len(v) for v in issue_graph.values()) != 80:
    errors.append(f"explicit issue dependency edge count {sum(len(v) for v in issue_graph.values())} != 80")

dep_by_id = {row.get("issue_id", ""): row for row in dependency_matrix}
if set(dep_by_id) != set(issue_graph):
    errors.append("dependency matrix IDs differ from issue files")
for iid, deps in issue_graph.items():
    row = dep_by_id.get(iid, {})
    matrix_deps = [x for x in row.get("explicit_issue_dependencies", "").split(";") if x]
    if matrix_deps != deps:
        errors.append(f"dependency matrix mismatch {iid}:{matrix_deps}!={deps}")
    if int(row.get("explicit_dependency_count") or -1) != len(deps):
        errors.append(f"dependency count mismatch {iid}")
    if row.get("cycle_status") != "NO" or row.get("unknown_dependency") != "NO":
        errors.append(f"dependency status invalid {iid}")

# Workflow state contract
workflow_schema = json.loads((ROOT / "05-contracts/schemas/workflow-execution.schema.json").read_text(encoding="utf-8"))
Draft202012Validator.check_schema(workflow_schema)
canonical_states = {"PENDING", "QUEUED", "RUNNING", "SUCCEEDED", "FAILED", "CANCEL_REQUESTED", "CANCELLED", "TIMED_OUT", "BLOCKED"}
job_states = set(workflow_schema["properties"]["jobs"]["items"]["properties"]["state"]["enum"])
attempt_states = set(workflow_schema["properties"]["jobs"]["items"]["properties"]["attempts"]["items"]["properties"]["state"]["enum"])
if job_states != canonical_states or attempt_states != canonical_states:
    errors.append("workflow job/attempt states are not canonical")
workflow_fixture = json.loads((ROOT / "05-contracts/examples/valid/workflow-execution.json").read_text(encoding="utf-8"))
fixture_errors = list(Draft202012Validator(workflow_schema).iter_errors(workflow_fixture))
if fixture_errors:
    errors.append(f"workflow valid fixture failed: {fixture_errors[0].message}")

# Preserved source and truncation accounting
source_path = ROOT / "99-source/roadmap_final_saas_geo_edit_google_satellite_v1_7_objetivo.md"
source_hash = hashlib.sha256(source_path.read_bytes()).hexdigest()
expected_source_hash = "878ae722f3ce66a617d58ac94bbc5aa86db0545faaee0b8867086b06a50fe1e2"
if source_hash != expected_source_hash:
    errors.append(f"source roadmap hash changed {source_hash}")
if source_path.read_text(encoding="utf-8").count("…") != 23:
    errors.append("historical source truncation count is not 23")

# Current-state conflict checks
current_docs = "\n".join(
    (ROOT / name).read_text(encoding="utf-8")
    for name in ["README.md", "01-orchestration/MASTER_EXECUTION_PLAN.md", "09-status/PROJECT_STATUS.md"]
)
for stale in [
    "próxima etapa é a Fase B",
    "bloqueada até Fase B + A0",
    "Sprints A0.1–A0.4 são executados sequencialmente",
]:
    if stale in current_docs:
        errors.append(f"stale/conflicting current-state text: {stale}")
required_current = [
    "**REQUIREMENTS_REVIEW:** `COMPLETE / REVALIDATED / APPROVED`",
    "19/19 RESOLVED_DOCUMENTALLY",
    "Acceptance rows reviewed:** `1611`",
]
status_text = (ROOT / "09-status/PROJECT_STATUS.md").read_text(encoding="utf-8")
for term in required_current:
    if term not in status_text:
        errors.append(f"missing current status term {term}")

# Relative Markdown links
link_re = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
for path in iter_repository_files(ROOT, "*.md"):
    text = path.read_text(encoding="utf-8", errors="ignore")
    for target in link_re.findall(text):
        target = target.split("#", 1)[0]
        if not target or "://" in target or target.startswith("mailto:"):
            continue
        resolved = (path.parent / target).resolve()
        try:
            resolved.relative_to(ROOT.resolve())
        except ValueError:
            continue
        if not resolved.exists():
            errors.append(f"broken link {path.relative_to(ROOT)} -> {target}")

dependency_model = repository_model(ROOT)
errors.extend(dependency_model["errors"])

result = {
    "date": "2026-09-03",
    "review": "PHASE_B_REQUIREMENTS_REVALIDATION_V2",
    "status": "PASS" if not errors else "FAIL",
    "dependency_model": {key: value for key, value in dependency_model.items() if key != "errors"},
    "checks": {
        "issues": len(issue_files),
        "sprints": len(sprint_files),
        "adrs": len(adr_files_all),
        "phase_b_adr_baseline": len(adr_files),
        "functional_requirements": functional_count,
        "nonfunctional_requirements": nonfunctional_count,
        "issue_acceptance_gates": issue_gate_count,
        "sprint_acceptance_gates": sprint_gate_count,
        "acceptance_matrix_rows": len(criterion_matrix),
        "issue_dependency_rows": len(dependency_matrix),
        "explicit_issue_dependency_edges": sum(len(v) for v in issue_graph.values()),
        "sprint_dependency_cycles": len(sprint_cycles),
        "issue_dependency_cycles": len(issue_cycles),
        "normative_truncations": sum(
            1
            for path in issue_files
            for item in checklist(section(path.read_text(encoding="utf-8"), "Escopo funcional verificável"))
            if "…" in item
        ),
        "historical_source_truncations": source_path.read_text(encoding="utf-8").count("…"),
        "workflow_states_canonical": job_states == canonical_states and attempt_states == canonical_states,
        "source_hash_preserved": source_hash == expected_source_hash,
        "findings_resolved": 19,
        "errors": len(errors),
    },
    "errors": errors,
}
(AUDIT / "phase-b-validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
sys.exit(0 if not errors else 1)
