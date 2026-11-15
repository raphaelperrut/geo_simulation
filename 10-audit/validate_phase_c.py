#!/usr/bin/env python3
from pathlib import Path
import csv,json,re,sys,subprocess
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[1]
CANON={'Identity','Projects','Catalog','Raster','Editing','Segmentation','AI','Storage','Processing','Analysis'}
SLUG={x:x.lower() for x in CANON}
errors=[]
def rows(path):
 with (ROOT/path).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
issues=rows('10-audit/PHASE_C_ISSUE_CONTEXT_MATRIX.csv'); sprints=rows('10-audit/PHASE_C_SPRINT_CONTEXT_MATRIX.csv'); adrs=rows('10-audit/PHASE_C_ADR_CONTEXT_MATRIX.csv'); contracts=rows('10-audit/PHASE_C_CONTRACT_CONTEXT_MATRIX.csv')
file_plan_rows=rows('10-audit/PHASE_F_FILE_PLAN_MATRIX.csv') if (ROOT/'10-audit/PHASE_F_FILE_PLAN_MATRIX.csv').exists() else []
if len(issues)!=230:errors.append(f'issue rows={len(issues)}')
if len({r['issue'] for r in issues})!=230:errors.append('duplicate issue mapping')
if len(sprints)!=35:errors.append(f'sprint rows={len(sprints)}')
current_adrs={r['adr_id']:r for r in rows('10-audit/PHASE_D_ADR_MATRIX.csv')}
# Phase C contains its original baseline plus subsequent controlled amendments.
expected_adrs={aid for aid,r in current_adrs.items() if r['phase'].startswith(('A —','B —','C —','Arquitetura —'))}
if {r['adr'] for r in adrs}!=expected_adrs or len(adrs)!=len(expected_adrs):errors.append('ADR context matrix differs from current baseline/amendments')
for r in adrs:
 if r.get('scope')=='PLATFORM' and r.get('is_bounded_context')!='NO':errors.append(f'platform ADR mislabeled {r["adr"]}')
 if r.get('scope') not in CANON|{'PLATFORM'}:errors.append(f'invalid ADR scope {r["adr"]}:{r.get("scope")}')
for c in CANON:
 base=ROOT/'contexts'/c.lower()
 for rel in ['README.md','context.json','domain/README.md','application/README.md','adapters/README.md','contracts-public/README.md','tests/README.md']:
  if not (base/rel).exists(): errors.append(f'missing context skeleton {c}/{rel}')
 m=json.loads((base/'context.json').read_text(encoding='utf-8'))
 if m.get('context')!=c:errors.append(f'context manifest mismatch {c}')
for r in issues:
 pc=r['primary_context']; scope=r['delivery_scope']; p=ROOT/r['path']; t=p.read_text(encoding='utf-8')
 if scope=='DOMAIN' and pc not in CANON:errors.append(f'invalid primary context {r["issue"]}:{pc}')
 if scope=='PLATFORM' and pc:errors.append(f'platform issue has BC owner {r["issue"]}:{pc}')
 if 'FOUNDATION' in t[t.find('<!-- PHASE_C_DDD_START -->'):t.find('<!-- PHASE_C_DDD_END -->')]:errors.append(f'pseudo-context in issue {r["issue"]}')
 for token in ['## Enquadramento DDD — Fase C revalidada','**Destinos normativos:**','### Slices de implementação']:
  if token not in t:errors.append(f'missing {token} {r["issue"]}')
 if scope=='DOMAIN' and f'**Bounded Context primário:** `{pc}`' not in t:errors.append(f'context mismatch {r["issue"]}')
for r in sprints:
 t=(ROOT/r['path']).read_text(encoding='utf-8'); active=t.split('## Trecho-fonte integral',1)[0]
 if '## Enquadramento DDD — Fase C revalidada' not in t:errors.append(f'missing sprint block {r["sprint"]}')
 if '## Entregáveis e destinos normativos — Fase C' not in active:errors.append(f'missing normative destinations {r["sprint"]}')
 for forbidden in ['/packages/domain','/packages/application','/packages/ai-backends','/packages/raster-core','/packages/analysis-core','/packages/vector-core']:
  if forbidden in active:errors.append(f'active horizontal destination {r["sprint"]}:{forbidden}')
