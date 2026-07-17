#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from repository_scan import iter_repository_files, sha256_portable_text

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / '10-audit'
errors: list[str] = []

OBSERVATIONAL_FIELDS = (
    'repository_files',
    'json_files_checked',
    'csv_files_checked',
    'markdown_links_checked',
)

NORMATIVE_FIELDS = (
    'review',
    'status',
    'phase_status',
    'planned_file_rows',
    'duplicate_delivery_paths',
    'collision_register_rows',
    'pseudo_context_paths',
    'final_findings',
    'foundation_implementation',
    'product_implementation',
    'pilot_launch',
    'production_readiness',
    'errors',
)

def fail(message: str) -> None:
    errors.append(message)

def parse_mode(argv: list[str]) -> str:
    parser = argparse.ArgumentParser(
        description='Validate final readiness without mutating the repository by default.'
    )
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--check', action='store_true', help='validate without writing files')
    modes.add_argument('--update', action='store_true', help='update the versioned attestation')
    args = parser.parse_args(argv)
    return 'update' if args.update else 'check'

def normative_projection(payload: dict[str, object]) -> dict[str, object]:
    return {field: payload.get(field) for field in NORMATIVE_FIELDS}

def write_json_lf(path: Path, payload: dict[str, object]) -> None:
    content = json.dumps(payload, ensure_ascii=False, indent=2) + '\n'
    with path.open('w', encoding='utf-8', newline='\n') as file:
        file.write(content)

def csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        data = list(reader)
        if not reader.fieldnames:
            fail(f'CSV without header: {path.relative_to(ROOT)}')
        for i, row in enumerate(data, start=2):
            if None in row:
                fail(f'CSV width mismatch: {path.relative_to(ROOT)}:{i}')
        return data

# Phase validators must all be current PASS documents.
phase_status: dict[str, str] = {}
for letter in 'abcdefg':
    p = AUDIT / f'phase-{letter}-validation.json'
    if not p.is_file():
        fail(f'missing phase validation {p.name}')
        continue
    try:
        payload = json.loads(p.read_text(encoding='utf-8'))
    except Exception as exc:
        fail(f'invalid phase validation JSON {p.name}: {exc}')
        continue
    phase_status[letter.upper()] = payload.get('status', 'MISSING')
    if payload.get('status') != 'PASS' or payload.get('errors'):
        fail(f'phase {letter.upper()} is not clean PASS')

# Every JSON and CSV in the repository must be structurally readable.
json_files = sorted(iter_repository_files(ROOT, '*.json'))
csv_files = sorted(iter_repository_files(ROOT, '*.csv'))
for p in json_files:
    try:
        json.loads(p.read_text(encoding='utf-8-sig'))
    except Exception as exc:
        fail(f'invalid JSON {p.relative_to(ROOT)}: {exc}')
for p in csv_files:
    try:
        csv_rows(p)
    except Exception as exc:
        fail(f'invalid CSV {p.relative_to(ROOT)}: {exc}')

# Local Markdown links must resolve and remain inside the repository.
link_pattern = re.compile(r'(?<!!)\[[^\]]*\]\(([^)]+)\)')
root_abs = ROOT.resolve()
markdown_links_checked = 0
for p in iter_repository_files(ROOT, '*.md'):
    text = p.read_text(encoding='utf-8', errors='replace')
    for match in link_pattern.finditer(text):
        href = match.group(1).strip().split()[0].strip('<>')
        if href.startswith(('http://', 'https://', 'mailto:', '#', 'data:')):
            continue
        href = href.split('#', 1)[0].split('?', 1)[0]
        if not href:
            continue
        markdown_links_checked += 1
        target = (p.parent / href).resolve()
        try:
            target.relative_to(root_abs)
        except ValueError:
            fail(f'link escapes repository {p.relative_to(ROOT)} -> {href}')
            continue
        if not target.exists():
            fail(f'broken local link {p.relative_to(ROOT)} -> {href}')

# DDD paths in file plans may only target canonical contexts.
canonical_slugs = {'identity','projects','catalog','raster','editing','segmentation','ai','storage','processing','analysis'}
file_matrix = csv_rows(AUDIT / 'PHASE_F_FILE_PLAN_MATRIX.csv')
pseudo_context_paths: list[str] = []
for row in file_matrix:
    m = re.match(r'^/contexts/([^/]+)/', row.get('path',''))
    if m and m.group(1) not in canonical_slugs:
        pseudo_context_paths.append(row.get('path',''))
if pseudo_context_paths:
    fail(f'pseudo-context paths remain: {sorted(set(pseudo_context_paths))[:10]}')

# Duplicate DELIVERY paths must be fully registered and serialized when in the same sprint.
delivery_by_path: dict[str, list[dict[str,str]]] = defaultdict(list)
for row in file_matrix:
    if row.get('plan_category') == 'DELIVERY':
        delivery_by_path[row['path']].append(row)
actual_collisions = {p: rs for p, rs in delivery_by_path.items() if len(rs) > 1}
collision_rows = csv_rows(AUDIT / 'PHASE_F_FILE_COLLISION_REGISTER.csv')
registered = {r['path']: r for r in collision_rows}
if set(actual_collisions) != set(registered):
    fail('file collision register is not complete/exact')
if any(r.get('status') != 'RESOLVED' for r in collision_rows):
    fail('file collision register has unresolved entries')
