# Backlog do Bounded Context Editing

**Type:** `core`  
**Issues primárias:** `27`  
**Sprints relacionados:** `10`

Intenção de edição, AOI, máscaras, guidance, operações, revisões, aceite e reversão.

## Issues sob write ownership

| Issue | Título | Colaboradores | Classificação |
|---|---|---|---|
| [GEO-0104](../issues/GEO-0104.md) | Modelar EditJob e EditOperation | Processing | `cross_context_split` |
| [GEO-0306](../issues/GEO-0306.md) | Swipe antes/depois no mapa | Projects | `presentation_adapter` |
| [GEO-0606](../issues/GEO-0606.md) | Action badges contextuais | Projects | `presentation_adapter` |
| [GEO-0701](../issues/GEO-0701.md) | Brush, polígono e retângulo | Raster;Storage | `bounded_context` |
| [GEO-0702](../issues/GEO-0702.md) | Path/scribble edit | Raster;Storage | `bounded_context` |
| [GEO-0703](../issues/GEO-0703.md) | Editor de máscara | Raster;Storage | `bounded_context` |
| [GEO-0704](../issues/GEO-0704.md) | Export temporário de máscara/scribble | Raster;Storage | `bounded_context` |
| [GEO-0705](../issues/GEO-0705.md) | Ferramentas de markup assistido | Raster;Storage | `bounded_context` |
| [GEO-0706](../issues/GEO-0706.md) | Separação clean base/guidance | Raster;Storage | `bounded_context` |
| [GEO-0707](../issues/GEO-0707.md) | Reference assets na UI | Raster;Storage | `bounded_context` |
| [GEO-0708](../issues/GEO-0708.md) | Rasterização segura de marcações | Raster;Storage | `bounded_context` |
| [GEO-1102](../issues/GEO-1102.md) | Remove Feature | AI;Processing | `bounded_context` |
| [GEO-1103](../issues/GEO-1103.md) | Cleanup/Refine | AI;Processing | `bounded_context` |
| [GEO-1203](../issues/GEO-1203.md) | Quick Edit | AI;Processing | `bounded_context` |
| [GEO-1302](../issues/GEO-1302.md) | Path Guided Edit | AI;Processing | `bounded_context` |
| [GEO-1304](../issues/GEO-1304.md) | Validação outside-mask | AI;Raster | `domain_policy` |
| [GEO-1402](../issues/GEO-1402.md) | Replace Feature | AI;Processing | `bounded_context` |
| [GEO-1601](../issues/GEO-1601.md) | MaskCompositor | Raster | `bounded_context` |
| [GEO-1604](../issues/GEO-1604.md) | Preview antes de aceitar | Projects | `bounded_context` |
| [GEO-1605](../issues/GEO-1605.md) | Output image validator | Raster;AI | `domain_policy` |
| [GEO-1701](../issues/GEO-1701.md) | Pilha de histórico | Storage | `bounded_context` |
| [GEO-1702](../issues/GEO-1702.md) | Undo | Storage | `bounded_context` |
| [GEO-1703](../issues/GEO-1703.md) | Redo | Storage | `bounded_context` |
| [GEO-1704](../issues/GEO-1704.md) | Histórico visual | Storage | `bounded_context` |
| [GEO-2201](../issues/GEO-2201.md) | Slider antes/depois | Projects | `presentation_adapter` |
| [GEO-2404](../issues/GEO-2404.md) | Variações e escolha | AI;Storage | `bounded_context` |
| [GEO-2904](../issues/GEO-2904.md) | Limitar ROI grande | Raster;Processing | `domain_policy` |

## Regra de passagem

Nenhuma issue deste backlog pode ser implementada em pacote horizontal compartilhado. Cross-context collaboration requires a published contract/event and an explicit consumer slice.
