# Plano de arquivos — FOUND-0053

- **Issue:** Criar matriz ADR–contrato–sprint–issue
- **Owner primário:** `PLATFORM`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.4 | `POLICY_OWNER` | YES | Garantir cobertura bidirecional e detectar órfãos. |

## Arquivos por ocorrência

### FOUND-0053@A0.4

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0053.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0053.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0053.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0053/A0.4/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/10-audit/ADR_CONTRACT_SPRINT_ISSUE_MATRIX.csv` | Architect/QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/10-audit/validate_traceability.py` | QA | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Ampliação autorizada pelo Owner — tarefa vmpipe 194534900df4

Issue #121 > file plan > test plan. Owner PLATFORM (transversal): só `10-audit/`, `08-delivery/` e `Makefile`; contextos consumidores permanecem read-only. Não há contrato novo (sem `sync_contract_registry.py`).

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `DELIVERY` | `CREATE_OR_MODIFY` | `/10-audit/tests/test_validate_traceability.py` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/Makefile` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | PLATFORM | `EXISTS` | NO |

`/Makefile` (alvo `test` ganhou `10-audit/tests`) é registrado como `PHASE_F_ADMIN`/`DOCUMENT_ONLY`, como FOUND-0048/0049, para não criar nova materialização em `DELIVERY` nem alterar a colisão FCR-004. As matrizes B/F de dependência e a de ocorrências não mudam. A `PHASE_F_ISSUE_REVIEW_MATRIX` passa FOUND-0053 a `DONE`. Contagem canônica em `occurrence_dependencies.py`, recontada do CSV: 2450 → 2458 linhas (+8); `DELIVERY` 1074 → 1075 (+1: teste); `PHASE_F_ADMIN` 1093 → 1100 (+7: 6 registros + Makefile); `EVIDENCE` 283 inalterado. Registro de colisões inalterado. O hash de `occurrence_dependencies.py` foi atualizado na attestation; `phase-f-validation.json` (`file_plan_rows`, `delivery_items`) e `final-readiness-validation.json` foram regenerados pelos validadores.
