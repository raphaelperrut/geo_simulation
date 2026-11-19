# Plano de arquivos — FOUND-0035

- **Issue:** Materializar Edit Case Registry Contract
- **Owner primário:** `Catalog`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.3 | `IMPLEMENTATION_OWNER` | YES | Definir schemas, capabilities, policies e gates por caso. |

## Arquivos por ocorrência

### FOUND-0035@A0.3

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0035.md` | Catalog | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0035.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0035.md` | Catalog | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0035/A0.3/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/contracts-public/found_0035_materializar_edit_case_registry_contract_persistence.json` | Catalog | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Ampliação autorizada — tarefa vmpipe 45ebab405801

Owner Catalog, writer único Codex/vmpipe; dispensa de preflight vmpipe (ADR-083).
Editing e AI permanecem consumidores read-only. Fontes: issue #103 e decisões do Owner.
O schema compartilhado `edit-case-registry.schema.json` não é alterado: o contrato de
persistência o reutiliza via `$ref` e adiciona somente binding de Artifact, lineage e metadata
de outbox. Adapter contém validação estrutural e checks de igualdade de binding, sem workflow
engine, storage ou dispatcher. Sem nova dependência, migration ou workflow. Banco em modo `CONTRACT`.

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/domain/edit_case_registry.py` | `Catalog` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/adapters/edit_case_registry.py` | `Catalog` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/tests/test_edit_case_registry.py` | `Catalog` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/contracts-public/examples/valid/found-0035.json` | `Catalog` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/contracts-public/examples/invalid/found-0035.json` | `Catalog` | `EXISTS` | `NO` |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0035_materializar_edit_case_registry_contract_persistence.json` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/contracts-manifest.json` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-e-validation.json` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
