# Backlog do Bounded Context Raster

**Type:** `core`  
**Issues primárias:** `22`  
**Sprints relacionados:** `8`

Semântica geoespacial, grids, versões raster, patches, composição e pirâmides de tiles.

## Issues sob write ownership

| Issue | Título | Colaboradores | Classificação |
|---|---|---|---|
| [FOUND-0029](../issues/FOUND-0029.md) | Materializar Geospatial Reference Contract | Storage | `bounded_context` |
| [FOUND-0030](../issues/FOUND-0030.md) | Definir primitives tela–mapa–raster–pixel | Storage | `bounded_context` |
| [FOUND-0031](../issues/FOUND-0031.md) | Definir pipeline de validação COG | Storage | `bounded_context` |
| [GEO-0501](../issues/GEO-0501.md) | Leitura de GeoTIFF | Storage | `bounded_context` |
| [GEO-0502](../issues/GEO-0502.md) | Leitura de COG por janela | Storage | `bounded_context` |
| [GEO-0503](../issues/GEO-0503.md) | Conversão pixel ↔ coordenada | Storage | `bounded_context` |
| [GEO-0504](../issues/GEO-0504.md) | Extração de patch com contexto | Storage | `bounded_context` |
| [GEO-0505](../issues/GEO-0505.md) | Escrita de GeoTIFF composto | Storage | `bounded_context` |
| [GEO-0506](../issues/GEO-0506.md) | CaptureValidator geoespacial | Storage | `bounded_context` |
| [GEO-0507](../issues/GEO-0507.md) | Estimativa de resolução nativa | Storage | `bounded_context` |
| [GEO-0508](../issues/GEO-0508.md) | Pixel budget e tamanho adaptativo de patch | Storage | `bounded_context` |
| [GEO-0601](../issues/GEO-0601.md) | Criar TileAddress e TilePyramid | Projects;Storage | `bounded_context` |
| [GEO-0602](../issues/GEO-0602.md) | Extrair patch de fontes tileadas | Projects;Storage | `bounded_context` |
| [GEO-0603](../issues/GEO-0603.md) | Gerar overlay com alpha | Projects;Storage | `bounded_context` |
| [GEO-0604](../issues/GEO-0604.md) | Cortar overlay em tiles XYZ | Projects;Storage | `bounded_context` |
| [GEO-0605](../issues/GEO-0605.md) | Renderizar overlay no mapa | Projects;Storage | `bounded_context` |
| [GEO-1606](../issues/GEO-1606.md) | GeoTIFF writer resiliente | Storage | `bounded_context` |
| [GEO-2705](../issues/GEO-2705.md) | Harness de captura/exportação | Processing;Storage | `quality` |
| [GEO-2901](../issues/GEO-2901.md) | Otimizar extração de patches | Processing;Storage | `performance` |
| [GEO-2902](../issues/GEO-2902.md) | Otimizar overlay tiling | Processing;Storage | `performance` |
| [GEO-2907](../issues/GEO-2907.md) | Tiling com overlap e mosaicagem | Processing;Storage | `performance` |
| [GEO-3201](../issues/GEO-3201.md) | E2E sobre mosaico local | Processing;Storage | `e2e` |

## Regra de passagem

Nenhuma issue deste backlog pode ser implementada em pacote horizontal compartilhado. Cross-context collaboration requires a published contract/event and an explicit consumer slice.
