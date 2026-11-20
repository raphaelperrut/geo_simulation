# Plano de arquivos — FOUND-0040

- **Issue:** Materializar Execution Plan Contract
- **Owner primário:** `AI`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.3 | `IMPLEMENTATION_OWNER` | YES | Definir DAG, recursos, políticas, backends e outputs. |

## Arquivos por ocorrência

### FOUND-0040@A0.3

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0040.md` | AI | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0040.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0040.md` | AI | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0040/A0.3/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/contracts-public/found_0040_materializar_execution_plan_contract.json` | AI Contract Owner | `EXISTS` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/contexts/processing/contracts-public/EXECUTION_PLAN.md` | Processing Contract Owner | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Reconciliação de divergência — tarefa vmpipe 033dd889ad28

A row `MODIFY_EXISTING` de `/contexts/processing/contracts-public/EXECUTION_PLAN.md` (Owner "Processing Contract Owner") é stale e fora do owner da issue (primário `AI`). **Não foi escrita.** Fonte da decisão: decisão do dono "altere só o contexto owner (AI) + reconciliação transversal"; Processing e Catalog permanecem consumidores read-only. A projeção normativa é `/05-contracts/EXECUTION_PLAN.md`, que o manifest define como cópia byte-igual do arquivo do Processing; por isso também não foi editada. O vínculo do novo contrato fica registrado no manifest e no `$ref` ao schema compartilhado. A row permanece na matriz do 10-audit apenas como registro histórico do plano original.

## Ampliação autorizada — tarefa vmpipe 033dd889ad28

Owner AI, writer único Codex/vmpipe. Fontes: issue #108 e decisões do Owner (critérios de aceite da issue prevalecem sobre o file plan). Contrato único (sem segundo contrato): reusa por `$ref` `execution-plan.schema.json` (schema do Processing, lido de `/05-contracts/schemas`, não alterado), sem redeclarar `$defs`/enums. Domain com dataclasses frozen; adapter com validação estrutural e binding (DAG acíclico, `plan_hash` reproduzível, ordem plan → mask.segment.v1 → compile → image.edit.v1, MaskPlan não satisfaz Mask Artifact, quality gate sem router, replanejamento com nova versão/hash). Sem nova dependência, migration ou workflow.

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/domain/execution_plan.py` | `AI` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/adapters/execution_plan.py` | `AI` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/tests/test_execution_plan.py` | `AI` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/contracts-public/examples/valid/found-0040.json` | `AI Contract Owner` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/contracts-public/examples/invalid/found-0040.json` | `AI Contract Owner` | `EXISTS` | `NO` |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0040_materializar_execution_plan_contract.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/contracts-manifest.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
