#!/usr/bin/env python3
from __future__ import annotations
import csv, json, re, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'10-audit'
errors=[]
def fail(x): errors.append(x)
def csvrows(name):
    with (A/name).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))

required_files=[
'06-quality/CTO_REVIEW_STANDARD.md','06-quality/CAPACITY_COST_AND_FINOPS.md',
'06-quality/OPERATIONAL_RESILIENCE_STANDARD.md','06-quality/VENDOR_PORTABILITY_AND_EXIT.md',
'06-quality/PRIVACY_SECURITY_LGPD_STANDARD.md','10-audit/PHASE_G_CTO_REVIEW_REPORT.md',
'10-audit/PHASE_G_FINDINGS.csv','10-audit/PHASE_G_CONTROL_MATRIX.csv',
'10-audit/PHASE_G_RISK_HEATMAP.csv','10-audit/PHASE_G_INVESTMENT_GATE_MATRIX.csv']
for rel in required_files:
    if not (ROOT/rel).is_file(): fail('missing '+rel)

adrs=sorted((ROOT/'03-architecture/adrs').glob('ADR-[0-9][0-9][0-9]-*.md'))
ids=[int(re.search(r'ADR-(\d{3})',p.name).group(1)) for p in adrs]
if ids!=list(range(1,81)): fail(f'ADR sequence {len(ids)}')
for n in range(77,81):
    p=next((x for x in adrs if x.name.startswith(f'ADR-{n:03d}-')),None)
    if not p: fail(f'missing ADR-{n:03d}'); continue
    t=p.read_text(encoding='utf-8')
    if '**Fase:** G — CTO Review' not in t or '**Status:** Accepted' not in t: fail(f'ADR-{n:03d} metadata')

findings=csvrows('PHASE_G_FINDINGS.csv')
controls=csvrows('PHASE_G_CONTROL_MATRIX.csv')
risks=csvrows('PHASE_G_RISK_HEATMAP.csv')
invest=csvrows('PHASE_G_INVESTMENT_GATE_MATRIX.csv')
if len(findings)!=18: fail(f'findings={len(findings)}')
if any(not r['status'].startswith('RESOLVED') for r in findings): fail('unresolved documentary finding')
expected_topics={'gargalos','locks','hidden_dependencies','vendor_lock_in','scale','cost','gpu','latency','queue','backup','migration','audit','observability','security','lgpd','rollback','versioning'}
if {r['topic'] for r in controls}!=expected_topics: fail('control topics mismatch')
if len(risks)<10: fail('risk heatmap too small')
if not any(r['gate']=='Production authorization' and r['status']=='NO_GO_CURRENTLY' for r in invest): fail('production no-go missing')
if not any(r['gate']=='Pilot authorization' and r['status']=='GO_WITH_CONDITIONS' for r in invest): fail('pilot gate missing')

alltext='\n'.join((ROOT/x).read_text(encoding='utf-8') for x in required_files if (ROOT/x).suffix=='.md')
for token in ['UNPRICED','UNBENCHMARKED','PILOT_SINGLE_HOST','PRODUCTION_RESILIENT','error budget','exit rehearsal','RIPD','três dias úteis','restore','rollback','fairness','quarentena']:
    if token.lower() not in alltext.lower(): fail('missing control token '+token)

legacy={}
script=A/'validate_phase_f.py'
p=subprocess.run([sys.executable,str(script)],cwd=ROOT,capture_output=True,text=True,timeout=180)
try: data=json.loads(p.stdout)
except Exception: data={}
legacy.update(data.get('legacy_validators', {}))
legacy[script.name]=data.get('status')
if p.returncode!=0 or data.get('status')!='PASS':
    fail('legacy validate_phase_f.py failed: '+(p.stderr or p.stdout)[-500:])

result={'phase':'G','review':'CTO_REVIEW','status':'PASS' if not errors else 'FAIL',
        'current_adr_records':len(adrs),'phase_g_adrs':4,'findings':len(findings),
        'controls':len(controls),'risks':len(risks),'investment_gates':len(invest),
        'decision':'GO_WITH_CONDITIONS','production_readiness':'NO_GO_CURRENTLY',
        'legacy_validators':legacy,'errors':errors}
print(json.dumps(result,ensure_ascii=False,indent=2))
sys.exit(0 if not errors else 1)
