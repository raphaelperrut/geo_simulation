# Plano de arquivos — FOUND-0050

- **Issue:** Definir backup, restore e consistência
- **Owner primário:** `Storage`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.4 | `IMPLEMENTATION_OWNER` | YES | Planejar cobertura de banco, objetos, configs e manifests. |

## Arquivos por ocorrência

### FOUND-0050@A0.4

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0050.md` | Storage | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0050.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0050.md` | Storage | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0050/A0.4/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/storage/contracts-public/found_0050_definir_backup_restore_e_consistencia_persistence.json` | Storage | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Ampliação autorizada pelo Owner — tarefa vmpipe fd2e1afdd993

Issue #118 > file plan > test plan. Sem destino stale a reconciliar. Contrato "Definir": valida o schema, não sobe banco/serviço.

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/storage/domain/backup.py` | Storage | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/storage/tests/test_backup_restore.py` | Storage | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/storage/contracts-public/examples/valid/found-0050.json` | Storage | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/storage/contracts-public/examples/invalid/found-0050.json` | Storage | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | Storage | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv` | Storage | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | Storage | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | Storage | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/platform/contracts-kernel/contracts-manifest.json` | Storage | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0050_definir_backup_restore_e_consistencia_persistence.json` | Storage | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | Storage | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | Storage | `EXISTS` | NO |

As matrizes B/F de dependência e a de ocorrências não mudam: nenhum caminho de dependência foi alterado e o status da ocorrência permanece o da baseline documental. A `PHASE_F_ISSUE_REVIEW_MATRIX` passa FOUND-0050 a `DONE`. Contagem canônica em `occurrence_dependencies.py`: 2438 → 2450 linhas (DELIVERY 1070 → 1074; PHASE_F_ADMIN 1085 → 1093; EVIDENCE 283 inalterado). Nenhuma colisão removida. Rollback: remover o diff isolado antes da integração; depois, revert revisado, preservando evidência.
