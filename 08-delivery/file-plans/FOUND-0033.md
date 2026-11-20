# Plano de arquivos — FOUND-0033

- **Issue:** Materializar Remote Source Gateway Contract
- **Owner primário:** `Catalog`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.3 | `IMPLEMENTATION_OWNER` | YES | Separar view/read/cache/capture/process/export e adapters. |

## Arquivos por ocorrência

### FOUND-0033@A0.3

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0033.md` | Catalog | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0033.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0033.md` | Catalog | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0033/A0.3/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/contracts-public/found_0033_materializar_remote_source_gateway_contract.json` | Geospatial Contract Owner | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Reconciliação de divergência — tarefa vmpipe a4e7671c9cef

As duas rows `DELIVERY` originais (`/platform/contracts-kernel/api/found_0033_materializar_remote_source_gateway_contract.yaml` e `/platform/geo-primitives/contracts/found_0033_materializar_remote_source_gateway_contract.json`) estavam stale: fora de `/contexts/<ctx>/`, `/platform/` só aceita `contracts-kernel/contracts-manifest.json`, e a API YAML não é destino legítimo (o contrato é JSON Schema com owner Catalog). Ambas colapsam em um único contrato JSON em `/contexts/catalog/contracts-public/`.

## Ampliação autorizada — tarefa vmpipe a4e7671c9cef

Owner Catalog, writer único Codex/vmpipe. Raster e Storage permanecem consumidores read-only e não foram escritos. Contrato único reusando por `$ref` `https://schemas.geosaas.local/v1/remote-source.schema.json` ao objeto inteiro, sem redeclarar `network_controls`, `$defs` nem modificar o schema compartilhado; adapter sem HTTP/egress.

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/domain/remote_source.py` | `Catalog` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/adapters/remote_source.py` | `Catalog` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/tests/test_remote_source.py` | `Catalog` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/contracts-public/examples/valid/found-0033.json` | `Catalog` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/contracts-public/examples/invalid/found-0033.json` | `Catalog` | `EXISTS` | `NO` |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0033_materializar_remote_source_gateway_contract.json` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/contracts-manifest.json` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-e-validation.json` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |

Reconciliação de auditoria (consequência direta): `required_artifact` das dependências de FOUND-0042 atualizado para os contratos reais em `PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv`, `PHASE_F_DEPENDENCY_MATRIX.csv`, `PHASE_F_ISSUE_REVIEW_MATRIX.csv` e `PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv`; `occurrence_dependencies.py` e hash em `PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` atualizados; `sync_contract_registry.py` e `validate_final_readiness.py --update` regenerados.
