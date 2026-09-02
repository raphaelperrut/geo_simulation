# Fase E — Specification Suite

**Status:** `COMPLETE / REVALIDATED / APPROVED`

A Fase E transforma conceitos arquiteturais em contratos implementáveis e testáveis. Os documentos normativos são producer-owned em `contexts/<context>/contracts-public/`; esta pasta contém o release bundle sincronizado.

## Contratos principais

| Especificação | Owner | Versão | Schema | Escopo principal |
|---|---|---:|---|---|
| [Prompt Bundle](PROMPT_BUNDLE.md) | AI | 2.0.0 | `schemas/prompt-bundle.schema.json` | JSON/YAML, slots, hash, assinatura, herança, composição, compilação, validação e compatibilidade |
| [Edit Case Registry](EDIT_CASE_REGISTRY.md) | Catalog | 2.0.0 | `schemas/edit-case-registry.schema.json` | estado, lifecycle, workflow, schema, validação, versionamento, rollback e evidências |
| [AI Backend](AI_BACKEND.md) | AI | 2.0.0 | `schemas/ai-backend.schema.json` + `schemas/ai-backend-invocation.schema.json` | `supports() → estimate() → execute() → validate() → publish()` |
| [Template Contract](TEMPLATE_CONTRACT.md) | Catalog | 1.0.0 | `schemas/template-contract.schema.json` | slots, fragments, inheritance, composition, hints, outputs, policy e compiler |
| [Template Lifecycle](TEMPLATE_LIFECYCLE.md) | Catalog | 2.0.0 | `schemas/template-lifecycle.schema.json` | estados, gates, depreciação, bloqueio e rollback |
| [Artifact Contract](ARTIFACTS.md) | Storage | 2.1.0 | `schemas/artifact.schema.json` | oito perfis existentes + provenance sintética fail-closed para visual AI-modified |

## Recursos executáveis

- 23 fixtures válidos e 23 inválidos: `examples/valid/` e `examples/invalid/`;
- autoria YAML do PromptBundle: `examples/yaml/prompt-bundle.yaml`;
- dez mensagens wire do AIBackend: `examples/scenarios/{supports,estimate,execute,validate,publish}-{request,response}.json`;
- corpus dos oito Artifact profiles: `examples/scenarios/artifact-profiles/`;
- golden vector de canonicalização/hash: `examples/conformance/`;
- binding Python de referência: `reference/ai_backend_protocol.py`;
- validator: `../10-audit/validate_phase_e.py`;
- matriz: `../10-audit/PHASE_E_SPECIFICATION_MATRIX.csv`;
- relatório: `../10-audit/PHASE_E_SPECIFICATIONS_REPORT.md`.

### Emenda ADR-081

`PlannerResult.v1` (`PLANNER_RESULT.md` + schema + fixtures) integra o registry
canônico como contrato de suporte ao planning. A matriz histórica das seis
especificações da Fase E é preservada; a validação geral inclui PlannerResult,
Capability Registry v1.1 e Model Manifest v2.

### Emenda ADR-082

Artifact Contract v2.1 adiciona classificação explícita do conteúdo e
`synthetic_provenance`. `AI_MODIFIED_VISUAL_IMAGE` publicável exige C2PA/hard
binding, invisible-watermark soft binding, self-verification e referência
verificada ao DeliveryManifest; raster analítico/científico permanece sem
watermark em pixels. Não foi criado segundo sistema de contratos.

## Regra de autoridade

Markdown define semântica e invariantes; JSON Schema define forma mecânica; fixtures e validators definem conformidade demonstrável. Divergência é blocker e deve ser corrigida no producer-owned source antes de sincronizar o release registry.
