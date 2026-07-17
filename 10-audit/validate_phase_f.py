#!/usr/bin/env python3
from __future__ import annotations

import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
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
file_plans = sorted((ROOT / '08-delivery/file-plans').glob('*.md'))
test_plans = sorted((ROOT / '08-delivery/test-plans').glob('*.md'))
review_files = sorted((AUDIT / 'phase-f-reviews').glob('*.md'))
issue_matrix = rows(AUDIT / 'PHASE_F_ISSUE_REVIEW_MATRIX.csv')
sprint_matrix = rows(AUDIT / 'PHASE_F_SPRINT_REVIEW_MATRIX.csv')
occ = rows(AUDIT / 'PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv')
surface = rows(AUDIT / 'PHASE_F_TECHNICAL_SURFACE_MATRIX.csv')
file_matrix = rows(AUDIT / 'PHASE_F_FILE_PLAN_MATRIX.csv')
criteria = rows(AUDIT / 'PHASE_F_CRITERIA_TEST_MATRIX.csv')
deps = rows(AUDIT / 'PHASE_F_DEPENDENCY_MATRIX.csv')
phase_b_criteria = rows(AUDIT / 'PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv')
collision_register = rows(AUDIT / 'PHASE_F_FILE_COLLISION_REGISTER.csv') if (AUDIT / 'PHASE_F_FILE_COLLISION_REGISTER.csv').exists() else []

expected = {'issues':229,'sprints':35,'occurrences':243,'criteria':1588}
if len(issue_files) != expected['issues']: fail(f'issue files={len(issue_files)}')
if len(file_plans) != expected['issues']: fail(f'file plans={len(file_plans)}')
if len(test_plans) != expected['issues']: fail(f'test plans={len(test_plans)}')
if len(issue_matrix) != expected['issues']: fail(f'issue matrix={len(issue_matrix)}')
if len(surface) != expected['issues']: fail(f'surface rows={len(surface)}')
if len(sprint_files) != expected['sprints']: fail(f'sprint files={len(sprint_files)}')
if len(review_files) != expected['sprints']: fail(f'review files={len(review_files)}')
if len(sprint_matrix) != expected['sprints']: fail(f'sprint matrix={len(sprint_matrix)}')
if len(occ) != expected['occurrences']: fail(f'occurrences={len(occ)}')
if len(criteria) != expected['criteria']: fail(f'criteria rows={len(criteria)}')

issue_ids = {p.stem for p in issue_files}
if {r['issue_id'] for r in issue_matrix} != issue_ids: fail('issue matrix set mismatch')
if {r['issue_id'] for r in surface} != issue_ids: fail('surface set mismatch')
if {r['issue_id'] for r in occ} != issue_ids: fail('occurrence issue set mismatch')
if len({r['occurrence_id'] for r in occ}) != len(occ): fail('duplicate occurrence_id')

# Occurrence cardinality and unique closure authority.
occ_by_issue: dict[str, list[dict[str,str]]] = defaultdict(list)
for r in occ: occ_by_issue[r['issue_id']].append(r)
for row in issue_matrix:
    iid = row['issue_id']
    expected_count = len([x for x in row['sprints'].split(';') if x])
    if len(occ_by_issue[iid]) != expected_count:
        fail(f'{iid} occurrence count mismatch')
    if sum(x['closure_authority'] == 'YES' for x in occ_by_issue[iid]) != 1:
        fail(f'{iid} must have exactly one closure authority')
    if int(row['occurrence_count']) != expected_count:
        fail(f'{iid} matrix occurrence_count mismatch')

multi = {iid for iid, rs in occ_by_issue.items() if len(rs) > 1}
if len(multi) != 12: fail(f'multi-sprint issues={len(multi)}')
for iid in multi:
    closers = [x for x in occ_by_issue[iid] if x['closure_authority'] == 'YES']
    if len(closers) != 1: fail(f'{iid} closer invalid')

