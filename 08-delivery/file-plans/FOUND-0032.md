# Plano de arquivos — FOUND-0032

- **Issue:** Materializar Provider Policy Contract
- **Owner primário:** `Catalog`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.3 | `IMPLEMENTATION_OWNER` | YES | Codificar capacidades, decisões, attestations e snapshots. |

## Arquivos por ocorrência

### FOUND-0032@A0.3

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0032.md` | Catalog | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0032.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0032.md` | Catalog | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0032/A0.3/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/contracts-public/found_0032_materializar_provider_policy_contract.json` | Geospatial Contract Owner | `EXISTS` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/05-contracts/PROVIDER_POLICY.md` | Security/Legal | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `MODIFY_EXISTING` | `/05-contracts/schemas/provider-policy.schema.json` | Contract Owner | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `MODIFY_EXISTING` | `/05-contracts/examples/valid/provider-policy.json` | QA | `EXISTS` | DOCUMENT_ONLY |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Reconciliação de divergência — tarefa vmpipe 7c8e64a6d113

A row `DELIVERY` original `/platform/geo-primitives/contracts/found_0032_materializar_provider_policy_contract.json` estava stale: fora de `/contexts/<ctx>/`, `/platform/` só aceita `contracts-kernel/contracts-manifest.json` e `geo-primitives` contém apenas README. Reconciliada para `/contexts/catalog/contracts-public/found_0032_materializar_provider_policy_contract.json` (mesmo filename; padrão FOUND-0029). As rows `MODIFY_EXISTING` sobre `05-contracts/PROVIDER_POLICY.md`, `05-contracts/schemas/provider-policy.schema.json` e `05-contracts/examples/valid/provider-policy.json` são aspiracionais: o schema compartilhado já está `APPROVED` e é reusado via `$ref`, sem modificação de conteúdo. Critérios da issue prevalecem sobre o file plan (decisão do dono).

## Ampliação autorizada — tarefa vmpipe 7c8e64a6d113

Owner Catalog, writer único Codex/vmpipe. Raster e Storage permanecem consumidores read-only e não foram escritos. Contrato único reusando por `$ref` `https://schemas.geosaas.local/v1/provider-policy.schema.json`, sem redeclarar enums/`$defs`/capabilities; adiciona somente binding de Artifact, lineage, metadata de outbox e tenancy. Domain com dataclasses frozen (DataSource, ProviderPolicy, LicenseAttestation); adapter com validação estrutural e checks de igualdade de binding, sem workflow engine, storage ou dispatcher. Sem nova dependência, migration ou workflow. Geo em modo `CONTRACT`.

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/domain/provider_policy.py` | `Catalog` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/adapters/provider_policy.py` | `Catalog` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/tests/test_provider_policy.py` | `Catalog` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/contracts-public/examples/valid/found-0032.json` | `Catalog` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/catalog/contracts-public/examples/invalid/found-0032.json` | `Catalog` | `EXISTS` | `NO` |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0032_materializar_provider_policy_contract.json` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/contracts-manifest.json` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-e-validation.json` | `Catalog` | `EXISTS` | `DOCUMENT_ONLY` |

Reconciliação de auditoria (consequência direta): o caminho stale em `required_artifact` da dependência FOUND-0033→FOUND-0032 foi atualizado para o contrato real em `PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv`, `PHASE_F_DEPENDENCY_MATRIX.csv`, `PHASE_F_ISSUE_REVIEW_MATRIX.csv` e `PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv` (padrão FOUND-0029). `phase-e-validation.json` foi revalidado e não precisou de alteração.