# Executable plans may use only canonical bounded contexts under /contexts.
canonical_slugs={x.lower() for x in CANON}
for r in file_plan_rows:
 m=re.match(r'^/contexts/([^/]+)/',r.get('path',''))
 if m and m.group(1) not in canonical_slugs:
  errors.append(f'pseudo/unknown context in file plan {r.get("occurrence_id")}:{r.get("path")}')
# unique aggregate owner
own=rows('03-architecture/ddd/CONTEXT_OWNERSHIP_MATRIX.csv'); seen={}
for r in own:
 if r['context'] not in CANON or r['write_owner'] not in CANON:errors.append(f'invalid aggregate owner {r}')
 if r['aggregate'] in seen and seen[r['aggregate']]!=r['write_owner']:errors.append(f'duplicate aggregate owner {r["aggregate"]}')
 seen[r['aggregate']]=r['write_owner']
# contract coverage and schemas
owners={r['owner_context'] for r in contracts if r['owner_context']!='PLATFORM'}
if owners!=CANON:errors.append(f'contract owner coverage {sorted(owners)}')
planner_rows=[r for r in contracts if r.get('file')=='PLANNER_RESULT.md']
if len(planner_rows)!=1 or planner_rows[0].get('owner_context')!='AI' or planner_rows[0].get('source_path')!='contexts/ai/contracts-public/PLANNER_RESULT.md' or planner_rows[0].get('related_event')!='producer-owned':errors.append('PlannerResult ownership must be producer-owned by AI')
for p in (ROOT/'05-contracts/schemas').glob('*.schema.json'):
 try:Draft202012Validator.check_schema(json.loads(p.read_text(encoding='utf-8')))
 except Exception as e:errors.append(f'invalid schema {p.name}:{e}')
for c in ['identity','projects','editing','segmentation','analysis']:
 sp=ROOT/'contexts'/c/'contracts-public/schemas'/f'{c}-public.schema.json'
 vp=ROOT/'contexts'/c/'contracts-public/examples/valid'/f'{c}-public.json'; ip=ROOT/'contexts'/c/'contracts-public/examples/invalid'/f'{c}-public.json'
 if not sp.exists() or not vp.exists() or not ip.exists():errors.append(f'missing public contract fixture {c}');continue
 sch=json.loads(sp.read_text()); val=json.loads(vp.read_text()); inv=json.loads(ip.read_text())
 if list(Draft202012Validator(sch).iter_errors(val)):errors.append(f'valid fixture fails {c}')
 if not list(Draft202012Validator(sch).iter_errors(inv)):errors.append(f'invalid fixture passes {c}')
# sync registry
r=subprocess.run([sys.executable,str(ROOT/'10-audit/sync_contract_registry.py'),'--check'],capture_output=True,text=True)
if r.returncode:errors.append('contract registry out of sync: '+r.stdout.strip())
required=['02-product/ROADMAP_BY_BOUNDED_CONTEXT.md','03-architecture/ddd/COMMANDS_AND_USE_CASES.md','03-architecture/ddd/PROCESS_MANAGERS.md','03-architecture/ddd/CONTEXT_DATA_OWNERSHIP.md','03-architecture/ddd/BOUNDARY_CONFORMANCE_CHECKLIST.md','10-audit/PHASE_C_REVALIDATION_REPORT_V2.md']
for x in required:
 if not (ROOT/x).exists():errors.append(f'missing {x}')
result={'phase':'C','review':'REVALIDATION_V2','status':'PASS' if not errors else 'FAIL','issue_rows':len(issues),'sprint_rows':len(sprints),'adr_rows':len(adrs),'contract_rows':len(contracts),'canonical_contexts':10,'platform_is_bounded_context':False,'errors':errors}
(ROOT/'10-audit/phase-c-validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2));sys.exit(1 if errors else 0)