allowed = {'DIRECT','CONTRACT','TEST_ONLY','CONSUMER','N/A'}
for r in surface:
    for s in ('api','database','frontend','geo','ai'):
        if r[f'{s}_mode'] not in allowed: fail(f"{r['issue_id']} invalid {s} mode")
        if not r[f'{s}_rationale'].strip(): fail(f"{r['issue_id']} empty {s} rationale")
for r in occ:
    for s in ('api','database','frontend','geo','ai'):
        if r[f'{s}_mode'] not in allowed: fail(f"{r['occurrence_id']} invalid {s} mode")
    if r['implementation_status'] != 'NOT_STARTED': fail(f"{r['occurrence_id']} runtime status not preserved")

# Canonical criteria must match Phase B exactly, not checkbox counts.
if {(r['criterion_id'],r['criterion_text'],r['canonical_oracle']) for r in criteria} != {(r['criterion_id'],r['criterion_text'],r['oracle']) for r in phase_b_criteria}:
    fail('criteria/oracle set differs from Phase B canonical matrix')
levels = Counter(r['level'] for r in criteria)
kinds = Counter(r['kind'] for r in criteria)
if levels != Counter({'ISSUE':1409,'SPRINT':179}): fail(f'criterion levels={levels}')
if kinds != Counter({'ISSUE_GATE':1201,'FUNCTIONAL_REQUIREMENT':208,'SPRINT_GATE':179}): fail(f'criterion kinds={kinds}')
if any(r['execution_status'] != 'NOT_EXECUTED' for r in criteria): fail('criteria execution status incorrectly claims execution')
if any(not r['planned_evidence'].strip() for r in criteria): fail('criterion without evidence path')

# File plans must be concrete, issue-specific and honest about existence.
file_by_occ = defaultdict(list)
delivery_by_occ = Counter()
allowed_categories = {'PHASE_F_ADMIN','EVIDENCE','DELIVERY'}
allowed_existence = {'EXISTS','PLANNED_NOT_CREATED','EXPECTED_FROM_PREDECESSOR'}
for r in file_matrix:
    file_by_occ[r['occurrence_id']].append(r)
    path = r['path']
    if not path.startswith('/') or path.endswith('/') or '..' in Path(path).parts or '<' in path or '>' in path or not Path(path).name:
        fail(f"non-concrete file path {r['occurrence_id']} {path}")
    if r['plan_category'] not in allowed_categories:
        fail(f"invalid plan_category {r['occurrence_id']} {r['plan_category']}")
    if r['existence_state'] not in allowed_existence:
        fail(f"invalid existence_state {r['occurrence_id']} {r['existence_state']}")
    target = ROOT / path.lstrip('/')
    if r['existence_state'] == 'EXISTS' and not target.exists():
        fail(f"file marked EXISTS is absent: {path}")
    if r['existence_state'] == 'PLANNED_NOT_CREATED' and target.exists():
        fail(f"file marked PLANNED_NOT_CREATED already exists: {path}")
    if r['existence_state'] != 'EXISTS' and r['runtime_claim'] != 'NO':
        fail(f"future/predecessor file claims runtime {path}")
    if r['plan_category'] == 'DELIVERY':
        delivery_by_occ[r['occurrence_id']] += 1
for r in occ:
    occurrence_id = r['occurrence_id']
    if len(file_by_occ[occurrence_id]) < 5:
        fail(f"{occurrence_id} insufficient file plan")
    if delivery_by_occ[occurrence_id] < 1:
        fail(f"{occurrence_id} has no issue-specific delivery artifact")

# Combined dependency graph must be closed and acyclic.
graph = defaultdict(set)
for r in deps:
    if r['issue_id'] not in issue_ids or r['depends_on'] not in issue_ids:
        fail(f"unknown dependency {r}")
    if r['issue_id'] == r['depends_on']: fail(f"self dependency {r['issue_id']}")
    graph[r['issue_id']].add(r['depends_on'])
state = {}
def visit(n: str) -> None:
    if state.get(n) == 1:
        fail(f'dependency cycle at {n}'); return
    if state.get(n) == 2: return
    state[n] = 1
    for d in graph[n]: visit(d)
    state[n] = 2
