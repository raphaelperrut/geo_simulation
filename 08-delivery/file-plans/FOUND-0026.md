# Plano de arquivos — FOUND-0026

- **Issue:** Definir envelope de eventos e correlação
- **Owner primário:** `Processing`
- **Status:** `IMPLEMENTED_WITH_VALIDATION_LIMITATIONS`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.2 | `IMPLEMENTATION_OWNER` | YES | Versionar eventos, causation/correlation e escopo. |

## Arquivos por ocorrência

### FOUND-0026@A0.2

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0026.md` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0026.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0026.md` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0026/A0.2/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/contracts-public/found_0026_definir_envelope_de_eventos_e_correlacao_persistence.json` | Processing | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/domain/event_envelope.py` | Processing | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/tests/test_event_envelope.py` | Processing | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/contracts-public/examples/valid/found-0026.json` | Processing | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/contracts-public/examples/invalid/found-0026.json` | Processing | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | Processing | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | Processing | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | Processing | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/platform/contracts-kernel/contracts-manifest.json` | Processing | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0026_definir_envelope_de_eventos_e_correlacao_persistence.json` | Processing | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | Processing | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | Processing | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.


Ampliação autorizada pelo Owner (tarefa vmpipe a2a19549ec53): módulo `domain/event_envelope.py` (novo), testes, exemplos, manifesto/projeção `05-contracts` e reconciliação do 10-audit. Correção do caminho STALE `/platform/contracts-kernel/api/found_0026_..._envelope....yaml` para o contrato JSON Schema em `/contexts/processing/contracts-public/`. O contrato reutiliza `event-envelope.schema.json` por `$ref` sem redefinir campos; `EVENTS.md` não foi alterado. Sem recriar outbox/dispatcher/retry (FOUND-0018); `published_at` é preenchido pelo publisher. Nenhuma escrita em Storage; sem migration de runtime.
