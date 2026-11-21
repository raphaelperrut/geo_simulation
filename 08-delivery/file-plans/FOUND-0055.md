# Plano de arquivos — FOUND-0055

- **Issue:** Executar Architecture Conformance Review
- **Owner primário:** `PLATFORM`
- **Status:** `PLANNED_NOT_IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.4 | `VALIDATION_OWNER` | YES | Revisar aderência integral à baseline vigente: 80 ADRs registrados (79 Accepted, 1 Superseded), 15 contratos arquiteturais núcleo e artefatos normativos aplicáveis. |

## Arquivos por ocorrência

### FOUND-0055@A0.4

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0055.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0055.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0055.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0055/A0.4/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/10-audit/reviews/A0.4_ARCHITECTURE_CONFORMANCE_REVIEW.md` | QA | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/.github/workflows/architecture-boundaries.yml` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/architecture-doctor.json` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_DEPENDENCY_MATRIX.csv` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv` | PLATFORM | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

Reconciliação (issue > file plan): os 2 caminhos STALE `/tests/geo/test_found_0055_...py` e `/tests/ai/test_found_0055_...py` foram substituídos pela review markdown (issue de review, sem teste novo; precedente FOUND-0042). Ampliação PHASE_F_ADMIN autorizada pelo Owner (comentário da issue #123): `.github/workflows/architecture-boundaries.yml` recebe 4 steps adicionais (`make test`, `make security-baseline`, `make supply-chain`, `git diff --exit-code`), somente inserções, sem remover/relaxar steps. Registros derivados do 10-audit regenerados por `make audit-sync` e `validate_final_readiness.py --update`. Os `required_artifact` stale de FOUND-0056→FOUND-0055 (2 caminhos `/tests/geo|ai/test_found_0055_...py`) foram trocados pela review nas 4 matrizes de dependência (PHASE_B_ISSUE_DEPENDENCY, PHASE_F_DEPENDENCY, PHASE_F_ISSUE_REVIEW, PHASE_F_OCCURRENCE_REVIEW; 1 troca por matriz). Nenhuma escrita em `/contexts`.
