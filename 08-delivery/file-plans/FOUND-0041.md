# Plano de arquivos — FOUND-0041

- **Issue:** Materializar Model Manifest Contract
- **Owner primário:** `AI`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.3 | `IMPLEMENTATION_OWNER` | YES | Definir hash, licença, runtime, hardware, limites e aprovação. |

## Arquivos por ocorrência

### FOUND-0041@A0.3

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0041.md` | AI | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0041.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0041.md` | AI | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0041/A0.3/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/contracts-public/found_0041_materializar_model_manifest_contract.json` | AI Contract Owner | `EXISTS` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/contexts/ai/contracts-public/MODEL_MANIFEST.md` | AI Contract Owner | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `MODIFY_EXISTING` | `/contexts/ai/contracts-public/schemas/model-manifest.schema.json` | AI Contract Owner | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `MODIFY_EXISTING` | `/contexts/ai/contracts-public/examples/valid/model-manifest.json` | AI Contract Owner | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Reconciliação de divergência — tarefa vmpipe f93c16b270db

As rows `MODIFY_EXISTING` de `/contexts/ai/contracts-public/schemas/model-manifest.schema.json`, `/contexts/ai/contracts-public/examples/valid/model-manifest.json` e `/contexts/ai/contracts-public/MODEL_MANIFEST.md` são stale/aspiracionais: o schema compartilhado v2.0.0 já contém todos os campos ADR-081 e a semântica fail-closed (`allOf`). **Não foram escritas**; o contrato novo as reusa por `$ref`. Fonte: critérios da issue prevalecem sobre o file plan (decisão do dono; precedente FOUND-0038). As rows permanecem na matriz do 10-audit como registro histórico do plano original.

## Ampliação autorizada — tarefa vmpipe f93c16b270db

Owner AI, writer único Codex/vmpipe. Contrato único reusando por `$ref` `https://schemas.geosaas.local/v2/model-manifest.schema.json`, sem redeclarar `$defs`/enums/`allOf`. Domain com dataclasses frozen; adapter com validação estrutural e binding fail-closed (tag móvel, hash, elegibilidade cumulativa, EXPERIMENTAL até benchmark, seis dimensões). Sem nova dependência, migration ou workflow. Processing e Catalog não foram escritos.

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/domain/model_manifest.py` | `AI` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/adapters/model_manifest.py` | `AI` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/tests/test_model_manifest.py` | `AI` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/contracts-public/examples/valid/found-0041.json` | `AI Contract Owner` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/contracts-public/examples/invalid/found-0041.json` | `AI Contract Owner` | `EXISTS` | `NO` |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0041_materializar_model_manifest_contract.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/contracts-manifest.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | `AI` | `EXISTS` | `DOCUMENT_ONLY` |
