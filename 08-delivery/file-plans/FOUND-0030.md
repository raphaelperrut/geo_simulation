# Plano de arquivos — FOUND-0030

- **Issue:** Definir primitives tela–mapa–raster–pixel
- **Owner primário:** `Raster`
- **Status:** `IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.3 | `IMPLEMENTATION_OWNER` | YES | Centralizar transformações e testes numéricos conhecidos. |

## Arquivos por ocorrência

### FOUND-0030@A0.3

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0030.md` | Raster | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0030.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0030.md` | Raster | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0030/A0.3/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/raster/contracts-public/found_0030_definir_primitives_telamaparasterpixel.json` | Geospatial Contract Owner | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Reconciliação de divergência — tarefa vmpipe 9f91737632b8

As duas rows `DELIVERY` originais estavam stale. (1) `/platform/geo-primitives/contracts/found_0030_definir_primitives_telamaparasterpixel.json`: fora de `/contexts/<ctx>/`, `/platform/` só aceita `contracts-kernel/contracts-manifest.json` e `geo-primitives` contém apenas README; reconciliada para `/contexts/raster/contracts-public/found_0030_definir_primitives_telamaparasterpixel.json`, destino normativo da issue (`/contexts/raster/contracts-public`). (2) `/apps/web/src/contracts/found_0030_definir_primitives_telamaparasterpixel.ts`: fora do contexto owner; a superfície Frontend é `CONTRACT`, não um bounded context nos slices, e o contrato JSON do Raster é o artefato único que a cobre; row removida, nada escrito em `/apps/web/`. As duas rows colapsam em UM contrato. Fonte: critérios/destinos da issue prevalecem sobre o file plan (decisão do dono); a matriz do 10-audit foi atualizada. Dependência FOUND-0029 já integrada (PR #347), contrato real em `/contexts/raster/contracts-public/found_0029_materializar_geospatial_reference_contract.json`.

## Ampliação autorizada — tarefa vmpipe 9f91737632b8

Owner Raster, writer único Codex/vmpipe. Contrato único reusando por `$ref` `https://schemas.geosaas.local/v1/geospatial-reference.schema.json`, sem redeclarar `$defs`/enums. Domain com dataclasses frozen (AffineTransform, ScreenViewport, PixelGrid, TransformChain); adapter com validação estrutural e execução dos golden tests. Storage permanece consumidor read-only e não foi escrito. Sem nova dependência, migration ou workflow.

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/raster/domain/screen_map_raster_pixel.py` | `Raster` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/raster/adapters/screen_map_raster_pixel.py` | `Raster` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/raster/tests/test_screen_map_raster_pixel.py` | `Raster` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/raster/contracts-public/examples/valid/found-0030.json` | `Geospatial Contract Owner` | `EXISTS` | `NO` |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/contexts/raster/contracts-public/examples/invalid/found-0030.json` | `Geospatial Contract Owner` | `EXISTS` | `NO` |
| `PHASE_F_ADMIN` | `CREATE_OR_MODIFY` | `/05-contracts/found_0030_definir_primitives_telamaparasterpixel.json` | `Raster` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/platform/contracts-kernel/contracts-manifest.json` | `Raster` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | `Raster` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | `Raster` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | `Raster` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/occurrence_dependencies.py` | `Raster` | `EXISTS` | `DOCUMENT_ONLY` |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` | `Raster` | `EXISTS` | `DOCUMENT_ONLY` |
