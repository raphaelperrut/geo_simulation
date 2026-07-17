# Backlog do Bounded Context Analysis

**Type:** `core`  
**Issues primárias:** `10`  
**Sprints relacionados:** `4`

Índices, medidas, operações espaciais, mudanças e relatórios analíticos.

## Issues sob write ownership

| Issue | Título | Colaboradores | Classificação |
|---|---|---|---|
| [GEO-2001](../issues/GEO-2001.md) | Band mapping | Raster;Projects;Segmentation | `bounded_context` |
| [GEO-2002](../issues/GEO-2002.md) | Calcular índices | Raster;Projects;Segmentation | `bounded_context` |
| [GEO-2003](../issues/GEO-2003.md) | Índices RGB aproximados | Raster;Projects;Segmentation | `bounded_context` |
| [GEO-2004](../issues/GEO-2004.md) | Estatísticas zonais | Raster;Projects;Segmentation | `bounded_context` |
| [GEO-2101](../issues/GEO-2101.md) | Medidas geométricas | Projects;Storage | `bounded_context` |
| [GEO-2102](../issues/GEO-2102.md) | Operações espaciais | Projects;Storage | `bounded_context` |
| [GEO-2103](../issues/GEO-2103.md) | Relatórios analíticos | Projects;Storage | `bounded_context` |
| [GEO-2202](../issues/GEO-2202.md) | Diferença visual e por classe | Editing;Segmentation;Storage | `bounded_context` |
| [GEO-2203](../issues/GEO-2203.md) | Relatório de cenário | Editing;Segmentation;Storage | `bounded_context` |
| [GEO-3205](../issues/GEO-3205.md) | E2E análise | Processing;Raster | `e2e` |

## Regra de passagem

Nenhuma issue deste backlog pode ser implementada em pacote horizontal compartilhado. Cross-context collaboration requires a published contract/event and an explicit consumer slice.
