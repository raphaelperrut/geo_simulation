# Plano de arquivos — FOUND-0012

- **Issue:** Criar templates de handoff e rollback fundacional
- **Owner primário:** `PLATFORM`
- **Status:** `PLANNED_NOT_IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.1 | `IMPLEMENTATION_OWNER` | YES | Exigir evidências, comandos, riscos e retorno em toda entrega. |

## Arquivos por ocorrência

### FOUND-0012@A0.1

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0012.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0012.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0012.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0012/A0.1/review.json` | QA | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/07-templates/HANDOFF.md` | Tech Lead | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/07-templates/ROLLBACK.md` | SRE/QA | `PLANNED_NOT_CREATED` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.
