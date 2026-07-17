# Backlog do Bounded Context Segmentation

**Type:** `core`  
**Issues primárias:** `13`  
**Sprints relacionados:** `3`

Seleção semântica, classificação e vetorização derivada com rastreabilidade.

## Issues sob write ownership

| Issue | Título | Colaboradores | Classificação |
|---|---|---|---|
| [GEO-0801](../issues/GEO-0801.md) | SegmentationService | Raster;AI;Storage | `bounded_context` |
| [GEO-0802](../issues/GEO-0802.md) | SAM 3 por ponto/box | Raster;AI;Storage | `bounded_context` |
| [GEO-0803](../issues/GEO-0803.md) | SAM 3 por texto/conceito | Raster;AI;Storage | `bounded_context` |
| [GEO-0804](../issues/GEO-0804.md) | SAM 3 por exemplar | Raster;AI;Storage | `bounded_context` |
| [GEO-0805](../issues/GEO-0805.md) | SAMGeo | Raster;AI;Storage | `bounded_context` |
| [GEO-1801](../issues/GEO-1801.md) | Modelo semântico inicial | Raster;Storage | `bounded_context` |
| [GEO-1802](../issues/GEO-1802.md) | Raster classificado | Raster;Storage | `bounded_context` |
| [GEO-1803](../issues/GEO-1803.md) | Correção manual da classificação | Raster;Storage | `bounded_context` |
| [GEO-1901](../issues/GEO-1901.md) | Polygonize | Raster;Storage | `bounded_context` |
| [GEO-1902](../issues/GEO-1902.md) | Skeletonize/vetorização linear | Raster;Storage | `bounded_context` |
| [GEO-1903](../issues/GEO-1903.md) | Export vetorial | Raster;Storage | `bounded_context` |
| [GEO-1904](../issues/GEO-1904.md) | Vetorização por cor com eyedropper | Raster;Storage | `bounded_context` |
| [GEO-2706](../issues/GEO-2706.md) | Harness de vetorização por cor | Processing | `quality` |

## Regra de passagem

Nenhuma issue deste backlog pode ser implementada em pacote horizontal compartilhado. Cross-context collaboration requires a published contract/event and an explicit consumer slice.
