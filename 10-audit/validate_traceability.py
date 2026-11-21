#!/usr/bin/env python3
"""Build and validate the ADR-contract-sprint-issue traceability matrix.

The matrix ADR_CONTRACT_SPRINT_ISSUE_MATRIX.csv is derived from the canonical
Phase B/C/D matrices. This validator checks bidirectional coverage, reports
orphans and broken links, and detects drift between the matrix and its sources.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "10-audit/"
MATRIX = "ADR_CONTRACT_SPRINT_ISSUE_MATRIX.csv"
COLUMNS = ["relationship", "adr_id", "contract_path", "sprint", "issue_id", "sources"]
ADR_ISSUE = "ADR_ISSUE_SPRINT"
ADR_CONTRACT = "ADR_CONTRACT"
SRC_B_ISSUE = "PHASE_B_ISSUE_MATRIX"
SRC_D_ADR = "PHASE_D_ADR_MATRIX"
SRC_CONTRACT = "PHASE_C_CONTRACT_CONTEXT_MATRIX"
SRC_DOC = "CONTRACT_DOCUMENT_REFERENCE"
SRC_SCOPE = "OWNER_CONTEXT_SCOPE"
ADR_RE = re.compile(r"\bADR-\d{3}\b")
ID_RE = re.compile(r"\b[A-Z]+-\d{4}\b")


def read_csv(root: Path, name: str) -> list[dict[str, str]]:
    with (root / AUDIT / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def split(value: str, sep: str = ";") -> list[str]:
    return [item.strip() for item in value.split(sep) if item.strip()]


def derive(root: Path) -> tuple[list[dict[str, str]], list[str]]:
    """Return the matrix rows derived from the sources and the errors found."""
    errors: list[str] = []
    adr_rows = read_csv(root, SRC_D_ADR + ".csv")
    adr_ids = {row["adr_id"] for row in adr_rows}
    scope = {row["adr_id"]: row["scope"] for row in adr_rows}
    for name, column in (
        ("PHASE_B_ADR_MATRIX.csv", "adr_id"),
        ("PHASE_C_ADR_CONTEXT_MATRIX.csv", "adr"),
    ):
        for row in read_csv(root, name):
            if row[column] not in adr_ids:
                errors.append(f"broken link: {name} ADR {row[column]} absent from {SRC_D_ADR}")
    sprint_ids = {row["sprint"] for row in read_csv(root, "PHASE_B_SPRINT_MATRIX.csv")}
    issues = read_csv(root, SRC_B_ISSUE + ".csv")
    issue_ids = {row["issue_id"] for row in issues}
    edges: dict[tuple[str, str], set[str]] = {}
    for row in issues:
        for adr in split(row["applicable_adrs"]):
            edges.setdefault((adr, row["issue_id"]), set()).add(SRC_B_ISSUE)
    for row in adr_rows:
        for issue in ID_RE.findall(row["issues"]):
            edges.setdefault((row["adr_id"], issue), set()).add(SRC_D_ADR)
    matrix: list[dict[str, str]] = []
    sprints_of = {row["issue_id"]: split(row["sprints"]) for row in issues}
    for (adr, issue), sources in sorted(edges.items()):
        if adr not in adr_ids:
            errors.append(f"broken link: {issue} cites unknown {adr}")
            continue
        if issue not in issue_ids:
            errors.append(f"broken link: {adr} cites unknown issue {issue}")
            continue
        for sprint in sprints_of[issue]:
            if sprint not in sprint_ids:
                errors.append(f"broken link: {issue} cites unknown sprint {sprint}")
            matrix.append(_row(ADR_ISSUE, adr, "", sprint, issue, sources))
    for issue in sorted(issue_ids):
        if not any(i == issue for (_, i) in edges):
            errors.append(f"orphan issue without upstream ADR: {issue}")
    for adr in sorted(adr_ids):
        if not any(a == adr for (a, _) in edges):
            errors.append(f"orphan ADR without downstream issue: {adr}")
    used_sprints = {s for ss in sprints_of.values() for s in ss}
    for sprint in sorted(sprint_ids - used_sprints):
        errors.append(f"orphan sprint without issue: {sprint}")
    contracts: dict[str, str] = {}
    for row in read_csv(root, SRC_CONTRACT + ".csv"):
        contracts.setdefault(row["source_path"], row["owner_context"])
    for path, owner in sorted(contracts.items()):
        doc = root / path
        links: dict[str, set[str]] = {}
        if not doc.is_file():
            errors.append(f"broken link: contract file missing: {path}")
        else:
            for adr in ADR_RE.findall(doc.read_text(encoding="utf-8")):
                if adr in adr_ids:
                    links.setdefault(adr, set()).add(SRC_DOC)
                else:
                    errors.append(f"broken link: {path} cites unknown {adr}")
        if not links:
            for adr, adr_scope in scope.items():
                if adr_scope == owner:
                    links.setdefault(adr, set()).add(SRC_SCOPE)
        if not links:
            errors.append(f"orphan contract without ADR: {path}")
        for adr, sources in sorted(links.items()):
            matrix.append(_row(ADR_CONTRACT, adr, path, "", "", sources | {SRC_CONTRACT}))
    return matrix, errors


def _row(rel: str, adr: str, contract: str, sprint: str, issue: str, sources: set[str]) -> dict[str, str]:
    return {
        "relationship": rel,
        "adr_id": adr,
        "contract_path": contract,
        "sprint": sprint,
        "issue_id": issue,
        "sources": ";".join(sorted(sources)),
    }


def render(rows: list[dict[str, str]]) -> str:
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()


def compare(root: Path, derived: list[dict[str, str]]) -> list[str]:
    path = root / AUDIT / MATRIX
    if not path.is_file():
        return [f"matrix missing: {AUDIT}{MATRIX}"]
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        current = list(reader)
        header = reader.fieldnames or []
    errors = [f"matrix column missing: {c}" for c in COLUMNS if c not in header]
    key = [tuple(r.get(c, "") for c in COLUMNS) for r in current]
    want = [tuple(r[c] for c in COLUMNS) for r in derived]
    if len(set(key)) != len(key):
        errors.append("matrix has duplicate rows")
    if set(key) != set(want):
        errors.append(
            f"matrix drift: {len(set(want) - set(key))} missing, {len(set(key) - set(want))} stale rows"
        )
    return errors


def validate(root: Path = ROOT, update: bool = False) -> dict[str, object]:
    derived, errors = derive(root)
    if update:
        (root / AUDIT / MATRIX).write_text(render(derived), encoding="utf-8", newline="")
    errors.extend(compare(root, derived))
    return {
        "status": "FAIL" if errors else "PASS",
        "matrix_rows": len(derived),
        "adr_issue_rows": sum(r["relationship"] == ADR_ISSUE for r in derived),
        "adr_contract_rows": sum(r["relationship"] == ADR_CONTRACT for r in derived),
        "errors": errors,
    }


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate without writes (default)")
    parser.add_argument("--update", action="store_true", help="regenerate the matrix from sources")
    parser.add_argument("--root", type=Path, default=ROOT, help="repository root")
    args = parser.parse_args(arguments)
    if args.check and args.update:
        parser.error("--check and --update are mutually exclusive")
    result = validate(args.root, update=args.update)
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
