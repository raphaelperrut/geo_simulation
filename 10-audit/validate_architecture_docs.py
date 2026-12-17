#!/usr/bin/env python3
"""Architecture documentation doctor and idempotent derived-record sync.

``--check`` (default) validates links, counts, IDs, statuses and checksums and
fails when derived audit records or occurrence briefs diverge from their sources.
``--sync`` regenerates them. Edit the canonical sources, then run
``make audit-sync``.
"""

from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import UTC, datetime
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "10-audit/"
CONFIG = "architecture-doctor.json"
FILE_PLAN_MATRIX = "PHASE_F_FILE_PLAN_MATRIX.csv"
B_DEPENDENCY = "PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv"
F_DEPENDENCY = "PHASE_F_DEPENDENCY_MATRIX.csv"
ISSUE_REVIEW = "PHASE_F_ISSUE_REVIEW_MATRIX.csv"
OCCURRENCE_REVIEW = "PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv"
COLLISIONS = "PHASE_F_FILE_COLLISION_REGISTER.csv"
TRACEABILITY = "ADR_CONTRACT_SPRINT_ISSUE_MATRIX.csv"
OCCURRENCE_PY = "occurrence_dependencies.py"
ATTESTATION = "PHASE_F_LEGACY_VALIDATION_ATTESTATION.json"
PHASE_F_JSON = "phase-f-validation.json"
BRIEFS = "08-delivery/briefs"
PROJECT_STATUS = "09-status/PROJECT_STATUS.md"
BRIEF_MARKER = "<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->"
BRIEF_WORD_LIMIT = 300
CSV_FILES = (FILE_PLAN_MATRIX, B_DEPENDENCY, F_DEPENDENCY, ISSUE_REVIEW, OCCURRENCE_REVIEW, COLLISIONS)
PLAN_FIELDS = ("operation", "path", "owner", "existence_state", "plan_category", "runtime_claim")
HEADER_MAP = {
    "categoria": "plan_category",
    "operação": "operation",
    "caminho": "path",
    "owner": "owner",
    "estado": "existence_state",
    "declara runtime?": "runtime_claim",
}
CATEGORIES = ("PHASE_F_ADMIN", "DELIVERY", "EVIDENCE")
ISSUE_ID = re.compile(r"\b[A-Z]+-\d{4}\b")
LINK = re.compile(r"(?<!\!)\[[^\]]*\]\(([^)\s]+)\)")
STATUS_RE = re.compile(r"\*\*Status de implementação:\*\* `(\w+)`([^\n]*)")
ORIGINAL_STATUS_RE = re.compile(r"\*\*Status de implementação original:\*\* `(\w+)`([^\n]*)")
Rows = list[dict[str, str]]


# --------------------------------------------------------------------------- io
def read_text(path: Path) -> str:
    return path.read_bytes().decode("utf-8-sig").replace("\r\n", "\n")


def read_csv(path: Path) -> tuple[list[str], Rows]:
    reader = csv.DictReader(io.StringIO(read_text(path), newline=""))
    rows = list(reader)
    return list(reader.fieldnames or []), rows


def render_csv(header: list[str], rows: Rows) -> bytes:
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header)
    writer.writerows([[row[c] for c in header] for row in rows])
    return out.getvalue().encode("utf-8")


