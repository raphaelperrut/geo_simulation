# Plano de arquivos — FOUND-0030

- **Issue:** Definir primitives tela–mapa–raster–pixel
- **Owner primário:** `Raster`
- **Status:** `PLANNED_NOT_IMPLEMENTED`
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
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0030/A0.3/review.json` | QA | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/apps/web/src/contracts/found_0030_definir_primitives_telamaparasterpixel.ts` | Frontend/API Contract Owner | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/platform/geo-primitives/contracts/found_0030_definir_primitives_telamaparasterpixel.json` | Geospatial Contract Owner | `PLANNED_NOT_CREATED` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.
