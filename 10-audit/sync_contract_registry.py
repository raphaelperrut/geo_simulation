#!/usr/bin/env python3
from pathlib import Path
import shutil, hashlib, sys, json
ROOT=Path(__file__).resolve().parents[1]
M={
"identity":["IDENTITY_PUBLIC.md","identity-public.schema.json"],
"projects":["PROJECTS_PUBLIC.md","projects-public.schema.json"],
"catalog":["PROVIDER_POLICY.md","REMOTE_SOURCE.md","EDIT_CASE_REGISTRY.md","TEMPLATE_CONTRACT.md","TEMPLATE_LIFECYCLE.md","provider-policy.schema.json","remote-source.schema.json","edit-case-registry.schema.json","template-contract.schema.json","template-lifecycle.schema.json"],
"raster":["GEOSPATIAL_REFERENCE.md","GEOSPATIAL_METADATA.md","geospatial-reference.schema.json"],
"editing":["EDITING_PUBLIC.md","editing-public.schema.json"],
"segmentation":["SEGMENTATION_PUBLIC.md","segmentation-public.schema.json"],
"ai":["AI_BACKEND.md","CAPABILITY_REGISTRY.md","MODEL_MANIFEST.md","PROMPT_BUNDLE.md","ROUTING.md","ai-backend.schema.json","ai-backend-invocation.schema.json","capability-registry.schema.json","model-manifest.schema.json","prompt-bundle.schema.json","routing.schema.json"],
"storage":["ARTIFACTS.md","artifact.schema.json"],
"processing":["WORKFLOW_EXECUTION.md","EXECUTION_PLAN.md","JOBS.md","QUALITY_GATE.md","workflow-execution.schema.json","execution-plan.schema.json","quality-gate.schema.json"],
"analysis":["ANALYSIS_PUBLIC.md","analysis-public.schema.json"]}
M["../platform/contracts-kernel"]=["API.md","EVENTS.md","ERRORS.md","event-envelope.schema.json"]
check='--check' in sys.argv
errors=[]
for ctx,items in M.items():
    base=(ROOT/'contexts'/ctx/'contracts-public') if not ctx.startswith('..') else ROOT/'platform/contracts-kernel/contracts-public'
    for item in items:
        if item.endswith('.schema.json'):
            src=base/'schemas'/item; dst=ROOT/'05-contracts/schemas'/item
        else: src=base/item; dst=ROOT/'05-contracts'/item
        if not src.exists(): errors.append(f'missing source {src.relative_to(ROOT)}'); continue
        if check:
            if not dst.exists() or hashlib.sha256(src.read_bytes()).digest()!=hashlib.sha256(dst.read_bytes()).digest(): errors.append(f'out of sync {item}')
        else:
            dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,dst)
        if item.endswith('.schema.json'):
            stem=item.replace('.schema.json','.json')
            for typ in ('valid','invalid'):
                ex=base/'examples'/typ/stem
                if ex.exists():
                    out=ROOT/'05-contracts/examples'/typ/stem
                    if check:
                        if not out.exists() or hashlib.sha256(ex.read_bytes()).digest()!=hashlib.sha256(out.read_bytes()).digest(): errors.append(f'out of sync {typ}/{stem}')
                    else: out.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(ex,out)

# Supplemental contract resources (reference protocols, YAML and scenario examples).
for ctx in M:
    base=(ROOT/'contexts'/ctx/'contracts-public') if not ctx.startswith('..') else ROOT/'platform/contracts-kernel/contracts-public'
    for rel_dir in ('reference','examples/scenarios','examples/yaml','examples/conformance'):
        src_dir=base/rel_dir
        if not src_dir.exists():
            continue
        for src in src_dir.rglob('*'):
            if not src.is_file() or src.suffix == '.pyc' or '__pycache__' in src.parts:
                continue
            rel=src.relative_to(src_dir)
            dst=ROOT/'05-contracts'/rel_dir/rel
            if check:
                if not dst.exists() or hashlib.sha256(src.read_bytes()).digest()!=hashlib.sha256(dst.read_bytes()).digest():
                    errors.append(f'out of sync {rel_dir}/{rel.as_posix()}')
            else:
                dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,dst)

print(json.dumps({'status':'PASS' if not errors else 'FAIL','errors':errors},indent=2))
sys.exit(1 if errors else 0)
