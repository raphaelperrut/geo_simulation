# Plano de arquivos — FOUND-0003

- **Issue:** Materializar bounded contexts e owners
- **Owner primário:** `PLATFORM`
- **Status:** `PLANNED_NOT_IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.1 | `IMPLEMENTATION_OWNER` | YES | Mapear módulos, tabelas, eventos e responsáveis por contexto. |

## Arquivos por ocorrência

### FOUND-0003@A0.1

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0003.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0003.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0003.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0003/A0.1/review.json` | QA | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/03-architecture/ddd/CONTEXT_OWNERSHIP_MATRIX.csv` | Architect | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `MODIFY_EXISTING` | `/03-architecture/ddd/CONTEXT_DATA_OWNERSHIP.md` | Architect | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.
