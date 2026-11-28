#!/usr/bin/env python3
from __future__ import annotations
import hashlib, json, re, sys
from pathlib import Path
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from repository_scan import iter_repository_files

ROOT=Path(__file__).resolve().parents[1]
errors=[]

schemas={p.stem.replace('.schema',''):p for p in (ROOT/'05-contracts'/'schemas').glob('*.schema.json')}
schema_registry = Registry().with_resources(
    (schema['$id'], Resource.from_contents(schema))
    for schema in (json.loads(path.read_text(encoding='utf-8')) for path in schemas.values())
)
for key,p in schemas.items():
    data=json.loads(p.read_text(encoding='utf-8'))
    try: Draft202012Validator.check_schema(data)
    except Exception as e: errors.append(f'invalid schema {p.name}: {e}')

mapping={key:key for key in schemas}
for ex in (ROOT/'05-contracts'/'examples'/'valid').glob('*.json'):
    key=ex.stem; schema=json.loads(schemas[mapping[key]].read_text(encoding='utf-8')); instance=json.loads(ex.read_text(encoding='utf-8'))
    errs=list(Draft202012Validator(schema, registry=schema_registry).iter_errors(instance))
    if errs: errors.append(f'valid fixture failed {ex.name}: {errs[0].message}')
for ex in (ROOT/'05-contracts'/'examples'/'invalid').glob('*.json'):
    key=ex.stem; schema=json.loads(schemas[mapping[key]].read_text(encoding='utf-8')); instance=json.loads(ex.read_text(encoding='utf-8'))
    if not list(Draft202012Validator(schema, registry=schema_registry).iter_errors(instance)): errors.append(f'invalid fixture passed {ex.name}')

# IDs/counts
adrs=sorted((ROOT/'03-architecture'/'adrs').glob('ADR-[0-9][0-9][0-9]-*.md'))
adr_ids=[int(re.search(r'ADR-(\d{3})',p.name).group(1)) for p in adrs]
if adr_ids[:40]!=list(range(1,41)) or len(adr_ids)<40: errors.append(f'ADR-001..040 baseline missing or reordered: {adr_ids}')
found=sorted((ROOT/'08-delivery'/'issues').glob('FOUND-*.md'))
found_ids=[int(re.search(r'FOUND-(\d{4})',p.name).group(1)) for p in found]
if found_ids!=list(range(1,57)): errors.append('FOUND ids not 1..56')

# Relative markdown links
link_re=re.compile(r'\[[^\]]*\]\(([^)]+)\)')
for p in iter_repository_files(ROOT, '*.md'):
    text=p.read_text(encoding='utf-8',errors='ignore')
    for target in link_re.findall(text):
        target=target.split('#',1)[0]
        if not target or '://' in target or target.startswith('mailto:'):
            continue
        q=(p.parent/target).resolve()
        try: q.relative_to(ROOT.resolve())
        except ValueError: continue
        if not q.exists(): errors.append(f'broken link {p.relative_to(ROOT)} -> {target}')

# Required literal controls from AR report
required={
'identity':['Principal','UserIdentity','OrganizationMembership','service accounts'],
'provider':['can_view','can_cache_temporarily','can_persist_source_pixels','can_use_for_inference','can_create_derivative','can_export_composite','can_export_source_pixels','maximum_cache_ttl','required_attribution','required_attestation'],
'artifact':['artifact_id','storage_uri','synthetic_status','source_artifact_ids','metadata_schema_version'],
'idempotency':['idempotency_key','operation_fingerprint','input_hash','attempt_number','compare-and-set'],
'cancel':['PENDING','QUEUED','RUNNING','SUCCEEDED','FAILED','CANCEL_REQUESTED','CANCELLED','TIMED_OUT','BLOCKED','progress_phase','completion_disposition'],
'events':['DomainEvent','IntegrationEvent','TaskMessage','ProgressEvent','AuditEvent'],
'history':['EditRevision','parent_revision_id'],
'retention':['ephemeral','project','audit','legal_hold','benchmark','model_cache'],
'capabilities':['supported_operations','supported_modalities','supports_mask','supports_scribble','supports_reference_images','maximum_pixels','required_vram_mb','supported_dtypes','license_status','production_status','quality_profile','timeout_profile'],
'gates':['import-linter','complexidade ciclomática','secret scanning','dependency scanning','dead code']}
all_text='\n'.join(p.read_text(encoding='utf-8',errors='ignore') for p in iter_repository_files(ROOT) if p.suffix.lower() in {'.md','.json','.csv'}).lower()
for group,terms in required.items():
    for term in terms:
        if term.lower() not in all_text: errors.append(f'missing AR control {group}: {term}')

result={'status':'PASS' if not errors else 'FAIL','checks':{'schemas':len(schemas),'valid_examples':len(list((ROOT/'05-contracts'/'examples'/'valid').glob('*.json'))),'invalid_examples':len(list((ROOT/'05-contracts'/'examples'/'invalid').glob('*.json'))),'adrs':len(adrs),'found_issues':len(found),'broken_or_other_errors':len(errors)},'errors':errors}
(ROOT/'10-audit'/'phase-a-validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
sys.exit(0 if not errors else 1)
