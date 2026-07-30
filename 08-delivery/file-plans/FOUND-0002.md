# Plano de arquivos — FOUND-0002

- **Issue:** Configurar regras automáticas de dependência
- **Owner primário:** `PLATFORM`
- **Status:** `IMPLEMENTED_AWAITING_REVIEW`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.1 | `IMPLEMENTATION_OWNER` | YES | Adicionar checks de ciclos, imports proibidos e boundaries no CI. |

## Arquivos por ocorrência

### FOUND-0002@A0.1

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0002.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0002.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0002.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0002/A0.1/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/tools/architecture/check_dependencies.py` | Platform | `EXISTS` | NO |
| `TEST_ONLY` | `CREATE_OR_MODIFY` | `/tools/architecture/tests/test_check_dependencies.py` | QA/Platform | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/.github/workflows/architecture-boundaries.yml` | DevOps/QA | `EXISTS` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/pyproject.toml` | Platform | `EXISTS` | NO |
| `GENERATED_UPDATE` | `MODIFY_EXISTING` | `/uv.lock` | Platform | `EXISTS` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/tools/toolchain/doctor.py` | Platform | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv` | QA/Platform | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_DEPENDENCY_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_COLLISION_REGISTER.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv` | QA | `EXISTS` | DOCUMENT_ONLY |
| `GENERATED_UPDATE` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | QA/Platform | `EXISTS` | DOCUMENT_ONLY |
| `GENERATED_UPDATE` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | QA/Platform | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.
