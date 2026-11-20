# Plano de arquivos — FOUND-0042

- **Issue:** Executar review independente dos contratos geo/IA
- **Owner primário:** `PLATFORM`
- **Status:** `IMPLEMENTED_WITH_VALIDATION_LIMITATIONS`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.3 | `VALIDATION_OWNER` | YES | Emitir gate PASS/FAIL antes do A0.4. |

## Arquivos por ocorrência

### FOUND-0042@A0.3

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0042.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0042.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0042.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0042/A0.3/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/10-audit/reviews/A0.3_GEO_AI_CONTRACTS_REVIEW.md` | QA | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | PLATFORM | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

Reconciliação (issue > file plan): os 2 caminhos STALE `/tests/geo/test_found_0042_...py` e `/tests/ai/test_found_0042_...py` foram substituídos pela review markdown, pois a issue é de review (gates `ISSUE_COMPLETENESS_REVIEW`, sem teste novo; precedente FOUND-0028). Também reconciliados os `required_artifact` stale de FOUND-0040 e FOUND-0041 nas 4 matrizes de dependência. Nenhuma escrita em `/contexts/raster|catalog|ai` (consumidores).
