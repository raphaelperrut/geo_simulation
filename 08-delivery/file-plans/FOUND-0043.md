# Plano de arquivos — FOUND-0043

- **Issue:** Materializar Quality Gate Contract
- **Owner primário:** `Processing`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.4 | `IMPLEMENTATION_OWNER` | YES | Definir métricas, thresholds, evidências e overrides. |

## Arquivos por ocorrência

### FOUND-0043@A0.4

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0043.md` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0043.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0043.md` | Processing | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0043/A0.4/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/05-contracts/QUALITY_GATE.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `MODIFY_EXISTING` | `/05-contracts/schemas/quality-gate.schema.json` | QA/Contract Owner | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/tests/test_quality_gate.py` | Processing | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Reconciliação de divergência — tarefa vmpipe afefb6dc7078

- O caminho `/tests/conformance/test_quality_gate_contract.py` é stale (o diretório raiz `/tests/` não existe); a row virou `/contexts/processing/tests/test_quality_gate.py`.
- As rows `MODIFY_EXISTING` de `/05-contracts/QUALITY_GATE.md` e `/05-contracts/schemas/quality-gate.schema.json` são aspiracionais: o schema compartilhado (v1.0.0, APPROVED) é reusado por `$ref` e **não foi alterado**; o `QUALITY_GATE.md` também não. Fonte: critérios da issue e decisões do Owner.
- AI e Storage são consumidores read-only; nada foi escrito neles. `/platform/geo-primitives/` e `/platform/contracts-kernel/api/` não foram escritos.

## Ampliação autorizada — tarefa vmpipe afefb6dc7078

Owner Processing. Contrato único, `$ref` ao `quality-gate.schema.json` sem redeclarar enums/`$defs`.

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/contracts-public/found_0043_materializar_quality_gate_contract.json` | `Processing Contract Owner` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/domain/quality_gate.py` | `Processing` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/contracts-public/examples/valid/found-0043.json` | `Processing Contract Owner` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/processing/contracts-public/examples/invalid/found-0043.json` | `Processing Contract Owner` | `EXISTS` | `NO` |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0043_materializar_quality_gate_contract.json` | `Processing` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/contracts-manifest.json` | `Processing` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | `Processing` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | `Processing` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | `Processing` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | `Processing` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | `Processing` | `EXISTS` | `DOCUMENT_ONLY` |
