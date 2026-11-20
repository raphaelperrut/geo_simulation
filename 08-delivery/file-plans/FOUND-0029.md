# Plano de arquivos — FOUND-0029

- **Issue:** Materializar Geospatial Reference Contract
- **Owner primário:** `Raster`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.3 | `IMPLEMENTATION_OWNER` | YES | Transformar invariantes de CRS/grade em schemas e fixtures. |

## Arquivos por ocorrência

### FOUND-0029@A0.3

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0029.md` | Raster | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0029.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0029.md` | Raster | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0029/A0.3/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/raster/contracts-public/found_0029_materializar_geospatial_reference_contract.json` | Geospatial Contract Owner | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Reconciliação de divergência — tarefa vmpipe 128ff5ce8498

A row `DELIVERY` original apontava `/platform/geo-primitives/contracts/found_0029_materializar_geospatial_reference_contract.json`, caminho stale: está fora de `/contexts/<ctx>/`, `/platform/` só aceita `contracts-kernel/contracts-manifest.json` e `geo-primitives` contém apenas README. O destino foi reconciliado para `/contexts/raster/contracts-public/found_0029_materializar_geospatial_reference_contract.json`, um dos destinos normativos da issue (`/contexts/raster/contracts-public`). Fonte: critérios/destinos da issue prevalecem sobre o file plan (decisão do dono); a row correspondente da matriz do 10-audit foi atualizada.

## Ampliação autorizada — tarefa vmpipe 128ff5ce8498

Owner Raster, writer único Codex/vmpipe. Contrato único reusando por `$ref` `https://schemas.geosaas.local/v1/geospatial-reference.schema.json`, sem redeclarar `$defs`/enums. Domain com dataclasses frozen (RasterDataset, GridSpec, PatchSpec, TilePyramid); adapter com validação estrutural e binding ADR-023. Storage permanece consumidor read-only e não foi escrito. Sem nova dependência, migration ou workflow.

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/raster/domain/geospatial_reference.py` | `Raster` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/raster/adapters/geospatial_reference.py` | `Raster` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/raster/tests/test_geospatial_reference.py` | `Raster` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/raster/contracts-public/examples/valid/found-0029.json` | `Geospatial Contract Owner` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/raster/contracts-public/examples/invalid/found-0029.json` | `Geospatial Contract Owner` | `EXISTS` | `NO` |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0029_materializar_geospatial_reference_contract.json` | `Raster` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/contracts-manifest.json` | `Raster` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | `Raster` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | `Raster` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | `Raster` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | `Raster` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | `Raster` | `EXISTS` | `DOCUMENT_ONLY` |
