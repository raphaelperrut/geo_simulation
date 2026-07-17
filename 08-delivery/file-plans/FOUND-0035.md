# Plano de arquivos — FOUND-0035

- **Issue:** Materializar Edit Case Registry Contract
- **Owner primário:** `Catalog`
- **Status:** `PLANNED_NOT_IMPLEMENTED`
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
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0035/A0.3/review.json` | QA | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/contracts-public/found_0035_materializar_edit_case_registry_contract_persistence.json` | Catalog | `PLANNED_NOT_CREATED` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.