def render_json(payload: object) -> bytes:
    return (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def compact(payload: object) -> str:
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def sha256_text(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def write_atomic(path: Path, data: bytes) -> bool:
    """Write only when bytes differ; os.replace keeps readers consistent."""
    if path.exists() and path.read_bytes() == data:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temp_name = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(data)
        os.replace(temp_name, path)
    except BaseException:
        if os.path.exists(temp_name):
            os.unlink(temp_name)
        raise
    return True


# ----------------------------------------------------------------------- parse
def table_cells(line: str) -> list[str]:
    return [c.strip().strip("`").strip() for c in line.strip().strip("|").split("|")]


def parse_file_plan(text: str) -> dict[str, Rows]:
    """Return ordered plan rows by occurrence id (tolerant to column layout)."""
    result: dict[str, Rows] = {}
    occurrence: str | None = None
    header: list[str | None] | None = None
    for line in text.splitlines():
        heading = re.match(r"### (\S+@\S+)$", line)
        if heading:
            occurrence, header = heading[1], None
            continue
        if not line.startswith("|"):
            header = None
            continue
        cells = table_cells(line)
        if cells and cells[0].lower() == "categoria":
            mapped = [HEADER_MAP.get(c.lower()) for c in cells]
            header = mapped if set(HEADER_MAP.values()) <= set(mapped) else None
            continue
        if header and occurrence and not set(line) <= set("|- "):
            data = {k: v for k, v in zip(header, cells) if k}
            result.setdefault(occurrence, []).append({k: data[k] for k in PLAN_FIELDS + ("plan_category",)})
    return result


def section(text: str, title: str) -> str:
    match = re.search(rf"^#{{2,3}} {re.escape(title)}\n(.*?)(?=^#{{1,3}} |\Z)", text, re.M | re.S)
    return match[1] if match else ""


def issue_dependencies(text: str, issue_id: str) -> list[str] | None:
    body = re.search(r"^## Dependências\n(.*?)(?=^## )", text, re.M | re.S)
    if not body:
        return None
    return sorted(set(ISSUE_ID.findall(body[1])) - {issue_id})


def issue_status(text: str) -> str | None:
    match = STATUS_RE.search(text) or ORIGINAL_STATUS_RE.search(text)
    return match[1] if match else None


def bullet(text: str, label: str) -> str:
    match = re.search(rf"^- \*\*{re.escape(label)}:\*\* (.*)$", text, re.M)
    return match[1].strip() if match else ""


def ticks(value: str) -> list[str]:
    return re.findall(r"`([^`]+)`", value)


def parse_issue(issue_id: str, text: str, plan_text: str, test_text: str) -> dict[str, object]:
    """Extract the fields needed to create derived rows for a new issue."""
    review = text[text.find("<!-- PHASE_F_REVIEW_START -->"):]
    occurrences = []
    for line in section(review, "Sprint e ocorrências").splitlines():
        cells = table_cells(line)
        if len(cells) >= 5 and "@" in cells[0]:
            occurrences.append({"occurrence_id": cells[0], "role": cells[1], "scope": cells[2],
                                "closure": cells[3], "sprint": cells[0].split("@", 1)[1],
                                "status": cells[4].split("`", 1)[0]})
    surfaces = {}
    for line in section(review, "API, Banco, Frontend, Geo e IA").splitlines():
        cells = table_cells(line)
        if len(cells) >= 3 and cells[0] in ("API", "Banco", "Frontend", "Geo", "IA"):
            surfaces[cells[0]] = (cells[1], cells[2])
    ddd = text[text.find("<!-- PHASE_C_DDD_START -->"):]
    primary = ticks(bullet(ddd, "Bounded Context primário")) or ["N/A"]
    transversal = ticks(bullet(ddd, "Escopo transversal"))
    return {
        "title": re.match(r"# \S+ — (.*)", text)[1] if re.match(r"# \S+ — (.*)", text) else issue_id,
        "occurrences": occurrences,
        "surfaces": surfaces,
        "gates": ";".join(ticks(bullet(review, "Gate(s) de sprint"))),
        "primary": transversal[0] if primary == ["N/A"] and transversal else primary[0],
        "secondary": ";".join(ticks(bullet(ddd, "Bounded Contexts impactados"))),
        "classification": (ticks(bullet(ddd, "Classificação")) or [""])[0],
        "reviewers": bullet(review, "Reviewers mínimos"),
        "review_status": (ticks(bullet(review, "Resultado documental")) or ["PASS_DOCUMENTAL_REVALIDATED"])[0],
        "functional": len(set(re.findall(rf"AC-{issue_id}-FR-\d+", test_text))),
        "gate_count": len(set(re.findall(rf"AC-{issue_id}-GATE-\d+", test_text))),
        "plan_text": plan_text,
    }


# -------------------------------------------------------------------- the model
class Repo:
    """In-memory view of sources and derived records under one root."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.audit = root / "10-audit"
        self.config = json.loads(read_text(self.audit / CONFIG))["config"]
        self.headers: dict[str, list[str]] = {}
        self.rows: dict[str, Rows] = {}
        for name in CSV_FILES:
            self.headers[name], self.rows[name] = read_csv(self.audit / name)
        delivery = root / "08-delivery"
        self.issues = {p.stem: read_text(p) for p in sorted((delivery / "issues").glob("*.md"))}
        self.plans = {p.stem: read_text(p) for p in sorted((delivery / "file-plans").glob("*.md"))}
        self.tests = {p.stem: read_text(p) for p in sorted((delivery / "test-plans").glob("*.md"))}

    def clone_rows(self) -> dict[str, Rows]:
        return copy.deepcopy(self.rows)


def reconcile_file_plan(repo: Repo, rows: dict[str, Rows]) -> list[tuple[str, str, str, str]]:
    """Reconcile PHASE_F_FILE_PLAN_MATRIX with file plans; return path renames."""
    unmanaged = set(repo.config["legacy_unmanaged_occurrences"])
    matrix = rows[FILE_PLAN_MATRIX]
    renames: list[tuple[str, str, str, str]] = []
    appended: Rows = []
    for issue_id, text in repo.plans.items():
        for occurrence, plan_rows in parse_file_plan(text).items():
            if occurrence in unmanaged:
                if issue_status(repo.issues[issue_id]) == "DONE":
                    # Keep legacy rows and reconcile explicitly applied modifications.
                    existing_modifications = {
                        row["path"] for row in plan_rows
                        if row["operation"] == "MODIFY_EXISTING" and row["existence_state"] == "EXISTS"
                    }
                    for row in matrix:
                        if (row["occurrence_id"] == occurrence and row["plan_category"] == "DELIVERY"
                                and row["operation"] == "MODIFY_EXISTING"
                                and row["path"] in existing_modifications):
                            row["existence_state"] = "EXISTS"
                continue
            sprint = occurrence.split("@", 1)[1]
            wanted = [{"occurrence_id": occurrence, "issue_id": issue_id, "sprint": sprint, **r} for r in plan_rows]
            positions = [i for i, r in enumerate(matrix) if r["occurrence_id"] == occurrence]
            current = [matrix[i] for i in positions]
            # exact multiset match first, then same path, then same category (rename)
            todo_wanted = list(range(len(wanted)))
            todo_rows = list(range(len(current)))
            for stage in ("exact", "path", "category"):
                for w in list(todo_wanted):
                    for c in list(todo_rows):
                        if stage == "exact":
                            ok = all(wanted[w][k] == current[c][k] for k in PLAN_FIELDS)
                        elif stage == "path":
                            ok = wanted[w]["path"] == current[c]["path"]
                        else:
                            ok = wanted[w]["plan_category"] == current[c]["plan_category"]
                        if ok:
                            old_path = current[c]["path"]
                            for key in PLAN_FIELDS:
                                matrix[positions[c]][key] = wanted[w][key]
                            if old_path != wanted[w]["path"]:
                                renames.append((occurrence, old_path, wanted[w]["path"], wanted[w]["plan_category"]))
                            todo_wanted.remove(w)
                            todo_rows.remove(c)
                            break
            drop = {positions[c] for c in todo_rows}
            if drop:
                matrix[:] = [r for i, r in enumerate(matrix) if i not in drop]
            appended.extend(wanted[w] for w in todo_wanted)
    matrix.extend(appended)
    reconcile_collisions(rows, renames)
    return renames


def reconcile_collisions(rows: dict[str, Rows], renames: list[tuple[str, str, str, str]]) -> None:
    """Move collision rows to renamed paths, keeping every issue id (never delete)."""
    delivery = Counter(r["path"] for r in rows[FILE_PLAN_MATRIX] if r["plan_category"] == "DELIVERY")
    for occurrence, old, new, category in renames:
        if category != "DELIVERY" or delivery[old] > 1:
            continue
        for row in rows[COLLISIONS]:
            if row["path"] == old and occurrence in row["occurrence_ids"].split(";"):
                row["path"] = new


def sync_planned_collisions(repo: Repo, rows: dict[str, Rows]) -> None:
    """Rebuild shared DELIVERY paths explicitly reconciled in a file plan."""
    resolutions = {}
    for plan in repo.plans.values():
        for line in section(plan, "Colisões reconciliadas").splitlines():
            cells = table_cells(line)
            if len(cells) == 3 and cells[0].startswith("/"):
                resolutions[cells[0]] = (cells[1], cells[2])
    if not resolutions:
        return

    collisions = rows[COLLISIONS]
    by_path = {row["path"]: row for row in collisions}
    next_id = max((int(row["collision_id"].split("-")[-1]) for row in collisions), default=0) + 1
    edges = {(row["issue_id"], row["depends_on"]): row["dependency_type"]
             for row in rows[F_DEPENDENCY] if row["blocking"] == "YES"}
    for path, (owner, resolution) in sorted(resolutions.items()):
        participants = sorted({(row["occurrence_id"], row["issue_id"], row["sprint"])
                               for row in rows[FILE_PLAN_MATRIX]
                               if row["plan_category"] == "DELIVERY" and row["path"] == path})
        if len(participants) < 2:
            continue
        pair_list = [(sprint, left, right) for (_, left, sprint), (_, right, other_sprint)
                     in combinations(participants, 2) if sprint == other_sprint]
        evidence = {f"{a}->{b}[{edges[a, b]}]" for _, left, right in pair_list
                    for a, b in ((left, right), (right, left)) if (a, b) in edges}
        issues = sorted({issue for _, issue, _ in participants})
        sprints = sorted({sprint for _, _, sprint in participants})
        if len(sprints) == 1:
            classification = "SERIALIZED_SAME_SPRINT"
        elif pair_list:
            classification = "MIXED_SERIALIZED_AND_SEQUENTIAL_REUSE"
        elif len(issues) == 1:
            classification = "MULTI_SPRINT_SAME_ISSUE"
        else:
            classification = "SEQUENTIAL_REUSE"
        row = by_path.get(path)
        if row is None:
            row = {"collision_id": f"FCR-{next_id:03d}", "path": path}
            collisions.append(row)
            next_id += 1
        row.update(
            occurrence_ids=";".join(occurrence for occurrence, _, _ in participants),
            issue_ids=";".join(issues), sprints=";".join(sprints), classification=classification,
            same_sprint_pairs=";".join(f"{sprint}:{left}<->{right}" for sprint, left, right in sorted(pair_list)),
            dependency_evidence=";".join(sorted(evidence)), serialization_owner=owner,
            resolution=resolution, status="RESOLVED",
        )


def sync_dependencies(repo: Repo, rows: dict[str, Rows]) -> None:
    """Align Phase B normative dependency ids with issue documents; add new issues."""
    file_rows = rows[FILE_PLAN_MATRIX]

    def requirement(dep: str, issue: str, sprint: str) -> dict[str, object]:
        occ = next((r for r in rows[OCCURRENCE_REVIEW] if r["issue_id"] == dep and r["closure_authority"] == "YES"), None)
        dep_occ = occ["occurrence_id"] if occ else f"{dep}@{sprint}"
        paths = lambda cat: [r["path"] for r in file_rows if r["occurrence_id"] == dep_occ and r["plan_category"] == cat]  # noqa: E731
        return {"depends_on": dep, "blocked_occurrence": f"{issue}@{sprint}", "required_blocker_occurrence": dep_occ,
                "dependency_mode": "ISSUE_CLOSURE", "required_capability": occ["occurrence_scope"] if occ else "",
                "required_artifact": paths("DELIVERY"), "satisfaction_evidence": paths("EVIDENCE"),
                "native_projectable": "YES"}

    for issue_id, text in repo.issues.items():
        deps = issue_dependencies(text, issue_id)
        if deps is None or issue_id not in repo.plans or issue_id not in repo.tests:
            continue
        info = parse_issue(issue_id, text, repo.plans[issue_id], repo.tests[issue_id])
        occurrences = info["occurrences"]
        if not occurrences:
            continue
        sprint = occurrences[0]["sprint"]  # type: ignore[index]
        b_row = next((r for r in rows[B_DEPENDENCY] if r["issue_id"] == issue_id), None)
        existing: dict[str, dict[str, object]] = {}
        if b_row:
            existing = {e["depends_on"]: e for e in json.loads(b_row["dependency_requirements"] or "[]")}
        reqs = [existing.get(d) or requirement(d, issue_id, sprint) for d in deps]
        if b_row is None:
            b_row = {"issue_id": issue_id, "sprints": sprint, "explicit_issue_dependencies": "",
                     "explicit_dependency_count": "0", "inherited_sprint_gates": info["gates"],
                     "dependency_basis": "EXPLICIT_AND_SPRINT_GATE" if deps else "SPRINT_GATE",
                     "unknown_dependency": "NO", "cycle_status": "NO", "dependency_requirements": "[]"}
            rows[B_DEPENDENCY].append(b_row)
        if sorted(filter(None, b_row["explicit_issue_dependencies"].split(";"))) != deps:
            b_row["explicit_issue_dependencies"] = ";".join(deps)
            b_row["explicit_dependency_count"] = str(len(deps))
            b_row["dependency_requirements"] = compact(reqs)
        ensure_issue_rows(repo, rows, issue_id, info, deps, b_row["dependency_requirements"])
        # normative F dependency rows: add missing, drop removed
        have = {r["depends_on"] for r in rows[F_DEPENDENCY] if r["issue_id"] == issue_id and r["dependency_type"] == "PHASE_B_NORMATIVE"}
        rows[F_DEPENDENCY][:] = [r for r in rows[F_DEPENDENCY] if not (
            r["issue_id"] == issue_id and r["dependency_type"] == "PHASE_B_NORMATIVE" and r["depends_on"] not in deps)]
        for dep, req in zip(deps, reqs):
            if dep not in have:
                rows[F_DEPENDENCY].append({"issue_id": issue_id, "depends_on": dep, "dependency_type": "PHASE_B_NORMATIVE",
                                           "basis": "PHASE_B_ISSUE_DEPENDENCY_MATRIX", "blocking": "YES",
                                           "requirements": compact([req]), "native_projectable": "YES"})

    delivery_paths = {
        (row["occurrence_id"], row["path"]) for row in file_rows if row["plan_category"] == "DELIVERY"
    }
    replacements = {}
    for plan in repo.plans.values():
        for line in section(plan, "Substituições de artefatos em dependências derivadas").splitlines():
            cells = table_cells(line)
            if len(cells) != 3 or not cells[1].startswith("/"):
                continue
            occurrence, previous, replacement = cells
            key = occurrence, previous
            if key in replacements or key in delivery_paths or (occurrence, replacement) not in delivery_paths:
                raise ValueError(f"invalid delivery replacement for {occurrence}: {previous} -> {replacement}")
            replacements[key] = replacement

    if replacements:
        for row in rows[ISSUE_REVIEW]:
            replace_dependency_artifacts(row, "derived_dependency_requirements", replacements)
        for row in rows[OCCURRENCE_REVIEW]:
            replace_dependency_artifacts(row, "dependency_requirements", replacements)
        for row in rows[F_DEPENDENCY]:
            if row["dependency_type"] == "PHASE_F_DERIVED_EXECUTION":
                replace_dependency_artifacts(row, "requirements", replacements)


def replace_dependency_artifacts(
    row: dict[str, str], field: str, replacements: dict[tuple[str, str], str]
) -> None:
    requirements = json.loads(row[field] or "[]")
    original = copy.deepcopy(requirements)
    for requirement in requirements:
        occurrence = requirement["required_blocker_occurrence"]
        requirement["required_artifact"] = [
            replacements.get((occurrence, path), path) for path in requirement["required_artifact"]
        ]
    if requirements != original:
        row[field] = compact(requirements)


def ensure_issue_rows(repo: Repo, rows: dict[str, Rows], issue_id: str, info: dict[str, object],
                      deps: list[str], requirements: str) -> None:
    text = repo.issues[issue_id]
    status = issue_status(text) or "NOT_STARTED"
    surfaces: dict[str, tuple[str, str]] = info["surfaces"]  # type: ignore[assignment]
    mode = {k: surfaces.get(k, ("N/A", ""))[0] for k in ("API", "Banco", "Frontend", "Geo", "IA")}
    occurrences = info["occurrences"]
    sprints = ";".join(o["sprint"] for o in occurrences)  # type: ignore[index]
    issue_row = next((r for r in rows[ISSUE_REVIEW] if r["issue_id"] == issue_id), None)
    if issue_row is None:
        values = {
            "issue_id": issue_id, "title": info["title"], "sprints": sprints, "occurrence_count": str(len(occurrences)),  # type: ignore[arg-type]
            "phase_b_explicit_dependencies": ";".join(deps), "phase_f_derived_dependencies": "",
            "sprint_gates": info["gates"], "primary_context": info["primary"], "secondary_contexts": info["secondary"],
            "classification": info["classification"], "file_plan": f"08-delivery/file-plans/{issue_id}.md",
            "test_plan": f"08-delivery/test-plans/{issue_id}.md", "functional_requirement_count": str(info["functional"]),
            "issue_gate_count": str(info["gate_count"]),
            "canonical_issue_criteria_count": str(int(info["functional"]) + int(info["gate_count"])),  # type: ignore[call-overload]
            "api_mode": mode["API"], "database_mode": mode["Banco"], "frontend_mode": mode["Frontend"],
            "geo_mode": mode["Geo"], "ai_mode": mode["IA"], "v1_binary_surface_cells_amended": "",
            "reviewers": info["reviewers"], "implementation_status": status, "phase_f_review_status": info["review_status"],
            "source_file": f"08-delivery/issues/{issue_id}.md", "dependency_requirements": requirements,
            "derived_dependency_requirements": "[]",
        }
        rows[ISSUE_REVIEW].append({k: str(values.get(k, "")) for k in repo.headers[ISSUE_REVIEW]})
        issue_row = rows[ISSUE_REVIEW][-1]
    issue_row["implementation_status"] = status
    if sorted(filter(None, issue_row["phase_b_explicit_dependencies"].split(";"))) != deps:
        issue_row["phase_b_explicit_dependencies"] = ";".join(deps)
        issue_row["dependency_requirements"] = requirements
    for occ in occurrences:  # type: ignore[attr-defined]
        occ_id = occ["occurrence_id"]
        row = next((r for r in rows[OCCURRENCE_REVIEW] if r["occurrence_id"] == occ_id), None)
        if row is None:
            values = {
                "occurrence_id": occ_id, "issue_id": issue_id, "sprint": occ["sprint"], "title": info["title"],
                "role": occ["role"], "occurrence_scope": occ["scope"], "closure_authority": occ["closure"],
                "phase_b_explicit_dependencies": ";".join(deps), "phase_f_derived_dependencies": "",
                "sprint_gate": info["gates"], "api_mode": mode["API"], "database_mode": mode["Banco"],
                "frontend_mode": mode["Frontend"], "geo_mode": mode["Geo"], "ai_mode": mode["IA"],
                "file_plan": f"08-delivery/file-plans/{issue_id}.md", "test_plan": f"08-delivery/test-plans/{issue_id}.md",
                "reviewers": info["reviewers"], "implementation_status": "NOT_STARTED",
                "review_status": info["review_status"], "dependency_requirements": requirements,
            }
            rows[OCCURRENCE_REVIEW].append({k: str(values.get(k, "")) for k in repo.headers[OCCURRENCE_REVIEW]})
        elif sorted(filter(None, row["phase_b_explicit_dependencies"].split(";"))) != deps:
            row["phase_b_explicit_dependencies"] = ";".join(deps)
            row["dependency_requirements"] = requirements


def sync_status(repo: Repo, rows: dict[str, Rows]) -> None:
    """Use the issue status for a singleton and the occurrence table for partial deliveries."""
    occurrence_rows = {r["occurrence_id"]: r for r in rows[OCCURRENCE_REVIEW]}
    for row in rows[ISSUE_REVIEW]:
        issue_id = row["issue_id"]
        text = repo.issues.get(issue_id)
        status = issue_status(text) if text else None
        if text:
            info = parse_issue(issue_id, text, repo.plans[issue_id], repo.tests[issue_id])
            occurrences = info["occurrences"]
            # A web slice may be delivered after the API in the same occurrence.
            if len(occurrences) == 1 and "Frontend" in info["surfaces"]:
                frontend = info["surfaces"]["Frontend"][0]
                row["frontend_mode"] = frontend
                occurrence_rows[occurrences[0]["occurrence_id"]]["frontend_mode"] = frontend
            for occurrence in occurrences:
                occurrence_row = occurrence_rows[occurrence["occurrence_id"]]
                if len(occurrences) == 1 and occurrence["closure"] in {"YES", "NO"}:
                    occurrence_row["closure_authority"] = occurrence["closure"]
                occurrence_row["implementation_status"] = (
                    status if len(occurrences) == 1 and status else occurrence["status"]
                )
        if status:
            row["implementation_status"] = status


# ---------------------------------------------------------------- derived plan
def counts(rows: dict[str, Rows]) -> dict[str, int]:
    file_rows = rows[FILE_PLAN_MATRIX]
    by_cat = Counter(r["plan_category"] for r in file_rows)
    collisions = rows[COLLISIONS]
    normative = [r for r in rows[F_DEPENDENCY] if r["dependency_type"] == "PHASE_B_NORMATIVE"]
    return {
        "file_plan_rows": len(file_rows),
        "phase_f_admin_rows": by_cat["PHASE_F_ADMIN"],
        "delivery_items": by_cat["DELIVERY"],
        "evidence_rows": by_cat["EVIDENCE"],
        "file_collision_paths": len(collisions),
        "resolved_file_collisions": sum(r["status"] == "RESOLVED" for r in collisions),
        "unique_issues": len(rows[ISSUE_REVIEW]),
        "issue_occurrences": len(rows[OCCURRENCE_REVIEW]),
        "dependency_edges": len(rows[F_DEPENDENCY]),
        "normative_relations": len(normative),
    }


def brief_commands(text: str, headings: tuple[str, ...]) -> list[str]:
    """Read inline and fenced command snippets from verification sections."""
    prefix = re.compile(
        r"^(?:make|pytest|unittest|pnpm|corepack|uv|python|\.venv/(?:bin/python|Scripts/python\.exe)"
        r"|git|alembic|ruff|mypy)\s+\S"
    )
    snippets = []
    for heading in headings:
        body = section(text, heading)
        for index, part in enumerate(re.split(r"```[^\n]*\n(.*?)^```", body, flags=re.M | re.S)):
            if index % 2:
                snippets.extend(re.sub(r"[ `\\]+\n[ \t]+", " ", part).splitlines())
            else:
                snippets.extend(ticks(part))
    return list(dict.fromkeys(snippet.strip() for snippet in snippets if prefix.match(snippet.strip())))


def verification_commands(repo: Repo, occurrence: dict[str, str]) -> str:
    test = repo.tests[occurrence["issue_id"]]
    headings = tuple(re.findall(
        r"^## ((?:Perfis de execução|Seletores de execução|Comandos aplicáveis|Comandos obrigatórios"
        r"|Superfícies e comandos reais|Verificações Python localizadas)[^\n]*)$",
        test, re.M,
    ))
    commands = brief_commands(test, headings)
    if commands:
        return "Comandos do plano · " + ", ".join(f"`{command}`" for command in commands)
    _, sprints = read_csv(repo.audit / "PHASE_B_SPRINT_MATRIX.csv")
    sprint = next(row["file"] for row in sprints if row["sprint"] == occurrence["sprint"])
    dossier = repo.root / "08-delivery" / "sprints" / sprint
    if dossier.is_file():
        commands = brief_commands(read_text(dossier), ("Validação obrigatória",))
    if commands:
        return "Comandos do sprint · " + ", ".join(f"`{command}`" for command in commands)
    return "Comandos · Consulte os perfis no plano de testes."


def brief_criterion(text: str, limit: int) -> str:
    words = text.split()
    if len(words) <= limit:
        return " ".join(words)
    excerpt = " ".join(words[:limit])
    if excerpt.count("`") % 2:
        excerpt = excerpt.rsplit("`", 1)[0].rstrip()
    return f"{excerpt}…"


def derive_briefs(repo: Repo, rows: dict[str, Rows]) -> dict[str, bytes]:
    """Project the reconciled occurrence model and its canonical sources to Markdown."""
    _, criteria = read_csv(repo.audit / "PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv")
    issue_criteria = defaultdict(list)
    for criterion in criteria:
        if criterion["level"] == "ISSUE":
            issue_criteria[criterion["owner_id"]].append(criterion)
    _, issue_matrix = read_csv(repo.audit / "PHASE_B_ISSUE_MATRIX.csv")
    objectives = {row["issue_id"]: row["objective"] for row in issue_matrix}
    paths = defaultdict(list)
    for row in rows[FILE_PLAN_MATRIX]:
        paths[row["occurrence_id"]].append(row)
    occurrence_counts = Counter(row["issue_id"] for row in rows[OCCURRENCE_REVIEW])
    briefs = {}
    for occurrence in rows[OCCURRENCE_REVIEW]:
        issue, identity = occurrence["issue_id"], occurrence["occurrence_id"]
        spec = repo.issues[issue]
        objective_heading = re.search(r"^## (Objetivo[^\n]*)$", spec, re.M)
        objective = section(spec, objective_heading[1]).strip() if objective_heading else objectives[issue]
        prerequisites = json.loads(occurrence["dependency_requirements"] or "[]")
        dependencies = ", ".join(
            f"`{r['required_blocker_occurrence']}` (`{r['dependency_mode']}`)" for r in prerequisites
        )
        groups = defaultdict(list)
        for row in paths[identity]:
            groups[row["operation"], row["owner"]].append(f"`{row['path']}`")

        multiple = occurrence_counts[issue] > 1
        status = occurrence["implementation_status"]
        spec_status = issue_status(spec)
        lines = [
            BRIEF_MARKER, "", f"# {identity}", "", objective, "",
            f"Papel `{occurrence['role']}` · closure_authority=`{occurrence['closure_authority']}`"
            f" · Status `{status}`",
        ]
        if multiple and spec_status and spec_status != status:
            lines[-1] += f" · Issue `{spec_status}`"
        scope = occurrence["occurrence_scope"]
        if multiple and scope.split() != objective.split():
            lines.extend(("", f"Escopo da ocorrência · {scope}"))
        if objective_heading and objective_heading[1] == "Objetivo literal" and re.search(
            r"^## Objetivo normativo", spec, re.M
        ):
            lines.extend(("", "Consulte o objetivo normativo na spec."))
        lines.extend((
            "", f"Dependências diretas · {dependencies or 'Nenhuma'}",
            f"Gate de sprint · `{occurrence['sprint_gate']}`", "", "## Paths autorizados", "",
        ))
        lines.extend(
            f"- `{operation}` · {owner} · {', '.join(group)}"
            for (operation, owner), group in groups.items()
        )
        lines.extend(("", "## Verificação", ""))
        applicable = {
            criterion["criterion_id"]: criterion["criterion_text"] for criterion in issue_criteria[issue]
            if occurrence["sprint"] in criterion["sprint_ids"].split(";")
        }
        objective_words = objective.removeprefix("- ").split()
        for criterion, text in applicable.items():
            body = re.sub(r"^\*\*Sprint [^:]+:\*\*\s*", "", text)
            if body.removeprefix("- ").split() == objective_words:
                applicable[criterion] = "Conforme o objetivo acima."
        suffix = [
            "", verification_commands(repo, occurrence), "",
            f"[Spec](../issues/{issue}.md) · [File plan](../file-plans/{issue}.md)"
            f" · [Test plan](../test-plans/{issue}.md)",
        ]
        if not applicable:
            lines.append("Consulte o gate da ocorrência no plano de testes.")
        for limit in range(18, 0, -1):
            excerpts = [
                f"- `{criterion}` · {brief_criterion(text, limit)}"
                for criterion, text in applicable.items()
            ]
            content = "\n".join([*lines, *excerpts, *suffix, ""])
            if len(content.split()) <= BRIEF_WORD_LIMIT:
                break
        else:
            raise ValueError(f"{identity}: brief exceeds {BRIEF_WORD_LIMIT} words")
        briefs[f"{BRIEFS}/{identity}.md"] = content.encode("utf-8")
    return briefs


def render_project_status(repo: Repo, rows: dict[str, Rows]) -> bytes:
    """Summarize versioned implementation records and retain the original gate baseline."""
    issues = Counter(row["implementation_status"] for row in rows[ISSUE_REVIEW])
    occurrences = rows[OCCURRENCE_REVIEW]
    by_sprint: dict[str, Rows] = defaultdict(list)
    for row in occurrences:
        by_sprint[row["sprint"]].append(row)
    done = sum(row["implementation_status"] == "DONE" for row in occurrences)
    manifest = json.loads(read_text(repo.root / "manifest.json"))
    _, criteria = read_csv(repo.audit / "PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv")
    lines = [
        BRIEF_MARKER, "", "# Estado do projeto", "",
        "## Implementação registrada nas specs", "",
        f"- **Issues com status `DONE`:** {issues['DONE']}/{len(rows[ISSUE_REVIEW])}.",
        f"- **Ocorrências com status `DONE`:** {done}/{len(occurrences)}.",
        "- Issues excepcionais sem sprint ficam fora destas contagens.",
        "- Uma issue com entregas parciais pode ter ocorrências com status diferentes.",
        "  A autoridade de encerramento consta na matriz de ocorrências.",
        "",
        "[Índice de sprints](../08-delivery/SPRINT_INDEX.md) · "
        "[Matriz de ocorrências](../10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv) · "
        "[Matriz de issues](../10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv)",
        "", "| Sprint | Ocorrências `DONE` / total | Ocorrências `DONE` |",
        "| --- | ---: | --- |",
    ]
    for sprint in sorted(by_sprint, key=lambda value: (
        not value.startswith("A"), tuple(map(int, value.removeprefix("A").split(".")))
    )):
        sprint_rows = by_sprint[sprint]
        completed = sorted(row["occurrence_id"] for row in sprint_rows if row["implementation_status"] == "DONE")
        links = ", ".join(f"[`{identity}`](../{BRIEFS}/{identity}.md)" for identity in completed)
        lines.append(f"| {sprint} | {len(completed)}/{len(sprint_rows)} | {links or '—'} |")
    lines.extend((
        "", "## Histórico da revisão documental A–G", "",
        "Os rótulos abaixo registram o estado na conclusão da revisão A–G, antes da implementação. "
        "As tabelas acima refletem o progresso registrado nas specs. "
        "A promoção segue os [gates de liberação](../06-quality/RELEASE_GATES.md).",
        "",
        "- **REQUIREMENTS_REVIEW:** `COMPLETE / REVALIDATED / APPROVED`",
        "- **Requirement findings:** `19/19 RESOLVED_DOCUMENTALLY`",
        f"- **Acceptance rows reviewed:** `{len(criteria)}`",
        "- **SPECIFICATIONS:** `COMPLETE / REVALIDATED / APPROVED`",
        f"- **FOUNDATION_IMPLEMENTATION:** `{manifest['foundation_implementation']}`",
        f"- **PRODUCT_IMPLEMENTATION:** `{manifest['product_implementation']}`",
        f"- **A0_EXIT:** `{manifest['a0_exit']}`",
        f"- **PILOT_LAUNCH:** `{manifest['pilot_launch']}`",
        f"- **PRODUCTION_READINESS:** `{manifest['production_readiness']}`",
        "",
    ))
    return "\n".join(lines).encode("utf-8")


def derive(repo: Repo) -> dict[str, bytes]:
    """Return the bytes every derived record must have (pure; no writes)."""
    rows = repo.clone_rows()
    reconcile_file_plan(repo, rows)
    sync_dependencies(repo, rows)
    sync_planned_collisions(repo, rows)
    sync_status(repo, rows)
    out: dict[str, bytes] = {}
    for name in CSV_FILES:
        if name == COLLISIONS:
            out[name] = render_collisions(repo, rows[name])
        else:
            out[name] = render_csv(repo.headers[name], rows[name])
    totals = counts(rows)

    py_path = repo.audit / OCCURRENCE_PY
    source = read_text(py_path)
    pattern = re.compile(r'(len\(file_rows\) != )\d+( or Counter\(r\["plan_category"\] for r in file_rows\) != Counter\(\s*'
                         r'PHASE_F_ADMIN=)\d+(, DELIVERY=)\d+(, EVIDENCE=)\d+')
    new_source = pattern.sub(lambda m: f'{m[1]}{totals["file_plan_rows"]}{m[2]}{totals["phase_f_admin_rows"]}{m[3]}'
                             f'{totals["delivery_items"]}{m[4]}{totals["evidence_rows"]}', source)
    out[OCCURRENCE_PY] = new_source.encode("utf-8") if new_source != source else py_path.read_bytes()

    phase_f = json.loads(read_text(repo.audit / PHASE_F_JSON))
    for key in ("file_plan_rows", "delivery_items", "file_collision_paths", "resolved_file_collisions",
                "unique_issues", "issue_occurrences", "dependency_edges"):
        phase_f[key] = totals[key]
    phase_f["dependency_model"]["normative_relations"] = totals["normative_relations"]
    out[PHASE_F_JSON] = render_json(phase_f)

    attestation = json.loads(read_text(repo.audit / ATTESTATION))
    script_hash = hashlib.sha256(out[OCCURRENCE_PY].replace(b"\r\n", b"\n")).hexdigest()
    attestation["validators"]["validate_phase_b.py"]["dependency_scripts"]["10-audit/occurrence_dependencies.py"] = script_hash
    out[ATTESTATION] = render_json(attestation)

    doctor = json.loads(read_text(repo.audit / CONFIG))
    checksums = {}
    for name in sorted(CSV_FILES) + [OCCURRENCE_PY]:
        checksums[AUDIT + name] = hashlib.sha256(out[name].replace(b"\r\n", b"\n")).hexdigest()
    for name in (TRACEABILITY, "validate_traceability.py"):
        checksums[AUDIT + name] = sha256_text(repo.audit / name)
    doctor["result"] = {"counts": totals, "checksums": dict(sorted(checksums.items()))}
    out[CONFIG] = render_json(doctor)
    return {
        **{AUDIT + name: data for name, data in out.items()},
        **derive_briefs(repo, rows),
        PROJECT_STATUS: render_project_status(repo, rows),
    }


def render_collisions(repo: Repo, rows: Rows) -> bytes:
    """Rewrite only changed collision lines so the legacy byte layout is preserved."""
    original = read_text(repo.audit / COLLISIONS)
    old_rows = repo.rows[COLLISIONS]
    if old_rows == rows:
        return original.encode("utf-8")
    lines = original.splitlines(keepends=True)
    for index, (before, after) in enumerate(zip(old_rows, rows), start=1):
        if before != after:
            out = io.StringIO()
            csv.writer(out, lineterminator="\n").writerow([after[c] for c in repo.headers[COLLISIONS]])
            lines[index] = out.getvalue()
    append = io.StringIO()
    csv.writer(append, lineterminator="\n").writerows(
        [row[c] for c in repo.headers[COLLISIONS]] for row in rows[len(old_rows):]
    )
    lines.append(append.getvalue())
    return "".join(lines).encode("utf-8")


# ----------------------------------------------------------------------- check
def check_links(repo: Repo) -> list[str]:
    errors = []
    root = repo.root
    for entry in repo.config["link_scan"]:
        target = root / entry
        files = sorted(target.glob("*.md")) if target.is_dir() else [target]
        for path in files:
            for link in LINK.findall(read_text(path)):
                if re.match(r"^[a-z][a-z0-9+.-]*:", link) or link.startswith("#"):
                    continue
                if not (path.parent / link.split("#", 1)[0]).exists():
                    errors.append(f"broken link {path.relative_to(root).as_posix()} -> {link}")
    return errors


def check_ids_and_status(repo: Repo) -> list[str]:
    errors = []
    waiver = repo.config["done_markers"]
    occurrence_ids = [r["occurrence_id"] for r in repo.rows[OCCURRENCE_REVIEW]]
    for label, ids in (("occurrence", occurrence_ids), ("issue", [r["issue_id"] for r in repo.rows[ISSUE_REVIEW]]),
                       ("collision", [r["collision_id"] for r in repo.rows[COLLISIONS]])):
        for value, n in Counter(ids).items():
            if n > 1:
                errors.append(f"duplicate {label} id {value}")
    for row in repo.rows[FILE_PLAN_MATRIX]:
        if row["occurrence_id"] != f"{row['issue_id']}@{row['sprint']}" or row["plan_category"] not in CATEGORIES:
            errors.append(f"invalid file plan row id/category {row['occurrence_id']} {row['path']}")
    for issue_id in repo.issues:
        for kind, docs in (("file plan", repo.plans), ("test plan", repo.tests)):
            if issue_id not in docs:
                errors.append(f"{issue_id}: missing {kind}")
    matrix_status = {r["issue_id"]: r["implementation_status"] for r in repo.rows[ISSUE_REVIEW]}
    for issue_id, text in repo.issues.items():
        status = issue_status(text)
        if status and status not in repo.config["allowed_statuses"]:
            errors.append(f"{issue_id}: unknown status {status}")
        if status == "DONE" and issue_id in repo.config["done_requires_waiver_from"]:
            tail = (STATUS_RE.search(text) or ORIGINAL_STATUS_RE.search(text))[2]  # type: ignore[index]
            if not all(marker in tail for marker in waiver):
                errors.append(f"{issue_id}: DONE without waiver/task reference")
        if status and issue_id in matrix_status and matrix_status[issue_id] != status:
            errors.append(f"{issue_id}: status {status} differs from issue review matrix {matrix_status[issue_id]}")
    return errors


def check_counts_and_checksums(repo: Repo) -> list[str]:
    errors = []
    totals = counts(repo.rows)
    doctor = json.loads(read_text(repo.audit / CONFIG)).get("result", {})
    if doctor.get("counts") != totals:
        errors.append("architecture-doctor.json counts differ from derived records")
    phase_f = json.loads(read_text(repo.audit / PHASE_F_JSON))
    for key in ("file_plan_rows", "delivery_items", "file_collision_paths", "resolved_file_collisions"):
        if phase_f.get(key) != totals[key]:
            errors.append(f"phase-f-validation.json {key}={phase_f.get(key)} != {totals[key]}")
    for name, expected in doctor.get("checksums", {}).items():
        path = repo.root / name
        if not path.exists() or sha256_text(path) != expected:
            errors.append(f"checksum mismatch {name}")
    return errors


def check_traceability(repo: Repo) -> list[str]:
    path = repo.audit / "validate_traceability.py"
    if not path.exists() or not (repo.audit / TRACEABILITY).exists():
        return ["missing traceability matrix or validator (FOUND-0053)"]
    spec = importlib.util.spec_from_file_location("validate_traceability_for_doctor", path)
    module = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    sys.modules[spec.name] = module  # type: ignore[union-attr]
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    result = module.validate(repo.root, update=False)
    return [f"traceability: {e}" for e in result["errors"]]


def check(root: Path) -> list[str]:
    repo = Repo(root)
    errors = check_links(repo) + check_ids_and_status(repo) + check_counts_and_checksums(repo) + check_traceability(repo)
    expected = derive(repo)
    for name, data in expected.items():
        path = root / name
        actual = path.read_bytes() if path.is_file() else None
        if actual is not None and name.startswith(AUDIT):
            actual, data = actual.replace(b"\r\n", b"\n"), data.replace(b"\r\n", b"\n")
        if actual != data:
            errors.append(f"derived record out of sync: {name} (run make audit-sync)")
    for path in sorted((root / BRIEFS).glob("*.md")):
        name = path.relative_to(root).as_posix()
        if name not in expected:
            errors.append(f"unexpected occurrence brief: {name}")
    return errors


def sync(root: Path) -> list[str]:
    repo = Repo(root)
    changed = []
    expected = derive(repo)
    for name, data in expected.items():
        if write_atomic(root / name, data):
            changed.append(name)
    attestation_path = repo.audit / ATTESTATION
    attestation = json.loads(read_text(attestation_path))
    for item in attestation["validators"].values():
        script = root / item["script"]
        result = root / item["result"]
        if (
            sha256_text(script) == item["script_sha256"]
            and sha256_text(result) == item["result_sha256"]
        ):
            continue
        subprocess.run([sys.executable, str(script.resolve())], cwd=root, check=True)
        payload = json.loads(read_text(result))
        if payload.get("status") != "PASS" or payload.get("errors"):
            raise ValueError(f"{item['script']} did not produce a passing validation")
        item["script_sha256"] = sha256_text(script)
        item["result_sha256"] = sha256_text(result)
        item["verified_on"] = datetime.now(UTC).date().isoformat()
    if write_atomic(attestation_path, render_json(attestation)):
        name = AUDIT + ATTESTATION
        if name not in changed:
            changed.append(name)
    for path in sorted((root / BRIEFS).glob("*.md")):
        name = path.relative_to(root).as_posix()
        if name not in expected and path.is_file() and read_text(path).startswith(BRIEF_MARKER + "\n"):
            path.unlink()
            changed.append(name)
    return changed


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true", help="validate without writes (default)")
    modes.add_argument("--sync", action="store_true", help="regenerate derived audit records idempotently")
    parser.add_argument("--root", type=Path, default=ROOT, help="repository root")
    args = parser.parse_args(arguments)
    if args.sync:
        changed = sync(args.root)
        print(json.dumps({"mode": "sync", "changed": changed}, ensure_ascii=False, indent=2))
        errors = [e for e in check(args.root) if e.startswith(
            ("broken link", "traceability", "checksum", "duplicate", "unexpected occurrence brief")
        )]
    else:
        errors = check(args.root)
        print(json.dumps({"mode": "check", "status": "FAIL" if errors else "PASS", "errors": errors},
                         ensure_ascii=False, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.exit(main())
