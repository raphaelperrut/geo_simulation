# Plano de arquivos — FOUND-0037

- **Issue:** Materializar AI Backend Contract
- **Owner primário:** `AI`
- **Status:** `PLANNED_NOT_IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.3 | `IMPLEMENTATION_OWNER` | YES | Criar interface normalizada sem tipos específicos de modelo. |

## Arquivos por ocorrência

### FOUND-0037@A0.3

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0037.md` | AI | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0037.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0037.md` | AI | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0037/A0.3/review.json` | QA | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/contracts-public/found_0037_materializar_ai_backend_contract.json` | AI Contract Owner | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/contexts/ai/contracts-public/AI_BACKEND.md` | AI Contract Owner | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `CREATE_NEW` | `/contexts/ai/contracts-public/PLANNER_RESULT.md` | AI Contract Owner | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `CREATE_NEW` | `/contexts/ai/contracts-public/schemas/planner-result.schema.json` | AI Contract Owner | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `CREATE_NEW` | `/contexts/ai/contracts-public/examples/valid/planner-result.json` | AI Contract Owner | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `CREATE_NEW` | `/contexts/ai/contracts-public/examples/invalid/planner-result.json` | AI Contract Owner | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Ampliação autorizada — tarefa vmpipe 801fec7a1eae

Owner AI, writer único Codex/vmpipe; dispensa de preflight vmpipe (ADR-083). Fontes: issue #105 e decisões do Owner.
Processing e Catalog permanecem consumidores read-only. Emenda ADR-081 aprovada, não reaberta. O contrato de persistência é wrapper que reusa por `$ref` o descriptor e o wire (sem redeclarar `interface_methods` nem `$defs`); `PlannerResult.v1` é referenciado só por `contract_ref` nominal. Domain com dataclasses frozen e adapter com validação estrutural e checks de binding, sem workflow, storage ou dispatcher. Sem nova dependência, migration ou workflow.

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/domain/ai_backend.py` | `AI` | `PLANNED_NOT_CREATED` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/adapters/ai_backend.py` | `AI` | `PLANNED_NOT_CREATED` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/tests/test_ai_backend.py` | `AI` | `PLANNED_NOT_CREATED` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/contracts-public/examples/valid/found-0037.json` | `AI Contract Owner` | `PLANNED_NOT_CREATED` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/contracts-public/examples/invalid/found-0037.json` | `AI Contract Owner` | `PLANNED_NOT_CREATED` | `NO` |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0037_materializar_ai_backend_contract.json` | `AI` | `PLANNED_NOT_CREATED` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/05-contracts/AI_BACKEND.md` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/contracts-manifest.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-e-validation.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
