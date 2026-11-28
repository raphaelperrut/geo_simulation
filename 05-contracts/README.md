# Contratos públicos — release registry

**Source of truth:** `contexts/<context>/contracts-public/` and `platform/contracts-kernel/contracts-public/`.  
**This directory:** generated compatibility/release bundle validated by `10-audit/sync_contract_registry.py --check`. Do not edit a generated copy without updating the producer-owned source.

## Specification Suite vigente

A Fase E está consolidada em [`PHASE_E_SPECIFICATION_SUITE.md`](PHASE_E_SPECIFICATION_SUITE.md).

### Contratos núcleo

1. [`ARTIFACTS.md`](ARTIFACTS.md) — v2.0.0;
2. [`WORKFLOW_EXECUTION.md`](WORKFLOW_EXECUTION.md) — v1.0.0;
3. [`PROVIDER_POLICY.md`](PROVIDER_POLICY.md) — v1.0.0;
4. [`REMOTE_SOURCE.md`](REMOTE_SOURCE.md) — v1.0.0;
5. [`GEOSPATIAL_REFERENCE.md`](GEOSPATIAL_REFERENCE.md) — v1.0.0;
6. [`PROMPT_BUNDLE.md`](PROMPT_BUNDLE.md) — v2.0.0;
7. [`EDIT_CASE_REGISTRY.md`](EDIT_CASE_REGISTRY.md) — v2.0.0;
8. [`TEMPLATE_CONTRACT.md`](TEMPLATE_CONTRACT.md) — v1.0.0;
9. [`TEMPLATE_LIFECYCLE.md`](TEMPLATE_LIFECYCLE.md) — v2.0.0;
10. [`AI_BACKEND.md`](AI_BACKEND.md) — v2.1.0, com schemas de descriptor e invocation;
11. [`CAPABILITY_REGISTRY.md`](CAPABILITY_REGISTRY.md) — v1.2.0;
12. [`ROUTING.md`](ROUTING.md) — v1.0.0;
13. [`EXECUTION_PLAN.md`](EXECUTION_PLAN.md) — v1.0.0;
14. [`QUALITY_GATE.md`](QUALITY_GATE.md) — v1.0.0;
15. [`MODEL_MANIFEST.md`](MODEL_MANIFEST.md) — v2.0.0;
16. [`PLANNER_RESULT.md`](PLANNER_RESULT.md) — v1.0.0.

Contratos de suporte: `API.md`, `ERRORS.md`, `EVENTS.md`, `JOBS.md` e `GEOSPATIAL_METADATA.md`.
PlannerResult foi incorporado pela ADR-081 no mesmo registry producer-owned; não
constitui um segundo sistema de contratos.

## Versionamento

Os contratos possuem versionamento independente. A Fase E elevou PromptBundle, Edit Case Registry, Template Lifecycle, AIBackend e Artifact Contract para major v2 por introduzir semântica executável e campos incompatíveis com os resumos anteriores. O Template Contract foi criado em v1.0.0.

Alteração incompatível exige major version, changelog, migration, rollback, fixtures de compatibilidade e aprovação arquitetural. Nenhum consumidor pode depender de `latest` durante execução ou replay.

## Diretórios executáveis

- `schemas/`: JSON Schema Draft 2020-12;
- `examples/valid/`: fixtures que devem validar;
- `examples/invalid/`: fixtures que devem falhar;
- `examples/yaml/`: autoria YAML segura convertível para JSON;
- `examples/scenarios/`: dez mensagens wire do AIBackend e corpus positivo/negativo dos oito Artifact profiles;
- `examples/conformance/`: golden vectors de canonicalização e hash;
- `reference/`: bindings de referência não substitutivos do wire contract;
- `../10-audit/validate_phase_e.py`: validator específico da Fase E.

## Ownership DDD

Consulte `CONTEXT_OWNERSHIP.md`. O producer context é o único owner semântico do contrato; consumidores não promovem DTOs a entities locais equivalentes.
