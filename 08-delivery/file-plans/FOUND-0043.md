# Plano de arquivos — FOUND-0043

- **Issue:** Materializar Quality Gate Contract
- **Owner primário:** `Processing`
- **Status:** `PLANNED_NOT_IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.4 | `IMPLEMENTATION_OWNER` | YES | Definir métricas, thresholds, evidências e overrides. |

## Arquivos por ocorrência

### FOUND-0043@A0.4

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0043.md` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0043.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0043.md` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0043/A0.4/review.json` | QA | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/05-contracts/QUALITY_GATE.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `MODIFY_EXISTING` | `/05-contracts/schemas/quality-gate.schema.json` | QA/Contract Owner | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/tests/conformance/test_quality_gate_contract.py` | QA | `PLANNED_NOT_CREATED` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.
