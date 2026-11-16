# Plano de arquivos — FOUND-0017

- **Issue:** Criar abstração de Unit of Work
- **Owner primário:** `Processing`
- **Status:** `IMPLEMENTED_WITH_VALIDATION_LIMITATIONS`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.2 | `IMPLEMENTATION_OWNER` | YES | Definir boundary transacional e ports sem acoplamento ao ORM. |

## Arquivos por ocorrência

### FOUND-0017@A0.2

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0017.md` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0017.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0017.md` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0017/A0.2/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/contracts-public/found_0017_criar_abstracao_de_unit_of_work_persistence.json` | Processing | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/domain/unit_of_work.py` | Processing | `EXISTS` | YES |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/tests/test_unit_of_work.py` | Processing | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/contracts-public/examples/valid/found-0017.json` | Processing | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/contracts-public/examples/invalid/found-0017.json` | Processing | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | Processing | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | Processing | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | Processing | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/platform/contracts-kernel/contracts-manifest.json` | Processing | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0017_criar_abstracao_de_unit_of_work_persistence.json` | Processing | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | Processing | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | Processing | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

Ampliação autorizada pelo Owner (tarefa vmpipe 88107babc644): ports em `domain/unit_of_work.py`, testes, exemplos, manifesto/projeção `05-contracts` e reconciliação do 10-audit; nenhuma escrita em Storage nem migration de runtime.
