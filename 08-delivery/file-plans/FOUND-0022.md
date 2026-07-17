# Plano de arquivos — FOUND-0022

- **Issue:** Definir máquina de estados e cancelamento
- **Owner primário:** `Processing`
- **Status:** `PLANNED_NOT_IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.2 | `IMPLEMENTATION_OWNER` | YES | Codificar transições válidas, timeout e cancelamento cooperativo. |

## Arquivos por ocorrência

### FOUND-0022@A0.2

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0022.md` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0022.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0022.md` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0022/A0.2/review.json` | QA | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/platform/contracts-kernel/api/found_0022_definir_maquina_de_estados_e_cancelamento.yaml` | API Contract Owner | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/contracts-public/found_0022_definir_maquina_de_estados_e_cancelamento_persistence.json` | Processing | `PLANNED_NOT_CREATED` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.
