# Plano de arquivos — FOUND-0023

- **Issue:** Modelar Artifact e lineage
- **Owner primário:** `Storage`
- **Status:** `IMPLEMENTED_WITH_VALIDATION_LIMITATIONS`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.2 | `IMPLEMENTATION_OWNER` | YES | Definir artefato imutável, hashes, relações e classificação. |

## Arquivos por ocorrência

### FOUND-0023@A0.2

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0023.md` | Storage | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0023.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0023.md` | Storage | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0023/A0.2/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/storage/contracts-public/found_0023_modelar_artifact_e_lineage_persistence.json` | Storage | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/storage/domain/artifact.py` | Storage | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/storage/tests/test_artifact.py` | Storage | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/storage/contracts-public/examples/valid/found-0023.json` | Storage | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/storage/contracts-public/examples/invalid/found-0023.json` | Storage | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | Storage | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | Storage | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | Storage | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/platform/contracts-kernel/contracts-manifest.json` | Storage | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0023_modelar_artifact_e_lineage_persistence.json` | Storage | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | Storage | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | Storage | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.


Ampliação autorizada pelo Owner (tarefa vmpipe 41c55c4cd90e): módulo `domain/artifact.py` (novo), testes, exemplos, manifesto/projeção `05-contracts` e reconciliação do 10-audit. O contrato de persistência referencia por `$ref` o `artifact.schema.json` (Artifact Contract v2.1), sem redefini-lo nem alterá-lo; `05-contracts/ARTIFACTS.md` não foi alterado. Retenção/tombstones/GC permanecem em FOUND-0024. Nenhuma escrita em Processing ou Raster; sem migration de runtime.
