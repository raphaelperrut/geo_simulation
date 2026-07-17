# Backlog do Bounded Context Projects

**Type:** `supporting`  
**Issues primárias:** `6`  
**Sprints relacionados:** `4`

Projetos, cenas e composição lógica de referências de camadas e ativos.

## Issues sob write ownership

| Issue | Título | Colaboradores | Classificação |
|---|---|---|---|
| [GEO-0101](../issues/GEO-0101.md) | Modelar Project, Scene e Layer | Raster;Storage | `bounded_context` |
| [GEO-0204](../issues/GEO-0204.md) | Endpoints de projeto | — | `bounded_context` |
| [GEO-0302](../issues/GEO-0302.md) | Integrar mapa | Raster | `presentation_adapter` |
| [GEO-0305](../issues/GEO-0305.md) | Painel de camadas | Raster | `presentation_adapter` |
| [GEO-2402](../issues/GEO-2402.md) | Painel simplificado | Processing | `presentation_adapter` |
| [GEO-2407](../issues/GEO-2407.md) | Painel de referências | Storage;Editing | `presentation_adapter` |

## Regra de passagem

Nenhuma issue deste backlog pode ser implementada em pacote horizontal compartilhado. Cross-context collaboration requires a published contract/event and an explicit consumer slice.
