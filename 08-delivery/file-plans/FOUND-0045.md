# Plano de arquivos — FOUND-0045

- **Issue:** Definir pacote de diagnóstico por job
- **Owner primário:** `Processing`
- **Status:** `PLANNED_NOT_IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.4 | `IMPLEMENTATION_OWNER` | YES | Especificar logs, metrics, environment e artefatos redigidos. |

## Arquivos por ocorrência

### FOUND-0045@A0.4

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0045.md` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0045.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0045.md` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0045/A0.4/review.json` | QA | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/platform/observability/diagnostic_bundle.py` | SRE | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/05-contracts/schemas/diagnostic-bundle.schema.json` | SRE/Contract Owner | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/tests/observability/test_diagnostic_bundle.py` | QA/SRE | `PLANNED_NOT_CREATED` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.
