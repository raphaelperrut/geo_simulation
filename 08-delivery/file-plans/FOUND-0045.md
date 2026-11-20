# Plano de arquivos — FOUND-0045

- **Issue:** Definir pacote de diagnóstico por job
- **Owner primário:** `Processing`
- **Status:** `IMPLEMENTED`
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
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0045/A0.4/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/contracts-public/found_0045_definir_pacote_de_diagnostico_por_job_persistence.json` | API Contract Owner | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/domain/diagnostic_bundle.py` | Processing | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/tests/test_diagnostic_bundle.py` | Processing | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/contracts-public/examples/valid/found-0045.json` | API Contract Owner | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/contracts-public/examples/invalid/found-0045.json` | API Contract Owner | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0045_definir_pacote_de_diagnostico_por_job_persistence.json` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/contracts-manifest.json` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_COLLISION_REGISTER.csv` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | Processing | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Reconciliação de divergência — tarefa vmpipe 6a7bcf4a2ccb

As rows `DELIVERY` originais `/platform/observability/diagnostic_bundle.py`, `/05-contracts/schemas/diagnostic-bundle.schema.json` e `/tests/observability/test_diagnostic_bundle.py` estavam stale: fora de `/contexts/<ctx>/` o `/platform/` só aceita `contracts-kernel/contracts-manifest.json`, não existe `05-contracts/DIAGNOSTIC_BUNDLE.md` que torne o schema compartilhado, e os testes vivem em `/contexts/processing/tests`. Reconciliadas para o contrato per-issue, o domain e os testes em `/contexts/processing/`. Fonte: critérios/destinos da issue prevalecem sobre o file plan (decisão do dono). Consequência: `FCR-002` e `FCR-044` do registro de colisões deixam de existir (os caminhos stale passam a ter apenas a row da GEO-2605, cujo plano não foi alterado).

## Ampliação autorizada — tarefa vmpipe 6a7bcf4a2ccb

Owner Processing, writer único Claude/vmpipe. Aggregate `DiagnosticBundle` com dataclasses frozen (`LogEntry`, `MetricSample`, `ArtifactRef`), redaction central (`redact_text`), environment por allowlist, isolamento por tenant/job (fail-closed), ids opacos e lineage. AI e Storage permanecem read-only e não foram escritos. Sem nova dependência, migration ou workflow. Linhas adicionais acima: domain, testes, exemplos válido/inválido, projeção `05-contracts`, manifesto e artefatos derivados de auditoria.
