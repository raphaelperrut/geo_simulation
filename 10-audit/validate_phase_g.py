#!/usr/bin/env python3
from __future__ import annotations
import csv, hashlib, json, re, subprocess, sys
from pathlib import Path
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'10-audit'
errors=[]

def fail(msg:str): errors.append(msg)
def csvrows(name:str):
    p=A/name
    if not p.is_file():
        fail('missing '+str(p.relative_to(ROOT))); return []
    with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def splitrefs(s:str): return [x.strip() for x in (s or '').split(';') if x.strip()]

def validate_evidence_json(path:Path, wp_id:str):
    try: d=json.loads(path.read_text(encoding='utf-8'))
    except Exception as e: fail(f'{wp_id} evidence invalid json: {e}'); return
    required={'work_package_id','status','executed_at','valid_until','environment','artifacts','results','approvals'}
    if not required.issubset(d): fail(f'{wp_id} evidence missing fields {sorted(required-set(d))}')
    if d.get('work_package_id')!=wp_id or d.get('status')!='PASS': fail(f'{wp_id} evidence identity/status')
    arts=d.get('artifacts') or []
    if not arts: fail(f'{wp_id} PASS without artifacts')
    for art in arts:
        h=art.get('sha256','')
        if not re.fullmatch(r'[a-f0-9]{64}',h): fail(f'{wp_id} artifact hash invalid')
    approvals=d.get('approvals') or []
    if len(approvals)<2 or any(a.get('decision')!='APPROVED' for a in approvals): fail(f'{wp_id} insufficient approvals')
    try:
        valid=datetime.fromisoformat(d['valid_until'].replace('Z','+00:00'))
        if valid <= datetime.now(timezone.utc): fail(f'{wp_id} PASS evidence expired')
    except Exception: fail(f'{wp_id} invalid valid_until')

required_files=[
'06-quality/CTO_REVIEW_STANDARD.md','06-quality/PHASE_G_EVIDENCE_AND_PROMOTION_STANDARD.md',
'06-quality/CAPACITY_COST_AND_FINOPS.md','06-quality/OPERATIONAL_RESILIENCE_STANDARD.md',
'06-quality/VENDOR_PORTABILITY_AND_EXIT.md','06-quality/PRIVACY_SECURITY_LGPD_STANDARD.md',
'06-quality/OPERATING_MODEL_AND_SUPPORT_STANDARD.md','10-audit/PHASE_G_CTO_REVIEW_REPORT.md',
'10-audit/PHASE_G_REVALIDATION_REPORT_V2.md','10-audit/PHASE_G_FINDINGS.csv',
'10-audit/PHASE_G_CONTROL_MATRIX.csv','10-audit/PHASE_G_WORK_PACKAGES.csv',
'10-audit/PHASE_G_EVIDENCE_REGISTER.csv','10-audit/PHASE_G_CRITICAL_DEPENDENCY_REGISTER.csv',
'10-audit/PHASE_G_RISK_HEATMAP.csv','10-audit/PHASE_G_INVESTMENT_GATE_MATRIX.csv',
'10-audit/evidence/phase-g/README.md','10-audit/evidence/phase-g/evidence-record.schema.json']
for rel in required_files:
    if not (ROOT/rel).is_file(): fail('missing '+rel)

# ADR baseline remains continuous and Phase G ADRs remain accepted.
adrs=sorted((ROOT/'03-architecture/adrs').glob('ADR-[0-9][0-9][0-9]-*.md'))
ids=[int(re.search(r'ADR-(\d{3})',p.name).group(1)) for p in adrs]
current_adrs=csvrows('PHASE_D_ADR_MATRIX.csv')
expected_ids=[int(r['adr_id'].removeprefix('ADR-')) for r in current_adrs]
if expected_ids!=list(range(1,len(current_adrs)+1)) or ids!=expected_ids: fail(f'ADR sequence/count invalid: {len(ids)}')
for n in range(77,81):
    p=next((x for x in adrs if x.name.startswith(f'ADR-{n:03d}-')),None)
    if not p: fail(f'missing ADR-{n:03d}'); continue
    t=p.read_text(encoding='utf-8')
    if '**Fase:** G — CTO Review' not in t or '**Status:** Accepted' not in t or 'Revalidação da Fase G v2' not in t:
        fail(f'ADR-{n:03d} Phase G v2 metadata/content')

findings=csvrows('PHASE_G_FINDINGS.csv')
controls=csvrows('PHASE_G_CONTROL_MATRIX.csv')
wps=csvrows('PHASE_G_WORK_PACKAGES.csv')
evidence=csvrows('PHASE_G_EVIDENCE_REGISTER.csv')
deps=csvrows('PHASE_G_CRITICAL_DEPENDENCY_REGISTER.csv')
risks=csvrows('PHASE_G_RISK_HEATMAP.csv')
invest=csvrows('PHASE_G_INVESTMENT_GATE_MATRIX.csv')

