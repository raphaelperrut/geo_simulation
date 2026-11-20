# Plano de arquivos — FOUND-0039

- **Issue:** Materializar Routing Contract
- **Owner primário:** `AI`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.3 | `IMPLEMENTATION_OWNER` | YES | Definir seleção determinística, rejected candidates e fallback. |

## Arquivos por ocorrência

### FOUND-0039@A0.3

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0039.md` | AI | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0039.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0039.md` | AI | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0039/A0.3/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/contracts-public/found_0039_materializar_routing_contract.json` | AI Contract Owner | `EXISTS` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/contexts/ai/contracts-public/ROUTING.md` | AI Contract Owner | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Ampliação autorizada — tarefa vmpipe 7716aedf4fe8

Owner AI, writer único Codex/vmpipe. Fontes: issue #107 e decisões do Owner. Processing e Catalog permanecem consumidores read-only. Emenda ADR-081 aprovada, não reaberta. Contrato único de decisão/política (sem segundo contrato): reusa por `$ref` `routing.schema.json` e a `production_status` do Capability Registry, sem redeclarar `$defs`/enums compartilhados. Domain com dataclasses frozen e adapter com validação estrutural e checks de binding (hash determinístico, limite de fallback do PromptBundle, fallback visível, experimental não substitui produção), sem workflow, storage ou dispatcher. Sem nova dependência, migration ou workflow.

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/domain/routing.py` | `AI` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/adapters/routing.py` | `AI` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/tests/test_routing.py` | `AI` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/contracts-public/examples/valid/found-0039.json` | `AI Contract Owner` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/contracts-public/examples/invalid/found-0039.json` | `AI Contract Owner` | `EXISTS` | `NO` |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0039_materializar_routing_contract.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/05-contracts/ROUTING.md` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/contracts-manifest.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-e-validation.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
