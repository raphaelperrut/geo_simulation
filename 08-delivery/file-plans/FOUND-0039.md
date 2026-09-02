# Plano de arquivos — FOUND-0039

- **Issue:** Materializar Routing Contract
- **Owner primário:** `AI`
- **Status:** `PLANNED_NOT_IMPLEMENTED`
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
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0039/A0.3/review.json` | QA | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/ai/contracts-public/found_0039_materializar_routing_contract.json` | AI Contract Owner | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/contexts/ai/contracts-public/ROUTING.md` | AI Contract Owner | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.