for iid in issue_ids: visit(iid)

# Every duplicate DELIVERY path must be registered. Same-sprint cross-issue writes
# require a direct dependency in one direction so implementation is serial, not concurrent.
delivery_paths: dict[str, list[dict[str,str]]] = defaultdict(list)
for r in file_matrix:
    if r['plan_category'] == 'DELIVERY':
        delivery_paths[r['path']].append(r)
actual_collision_paths = {p for p, rs in delivery_paths.items() if len(rs) > 1}
registered_collision_paths = {r.get('path','') for r in collision_register}
if actual_collision_paths != registered_collision_paths:
    missing = sorted(actual_collision_paths - registered_collision_paths)
    extra = sorted(registered_collision_paths - actual_collision_paths)
    fail(f'collision register mismatch missing={missing[:5]} extra={extra[:5]}')
if any(r.get('status') != 'RESOLVED' for r in collision_register):
    fail('collision register contains unresolved row')
direct_edges = {(r['issue_id'], r['depends_on']) for r in deps if r.get('blocking') == 'YES'}
for path, path_rows in delivery_paths.items():
    if len(path_rows) < 2:
        continue
    by_sprint: dict[str, set[str]] = defaultdict(set)
    for r in path_rows:
        by_sprint[r['sprint']].add(r['issue_id'])
    for sprint, colliding_issues in by_sprint.items():
        ordered = sorted(colliding_issues)
        for i, a in enumerate(ordered):
            for b in ordered[i+1:]:
                if (a,b) not in direct_edges and (b,a) not in direct_edges:
                    fail(f'unserialized same-sprint file collision {path} {sprint} {a}<->{b}')

# Known semantic regressions that V1 failed to detect.
sm = {r['issue_id']:r for r in surface}
def assert_mode(iid: str, **expected_modes: str) -> None:
    for s,v in expected_modes.items():
        if sm[iid][f'{s}_mode'] != v: fail(f'{iid} expected {s}={v}')
assert_mode('GEO-0201', api='DIRECT', database='N/A')
assert_mode('GEO-0203', database='DIRECT', frontend='N/A')
assert_mode('GEO-0304', api='DIRECT', database='CONSUMER', frontend='DIRECT', geo='DIRECT')
assert_mode('GEO-0901', api='DIRECT', database='N/A')
assert_mode('GEO-0904', api='DIRECT', frontend='DIRECT')
assert_mode('GEO-1801', geo='DIRECT', ai='DIRECT')
assert_mode('FOUND-0047', api='CONSUMER', database='CONSUMER', frontend='CONSUMER', geo='CONSUMER', ai='CONSUMER')
assert_mode('GEO-2502', api='DIRECT', database='DIRECT', frontend='DIRECT')
assert_mode('GEO-2503', api='DIRECT', database='DIRECT', frontend='DIRECT')
assert_mode('GEO-2602', ai='CONSUMER')
assert_mode('GEO-2603', database='N/A')
assert_mode('GEO-3304', database='CONSUMER', frontend='N/A', ai='N/A')
assert_mode('GEO-3305', api='CONTRACT', database='N/A', frontend='N/A', geo='TEST_ONLY', ai='N/A')

# Required links and markers.
for p in issue_files:
    t = p.read_text(encoding='utf-8')
    for token in ('<!-- PHASE_F_REVIEW_START -->','Fase F revalidada','### Sprint e ocorrências','### Dependências','### Arquivos','### API, Banco, Frontend, Geo e IA','### Testes','### Artefatos','### Critérios','### Review','<!-- PHASE_F_REVIEW_END -->'):
        if token not in t: fail(f'{p.name} missing {token}')
    if t.count('<!-- PHASE_F_REVIEW_START -->') != 1: fail(f'{p.name} duplicate phase F block')
for p in sprint_files:
    t=p.read_text(encoding='utf-8')
    if 'Fase F revalidada' not in t or 'closure_authority' not in t: fail(f'{p.name} old sprint block')