if len(findings)!=18: fail(f'findings={len(findings)} expected 18')
if any(r.get('status')!='RESOLVED_IN_REPOSITORY' for r in findings): fail('documentary revalidation finding not resolved in repository')
if sum(r.get('severity')=='BLOCKER' for r in findings)!=6 or sum(r.get('severity')=='HIGH' for r in findings)!=12: fail('finding severity distribution mismatch')

expected_topics={'gargalos','locks','hidden_dependencies','vendor_lock_in','scale','cost','gpu','latency','queue','backup','migration','audit','observability','security','lgpd','rollback','versioning'}
if {r.get('topic') for r in controls}!=expected_topics: fail('control topics mismatch')
if len(wps)!=22: fail(f'work_packages={len(wps)} expected 22')
if len(evidence)!=len(wps): fail('evidence register count does not match work packages')
if len(deps)!=16: fail(f'critical_dependencies={len(deps)} expected 16')
if len(risks)!=18: fail(f'risks={len(risks)} expected 18')
if len(invest)!=17: fail(f'investment_gates={len(invest)} expected 17')

wp_ids=[r.get('work_package_id','') for r in wps]
if len(set(wp_ids))!=len(wp_ids) or any(not re.fullmatch(r'GWP-\d{3}',x) for x in wp_ids): fail('work package ids invalid/duplicate')
wp_set=set(wp_ids)

# Parse existing issue and sprint identifiers.
issue_set={p.stem for p in (ROOT/'08-delivery/issues').glob('*.md')}
sprint_set=set()
for p in (ROOT/'08-delivery/sprints').glob('sprint-*.md'):
    m=re.match(r'sprint-(a0-\d+|\d+-\d+)-',p.name)
    if m: sprint_set.add(m.group(1).replace('-', '.', 1).upper())

for r in wps:
    wid=r['work_package_id']
    if not r.get('primary_owner') or not r.get('independent_approver'): fail(f'{wid} missing owner/approver')
    if r.get('primary_owner')==r.get('independent_approver'): fail(f'{wid} owner equals approver')
    if r.get('implementation_state') not in {'PLANNED_NOT_STARTED','IN_PROGRESS','IMPLEMENTED'}: fail(f'{wid} implementation state')
    try:
        if int(r.get('validity_days','0'))<=0: raise ValueError
    except Exception: fail(f'{wid} validity_days invalid')
    if not r.get('rerun_trigger'): fail(f'{wid} missing rerun trigger')
    for ref in splitrefs(r.get('issue_refs','')):
        if ref not in issue_set: fail(f'{wid} unknown issue {ref}')
    for ref in splitrefs(r.get('sprint_refs','')):
        if ref not in sprint_set: fail(f'{wid} unknown sprint {ref}')
    if r.get('planned_evidence_path')!=f'10-audit/evidence/phase-g/{wid}/evidence.json': fail(f'{wid} evidence path mismatch')

# Every control/risk/gate/dependency reference must point to a real work package.
for label,rows in [('control',controls),('risk',risks),('gate',invest),('dependency',deps),('finding',findings)]:
    for r in rows:
        key='work_package_ids' if 'work_package_ids' in r else 'work_packages'
        refs=splitrefs(r.get(key,''))
        if not refs: fail(f'{label} row without work package: {r}')
        for ref in refs:
            if ref not in wp_set: fail(f'{label} references unknown {ref}')

for r in controls:
    if r.get('documentary_state')!='COMPLETE': fail('control documentary state not COMPLETE')
    if r.get('implementation_state')!='NOT_STARTED': fail('control implementation must remain NOT_STARTED in documentary repository')
    if r.get('evidence_state')!='NOT_EXECUTED': fail('control evidence must remain NOT_EXECUTED')

# Evidence register cannot manufacture PASS.
ev_by={r.get('work_package_id'):r for r in evidence}
if set(ev_by)!=wp_set: fail('evidence/work-package identity mismatch')
allowed_evidence={'NOT_EXECUTED','PASS','FAIL','EXPIRED','WAIVED'}
for wid,r in ev_by.items():
    st=r.get('evidence_status')
    if st not in allowed_evidence: fail(f'{wid} evidence status {st}')
    planned=next(w for w in wps if w['work_package_id']==wid)['planned_evidence_path']
    if r.get('artifact_path')!=planned: fail(f'{wid} evidence artifact path mismatch')
    p=ROOT/planned
    if st=='PASS':
        if not p.is_file(): fail(f'{wid} PASS without evidence file')
        else: validate_evidence_json(p,wid)
        if not re.fullmatch(r'[a-f0-9]{64}',r.get('sha256','')): fail(f'{wid} PASS without registry hash')
    elif st=='NOT_EXECUTED':
        if any(r.get(k) for k in ['executed_at','valid_until','environment','sha256','result','approvers']): fail(f'{wid} NOT_EXECUTED contains execution claims')
    elif st=='WAIVED' and not r.get('valid_until'): fail(f'{wid} waiver without expiry')

