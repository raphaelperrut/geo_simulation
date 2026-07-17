# Matriz de rastreabilidade — Fase A

**Data:** 2026-07-15  
**Escopo:** ADRs 001–040, contratos e issues fundacionais.

| ADR | Tema | Contratos diretos | Issues fundacionais |
|---|---|---|---|
| ADR-001 | Mapa | — | — |
| ADR-002 | Jobs | — | — |
| ADR-003 | Objetos | `ARTIFACTS.md` | FOUND-0025 |
| ADR-004 | Estado frontend | — | — |
| ADR-005 | Edição | — | FOUND-0030 |
| ADR-006 | SDXL/ControlNet | — | — |
| ADR-007 | Identidade | — | FOUND-0016 |
| ADR-008 | Deploy inicial | — | — |
| ADR-009 | Fontes externas | `PROVIDER_POLICY.md`, `REMOTE_SOURCE.md` | FOUND-0032 |
| ADR-010 | Model serving | `AI_BACKEND.md`, `MODEL_MANIFEST.md` | — |
| ADR-011 | Estrutura do monorepo e ownership modular | — | FOUND-0001, FOUND-0004, FOUND-0008 |
| ADR-012 | Direção de dependências e arquitetura hexagonal | — | FOUND-0002, FOUND-0004, FOUND-0005, FOUND-0009, FOUND-0010 |
| ADR-013 | Bounded contexts e ownership de dados | — | FOUND-0003 |
| ADR-014 | Multi-tenancy desde a primeira migration | — | FOUND-0015 |
| ADR-015 | Autorização contextual e menor privilégio | `PROVIDER_POLICY.md` | FOUND-0016 |
| ADR-016 | Unit of Work e Transactional Outbox | `EVENTS.md`, `WORKFLOW_EXECUTION.md` | FOUND-0017, FOUND-0018, FOUND-0026, FOUND-0027 |
| ADR-017 | Modelo de execução WorkflowRun–Operation–Job–TaskAttempt | `EXECUTION_PLAN.md`, `JOBS.md` | FOUND-0019, FOUND-0020 |
| ADR-018 | Idempotência, deduplicação e replay seguro | — | FOUND-0021 |
| ADR-019 | Máquina de estados e cancelamento cooperativo de jobs | `JOBS.md`, `WORKFLOW_EXECUTION.md` | FOUND-0020, FOUND-0022 |
| ADR-020 | Artifact Contract, imutabilidade e lineage | `ARTIFACTS.md`, `GEOSPATIAL_METADATA.md` | FOUND-0023, FOUND-0025 |
| ADR-021 | Retenção, expiração e coleta de artefatos | `ARTIFACTS.md` | FOUND-0024 |
| ADR-022 | COG como formato raster canônico de publicação | `ARTIFACTS.md`, `GEOSPATIAL_METADATA.md`, `GEOSPATIAL_REFERENCE.md` | FOUND-0031 |
| ADR-023 | Contrato de referência geoespacial e semântica de grade | `GEOSPATIAL_METADATA.md`, `GEOSPATIAL_REFERENCE.md` | FOUND-0029, FOUND-0030 |
| ADR-024 | Remote Source Gateway | `PROVIDER_POLICY.md`, `REMOTE_SOURCE.md` | FOUND-0032, FOUND-0033 |
| ADR-025 | Prompt Bundle como entrada reproduzível | `EXECUTION_PLAN.md`, `PROMPT_BUNDLE.md` | FOUND-0034 |
| ADR-026 | Edit Case Registry | `EDIT_CASE_REGISTRY.md` | FOUND-0035 |
| ADR-027 | Ciclo de vida e compilação de templates | `TEMPLATE_LIFECYCLE.md` | FOUND-0036 |
| ADR-028 | AI Backend Contract | `AI_BACKEND.md` | FOUND-0037 |
| ADR-029 | Capability Registry | `CAPABILITY_REGISTRY.md`, `ROUTING.md` | FOUND-0038 |
| ADR-030 | Política de roteamento de IA | `ROUTING.md` | FOUND-0039 |
| ADR-031 | Execution Plan imutável | `EXECUTION_PLAN.md` | FOUND-0040 |
| ADR-032 | Quality Gate Contract | `QUALITY_GATE.md` | FOUND-0043 |
| ADR-033 | Model Manifest e imutabilidade de checkpoints | `AI_BACKEND.md`, `MODEL_MANIFEST.md` | FOUND-0041 |
| ADR-034 | Observabilidade ponta a ponta | `EVENTS.md` | FOUND-0026, FOUND-0045, FOUND-0046, FOUND-0047 |
| ADR-035 | Taxonomia de erros e pacote de diagnóstico | `ERRORS.md` | FOUND-0044, FOUND-0045 |
| ADR-036 | Segurança, segredos e cadeia de suprimentos | — | FOUND-0048, FOUND-0049 |
| ADR-037 | API-first e independência de clientes | `API.md` | FOUND-0006, FOUND-0051 |
| ADR-038 | Ownership de schema e disciplina de migrations | — | FOUND-0007, FOUND-0027 |
| ADR-039 | Backup, disaster recovery e objetivos de recuperação | — | FOUND-0050 |
| ADR-040 | Cliente GIS opcional e fronteiras de integração | — | FOUND-0052 |

## Cobertura complementar

- ADRs sem contrato direto continuam cobertos por documentos arquiteturais e/ou issues de conformance.
- `FOUND-0053` e `FOUND-0054` devem transformar esta matriz em validação automatizada no A0.4.
- Requisitos da Fase B serão adicionados como coluna/ligação sem alterar os IDs existentes.
