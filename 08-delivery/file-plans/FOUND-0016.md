# Plano de arquivos — FOUND-0016

- **Issue:** Definir autorização contextual server-side
- **Owner primário:** `Identity`
- **Status:** `IMPLEMENTED_CONTRACT_ONLY`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.2 | `IMPLEMENTATION_OWNER` | YES | Especificar policy checks e matriz papel×escopo×capacidade. |

## Arquivos por ocorrência

### FOUND-0016@A0.2

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0016.md` | `Identity` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0016.md` | `QA` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0016.md` | `Identity` | `EXISTS` | `DOCUMENT_ONLY` |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0016/A0.2/review.json` | `QA` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/identity/contracts-public/found_0016_definir_autorizacao_contextual_server_side.json` | `API Contract Owner` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/identity/domain/authorization.py` | `Identity` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/identity/tests/test_authorization.py` | `Identity` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/identity/contracts-public/schemas/authorization-public.schema.json` | `Identity` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/identity/contracts-public/examples/valid/authorization-public.json` | `Identity` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/identity/contracts-public/examples/invalid/authorization-public.json` | `Identity` | `EXISTS` | `NO` |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0016/gates/AC-FOUND-0016-GATE-01.json` | `QA` | `EXISTS` | `NO` |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0016/gates/AC-FOUND-0016-GATE-02.json` | `QA` | `EXISTS` | `NO` |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0016/gates/AC-FOUND-0016-GATE-03.json` | `QA` | `EXISTS` | `NO` |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0016/gates/AC-FOUND-0016-GATE-04.json` | `QA` | `EXISTS` | `NO` |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0016/gates/AC-FOUND-0016-GATE-05.json` | `QA` | `EXISTS` | `NO` |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0016/gates/AC-FOUND-0016-GATE-06.json` | `QA` | `EXISTS` | `NO` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | `QA` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/contracts-manifest.json` | `QA` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | `QA` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | `QA` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0016_definir_autorizacao_contextual_server_side.json` | `Identity` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/schemas/authorization-public.schema.json` | `Identity` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/manifest.json` | `QA` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv` | `QA` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv` | `QA` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv` | `QA` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_DEPENDENCY_MATRIX.csv` | `QA` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | `QA` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-a-validation.json` | `QA` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-b-validation.json` | `QA` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-c-validation.json` | `QA` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-d-validation.json` | `QA` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-e-validation.json` | `QA` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-g-validation.json` | `QA` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/examples/valid/authorization-public.json` | `Identity` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/examples/invalid/authorization-public.json` | `Identity` | `EXISTS` | `DOCUMENT_ONLY` |

| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | QA | `EXISTS` | DOCUMENT_ONLY |

Fonte: issue #84 > file plan, AGENTS.md, precedente FOUND-0015 e README contracts-kernel. Owner autoriza ampliação exata para testes e reconciliação. Identity é o único owner semântico; QA mantém apenas registros administrativos derivados. Sem runtime, FK, migration ou escrita em Projects.