# Gate semantics must prevent A0/pilot/production conflation.
gates={r['gate_id']:r for r in invest}
expected_gate_status={
'A0_START':'GO','A0_EXIT':'NOT_EXECUTED','PILOT_BUILD_START':'BLOCKED_UNTIL_A0_PASS',
'PILOT_LAUNCH':'NO_GO_CURRENTLY','BUDGET_APPROVAL':'UNPRICED','PRODUCTION':'NO_GO_CURRENTLY'}
for gid,status in expected_gate_status.items():
    if gates.get(gid,{}).get('status')!=status: fail(f'gate {gid} status mismatch')
if 'A0 alone is insufficient' not in gates.get('PILOT_LAUNCH',{}).get('required_evidence',''): fail('pilot launch does not state A0 insufficiency')

# Active-document consistency checks.
first72=(ROOT/'01-orchestration/FIRST_72_HOURS.md').read_text(encoding='utf-8')
if 'A0.1 → A0.2 → A0.3 → A0.4' in first72: fail('stale sequential A0 DAG')
if 'A0.1 → (A0.2 || A0.3) → A0.4' not in first72: fail('canonical A0 DAG missing')
roadmap=(ROOT/'02-product/ROADMAP.md').read_text(encoding='utf-8')
if 'permanecem futuras' in roadmap.lower(): fail('roadmap still treats completed review phases as future')
for token in ['Fase A','Fase B','Fase C','Fase D','Fase E','Fase F','Fase G','A0.1']:
    if token.lower() not in roadmap.lower(): fail('roadmap missing active status token '+token)
for rel in ['README.md','00-governance/START_HERE.md','09-status/PROJECT_STATUS.md']:
    active=(ROOT/rel).read_text(encoding='utf-8')
    if 'READY_TO_START_A0.1_WITH_OWNER_AUTHORIZATION' not in active:
        fail(rel+' missing foundation implementation status')
    if 'BLOCKED_UNTIL_A0_EXIT_PASS' not in active:
        fail(rel+' missing product implementation gate')
release=(ROOT/'06-quality/RELEASE_GATES.md').read_text(encoding='utf-8')
if '40 ADRs, 14 contratos' in release: fail('stale active ADR/contract baseline')
release_counts=re.findall(r'(?<!\d)(\d+) ADRs vigentes',release)
if release_counts!=[str(len(current_adrs))] or '16 contratos' not in release: fail('current ADR/contract baseline missing or stale')
found56=(ROOT/'08-delivery/issues/FOUND-0056.md').read_text(encoding='utf-8')
if 'não autoriza lançamento do piloto' not in found56.lower(): fail('FOUND-0056 pilot limitation missing')
report=(A/'PHASE_G_CTO_REVIEW_REPORT.md').read_text(encoding='utf-8')
for token in ['GO_WITH_CONDITIONS','PILOT_LAUNCH','NO_GO_CURRENTLY','22 work packages','16 dependências críticas','NOT_EXECUTED','A0.1 → (A0.2 || A0.3) → A0.4']:
    if token.lower() not in report.lower(): fail('report missing '+token)

manifest=json.loads((ROOT/'manifest.json').read_text(encoding='utf-8'))
manifest_expected={'phase_g_work_packages':22,'phase_g_evidence_not_executed':22,'phase_g_critical_dependencies':16,'phase_g_investment_gates':17,'pilot_launch':'NO_GO_CURRENTLY','production_readiness':'NO_GO_CURRENTLY','a0_exit':'NOT_EXECUTED'}
for k,v in manifest_expected.items():
    if manifest.get(k)!=v: fail(f'manifest {k}={manifest.get(k)!r} expected {v!r}')

# Regress A-F.
legacy={}
script=A/'validate_phase_f.py'
p=subprocess.run([sys.executable,str(script)],cwd=ROOT,capture_output=True,text=True,timeout=180)
try: data=json.loads(p.stdout)
except Exception: data={}
legacy.update(data.get('legacy_validators',{})); legacy[script.name]=data.get('status')
if p.returncode!=0 or data.get('status')!='PASS': fail('legacy validate_phase_f.py failed: '+(p.stderr or p.stdout)[-500:])

result={
'phase':'G','review':'CTO_REVIEW_REVALIDATION_V2','status':'PASS' if not errors else 'FAIL',
'current_adr_records':len(adrs),'phase_g_adrs':4,'findings':len(findings),'controls':len(controls),
'work_packages':len(wps),'evidence_not_executed':sum(r['evidence_status']=='NOT_EXECUTED' for r in evidence),
'critical_dependencies':len(deps),'risks':len(risks),'investment_gates':len(invest),
'decision':'GO_WITH_CONDITIONS','a0_start':'GO_WITH_OWNER_AUTHORIZATION','a0_exit':'NOT_EXECUTED',
'pilot_launch':'NO_GO_CURRENTLY','production_readiness':'NO_GO_CURRENTLY','legacy_validators':legacy,'errors':errors}
print(json.dumps(result,ensure_ascii=False,indent=2))
sys.exit(0 if not errors else 1)