dep_rows = csv_rows(AUDIT / 'PHASE_F_DEPENDENCY_MATRIX.csv')
blocking_edges = {(r['issue_id'], r['depends_on']) for r in dep_rows if r.get('blocking') == 'YES'}
for path, rows_for_path in actual_collisions.items():
    by_sprint: dict[str,set[str]] = defaultdict(set)
    for r in rows_for_path:
        by_sprint[r['sprint']].add(r['issue_id'])
    for sprint, issues in by_sprint.items():
        ordered = sorted(issues)
        for i, a in enumerate(ordered):
            for b in ordered[i+1:]:
                if (a,b) not in blocking_edges and (b,a) not in blocking_edges:
                    fail(f'unserialized file collision {path} {sprint} {a}<->{b}')

# Required implementation-start and governance artifacts.
required = [
    '01-orchestration/A0_1_IMPLEMENTATION_START_CHECKLIST.md',
    '09-status/OPEN_DECISIONS_AND_BLOCKERS.md',
    '07-templates/GATE_DECISION.md',
    '10-audit/FINAL_A_TO_G_REVIEW_FINDINGS.csv',
    '10-audit/FINAL_A_TO_G_IMPLEMENTATION_READINESS_REPORT.md',
    '10-audit/PHASE_F_FILE_COLLISION_REGISTER.csv',
]
for rel in required:
    if not (ROOT / rel).is_file():
        fail(f'missing final readiness artifact {rel}')

# Active status must permit foundation only and preserve later gates.
status_docs = ['README.md','00-governance/START_HERE.md','09-status/PROJECT_STATUS.md']
for rel in status_docs:
    text = (ROOT/rel).read_text(encoding='utf-8')
    for token in ['READY_TO_START_A0.1_WITH_OWNER_AUTHORIZATION','BLOCKED_UNTIL_A0_EXIT_PASS']:
        if token not in text:
            fail(f'{rel} missing status {token}')
roadmap = (ROOT/'02-product/ROADMAP.md').read_text(encoding='utf-8')
if 'permanecem futuras' in roadmap.lower():
    fail('stale future-phase statement remains in ROADMAP')

manifest = json.loads((ROOT/'manifest.json').read_text(encoding='utf-8'))
expected_manifest = {
    'foundation_implementation':'READY_TO_START_A0.1_WITH_OWNER_AUTHORIZATION',
    'product_implementation':'BLOCKED_UNTIL_A0_EXIT_PASS',
    'a0_start':'GO_WITH_OWNER_AUTHORIZATION',
    'a0_exit':'NOT_EXECUTED',
    'pilot_launch':'NO_GO_CURRENTLY',
    'production_readiness':'NO_GO_CURRENTLY',
    'phase_d_new_adrs':35,
    'new_adrs_since_baseline_41':39,
}
for key, expected in expected_manifest.items():
    if manifest.get(key) != expected:
        fail(f'manifest {key}={manifest.get(key)!r}, expected {expected!r}')

# All final-review findings must be closed in the documentary repository.
final_findings = csv_rows(AUDIT/'FINAL_A_TO_G_REVIEW_FINDINGS.csv')
if len(final_findings) < 1 or any(r.get('status') != 'RESOLVED_IN_REPOSITORY' for r in final_findings):
    fail('final review findings are missing or unresolved')

# Legacy A-E attestation protects Phase F from stale validator results.
attestation = json.loads((AUDIT/'PHASE_F_LEGACY_VALIDATION_ATTESTATION.json').read_text(encoding='utf-8'))
for script_name, item in attestation.get('validators',{}).items():
    script_path = ROOT/item.get('script','')
    result_path = ROOT/item.get('result','')
    if item.get('status') != 'PASS' or not script_path.is_file() or not result_path.is_file():
        fail(f'invalid legacy attestation entry {script_name}')
        continue
    if sha256_portable_text(script_path) != item.get('script_sha256'):
        fail(f'attested script changed: {script_name}')
    if sha256_portable_text(result_path) != item.get('result_sha256'):
        fail(f'attested result changed: {script_name}')

mode = parse_mode(sys.argv[1:])
attestation_path = AUDIT/'final-readiness-validation.json'
result: dict[str, object] = {
    'review':'FINAL_A_TO_G_IMPLEMENTATION_READINESS_V4',
    'status':'PASS' if not errors else 'FAIL',
    'phase_status':phase_status,
    'repository_files':sum(1 for _ in iter_repository_files(ROOT)),
    'json_files_checked':len(json_files),
    'csv_files_checked':len(csv_files),
    'markdown_links_checked':markdown_links_checked,
    'planned_file_rows':len(file_matrix),
    'duplicate_delivery_paths':len(actual_collisions),
    'collision_register_rows':len(collision_rows),
    'pseudo_context_paths':len(pseudo_context_paths),
    'final_findings':len(final_findings),
    'foundation_implementation':'READY_TO_START_A0.1_WITH_OWNER_AUTHORIZATION',
    'product_implementation':'BLOCKED_UNTIL_A0_EXIT_PASS',
    'pilot_launch':'NO_GO_CURRENTLY',
    'production_readiness':'NO_GO_CURRENTLY',
    'errors':errors,
}

if mode == 'check':
    try:
        attested = json.loads(attestation_path.read_text(encoding='utf-8'))
    except Exception as exc:
        fail(f'cannot load final readiness attestation: {exc}')
    else:
        if normative_projection(result) != normative_projection(attested):
            fail('versioned final readiness normative projection is stale')
    result['status'] = 'PASS' if not errors else 'FAIL'
    result['errors'] = errors
else:
    write_json_lf(attestation_path, result)

print(json.dumps(result,ensure_ascii=False,indent=2))
raise SystemExit(0 if not errors else 1)