for p in review_files:
    t=p.read_text(encoding='utf-8')
    for token in ('## Gate de entrada','## Cobertura técnica do sprint','## Issues revisadas por ocorrência','## Critérios canônicos do sprint','## Review de encerramento','## Parecer da Fase F'):
        if token not in t: fail(f'{p.name} missing {token}')

for required in [
    ROOT/'06-quality/SPRINT_REVIEW_STANDARD.md', ROOT/'07-templates/SPRINT_REVIEW.md', ROOT/'07-templates/ISSUE_REVIEW.md',
    AUDIT/'PHASE_F_REVALIDATION_REPORT_V2.md', AUDIT/'PHASE_F_REVALIDATION_FINDINGS.csv',
    AUDIT/'PHASE_F_LEGACY_VALIDATION_ATTESTATION.json',
    AUDIT/'PHASE_F_FILE_COLLISION_REGISTER.csv',
]:
    if not required.exists(): fail(f'missing {required.relative_to(ROOT)}')

# Legacy validators are executed independently before Phase F. Their signed-by-hash
# attestation prevents stale PASS reuse without recursively nesting subprocesses.
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

attestation_path = AUDIT / 'PHASE_F_LEGACY_VALIDATION_ATTESTATION.json'
legacy: dict[str, str] = {}
if not attestation_path.exists():
    fail('missing legacy validation attestation')
else:
    attestation = json.loads(attestation_path.read_text(encoding='utf-8'))
    validators = attestation.get('validators', {})
    expected_legacy = {f'validate_phase_{letter}.py' for letter in 'abcde'}
    if set(validators) != expected_legacy:
        fail(f'legacy attestation validators={sorted(validators)}, expected={sorted(expected_legacy)}')
    for script_name in sorted(expected_legacy):
        item = validators.get(script_name, {})
        script_path = ROOT / item.get('script', '')
        result_path = ROOT / item.get('result', '')
        status = item.get('status', 'FAIL')
        legacy[script_name] = status
        if status != 'PASS': fail(f'{script_name} attested status={status}')
        if not script_path.exists() or not result_path.exists():
            fail(f'{script_name} attestation target missing')
            continue
        if sha256(script_path) != item.get('script_sha256'):
            fail(f'{script_name} changed after legacy validation')
        if sha256(result_path) != item.get('result_sha256'):
            fail(f'{script_name} result changed after legacy validation')
        result_payload = json.loads(result_path.read_text(encoding='utf-8'))
        if result_payload.get('status') != 'PASS' or result_payload.get('errors'):
            fail(f'{script_name} result payload is not PASS')

result = {
    'phase':'F','review':'SPRINT_BY_SPRINT_REVALIDATION_V2','status':'PASS' if not errors else 'FAIL',
    'sprints':len(sprint_files),'unique_issues':len(issue_files),'issue_occurrences':len(occ),
    'multi_sprint_issues':len(multi),'file_plans':len(file_plans),'test_plans':len(test_plans),
    'file_plan_rows':len(file_matrix),'delivery_items':sum(r['plan_category']=='DELIVERY' for r in file_matrix),
    'empty_delivery_occurrences':sum(delivery_by_occ[r['occurrence_id']]==0 for r in occ),
    'criteria_total':len(criteria),'issue_criteria':levels['ISSUE'],'sprint_criteria':levels['SPRINT'],
    'functional_requirements':kinds['FUNCTIONAL_REQUIREMENT'],'issue_gates':kinds['ISSUE_GATE'],
    'dependency_edges':len(deps),'derived_dependency_edges':sum(r['dependency_type']=='PHASE_F_DERIVED_EXECUTION' for r in deps),
    'surface_rows':len(surface),'file_collision_paths':len(actual_collision_paths),'resolved_file_collisions':sum(r.get('status')=='RESOLVED' for r in collision_register),'legacy_validators':legacy,'errors':errors,
}
(AUDIT/'phase-f-validation.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2,ensure_ascii=False))
raise SystemExit(0 if not errors else 1)
