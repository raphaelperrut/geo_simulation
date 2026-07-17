#!/usr/bin/env python3
from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / '10-audit'
errors: list[str] = []

def fail(msg: str) -> None:
    errors.append(msg)

def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

issue_files = sorted((ROOT / '08-delivery/issues').glob('*.md'))
sprint_files = sorted((ROOT / '08-delivery/sprints').glob('*.md'))
issue_matrix = rows(AUDIT / 'PHASE_F_ISSUE_REVIEW_MATRIX.csv')
sprint_matrix = rows(AUDIT / 'PHASE_F_SPRINT_REVIEW_MATRIX.csv')
surface_matrix = rows(AUDIT / 'PHASE_F_TECHNICAL_SURFACE_MATRIX.csv')
review_files = sorted((AUDIT / 'phase-f-reviews').glob('*.md'))

if len(issue_files) != 229: fail(f'issue files={len(issue_files)} expected=229')
if len(sprint_files) != 35: fail(f'sprint files={len(sprint_files)} expected=35')
if len(issue_matrix) != 229: fail(f'issue rows={len(issue_matrix)} expected=229')
if len(surface_matrix) != 229: fail(f'surface rows={len(surface_matrix)} expected=229')
if len(sprint_matrix) != 35: fail(f'sprint rows={len(sprint_matrix)} expected=35')
if len(review_files) != 35: fail(f'review files={len(review_files)} expected=35')

required_issue_tokens = [
    '<!-- PHASE_F_REVIEW_START -->', '### Dependências e entrada', '### Arquivos e ownership',
    '### Superfícies técnicas', '| API |', '| DATABASE |', '| FRONTEND |', '| GEO |', '| AI |',
    '### Testes obrigatórios', '### Artefatos e evidências', '### Critérios e oráculo', '### Review',
    '<!-- PHASE_F_REVIEW_END -->'
]
for path in issue_files:
    text = path.read_text(encoding='utf-8')
    for token in required_issue_tokens:
        if token not in text: fail(f'{path.relative_to(ROOT)} missing {token}')
    if text.count('<!-- PHASE_F_REVIEW_START -->') != 1: fail(f'{path.name} duplicate phase F block')
    if '`NOT_STARTED`' not in text and '`DONE`' not in text and '`IN_PROGRESS`' not in text:
        fail(f'{path.name} missing implementation status')

required_sprint_tokens = ['<!-- PHASE_F_REVIEW_START -->', '## Revisão Sprint por Sprint — Fase F', 'Dossiê completo', '<!-- PHASE_F_REVIEW_END -->']
for path in sprint_files:
    text = path.read_text(encoding='utf-8')
    for token in required_sprint_tokens:
        if token not in text: fail(f'{path.relative_to(ROOT)} missing {token}')
    if text.count('<!-- PHASE_F_REVIEW_START -->') != 1: fail(f'{path.name} duplicate phase F block')

issue_ids = {p.stem for p in issue_files}
matrix_ids = {r['issue_id'] for r in issue_matrix}
if issue_ids != matrix_ids: fail('issue matrix id set mismatch')
if {r['issue_id'] for r in surface_matrix} != issue_ids: fail('surface matrix id set mismatch')

allowed = {'REQUIRED', 'N/A'}
criteria_total = 0
for row in issue_matrix:
    for field in ('api','database','frontend','geo','ai'):
        if row[field] not in allowed: fail(f"{row['issue_id']} invalid {field}={row[field]}")
    for field in ('target_files','tests','artifacts','phase_f_review_status','reviewers','source_file'):
        if not row[field].strip(): fail(f"{row['issue_id']} empty {field}")
    try:
        count = int(row['criteria_count']); criteria_total += count
        if count < 1: fail(f"{row['issue_id']} has no criteria")
    except ValueError: fail(f"{row['issue_id']} invalid criteria_count")
    for dep in [x for x in row['explicit_dependencies'].split(';') if x]:
        if dep not in issue_ids: fail(f"{row['issue_id']} unknown dependency {dep}")
    if row['implementation_status'] not in {'NOT_STARTED','IN_PROGRESS','DONE','BLOCKED'}:
        fail(f"{row['issue_id']} invalid implementation status {row['implementation_status']}")
    if not row['phase_f_review_status'].startswith('PASS_DOCUMENTAL'):
        fail(f"{row['issue_id']} not documentally reviewed")

sprint_names = {r['sprint'] for r in sprint_matrix}
for row in sprint_matrix:
    review_path = ROOT / row['review_file']
    sprint_path = ROOT / row['sprint_file']
    if not review_path.exists(): fail(f"missing {row['review_file']}")
    if not sprint_path.exists(): fail(f"missing {row['sprint_file']}")
    for dep in [x for x in row['depends_on'].split(';') if x]:
        if dep not in sprint_names: fail(f"sprint {row['sprint']} unknown predecessor {dep}")
    if not row['phase_f_review_status'].startswith('PASS_DOCUMENTAL'):
        fail(f"sprint {row['sprint']} not reviewed")
    text = review_path.read_text(encoding='utf-8')
    for label in ('## Gate de entrada','## Cobertura técnica do sprint','## Issues revisadas','## Review de encerramento','## Parecer da Fase F'):
        if label not in text: fail(f"{review_path.name} missing {label}")

for required in [
    ROOT / '06-quality/SPRINT_REVIEW_STANDARD.md', ROOT / '07-templates/SPRINT_REVIEW.md',
    ROOT / '07-templates/ISSUE_REVIEW.md', AUDIT / 'PHASE_F_SPRINT_BY_SPRINT_REPORT.md'
]:
    if not required.exists(): fail(f'missing {required.relative_to(ROOT)}')

# Phase E already executes validators A-D; invoke it once to avoid redundant nested runs.
legacy = {}
name = 'validate_phase_e.py'
proc = subprocess.run([sys.executable, str(AUDIT / name)], cwd=ROOT, capture_output=True, text=True, timeout=300)
legacy[name] = 'PASS' if proc.returncode == 0 else 'FAIL'
if proc.returncode:
    fail(f"legacy {name} failed: {(proc.stdout + proc.stderr)[-1200:]}")
else:
    phase_e_result = json.loads((AUDIT / 'phase-e-validation.json').read_text(encoding='utf-8'))
    legacy = {**phase_e_result.get('legacy_validators', {}), name: 'PASS'}

result = {
    'phase': 'F', 'review': 'SPRINT_BY_SPRINT', 'status': 'PASS' if not errors else 'FAIL',
    'sprints': len(sprint_files), 'issues': len(issue_files), 'sprint_review_files': len(review_files),
    'issue_matrix_rows': len(issue_matrix), 'surface_matrix_rows': len(surface_matrix),
    'criteria_tracked': criteria_total, 'legacy_validators': legacy, 'errors': errors,
}
(AUDIT / 'phase-f-validation.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(json.dumps(result, indent=2, ensure_ascii=False))
raise SystemExit(0 if not errors else 1)
