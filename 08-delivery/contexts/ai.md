# Backlog do Bounded Context AI

**Type:** `supporting`  
**Issues primárias:** `25`  
**Sprints relacionados:** `11`

Modelos, capabilities, prompt bundles, roteamento e invocações normalizadas.

## Issues sob write ownership

| Issue | Título | Colaboradores | Classificação |
|---|---|---|---|
| [FOUND-0034](../issues/FOUND-0034.md) | Materializar Prompt Bundle Contract | Catalog;Editing | `bounded_context` |
| [FOUND-0037](../issues/FOUND-0037.md) | Materializar AI Backend Contract | Processing;Catalog | `bounded_context` |
| [FOUND-0038](../issues/FOUND-0038.md) | Materializar Capability Registry | Processing;Catalog | `bounded_context` |
| [FOUND-0039](../issues/FOUND-0039.md) | Materializar Routing Contract | Processing;Catalog | `bounded_context` |
| [FOUND-0040](../issues/FOUND-0040.md) | Materializar Execution Plan Contract | Processing;Catalog | `bounded_context` |
| [FOUND-0041](../issues/FOUND-0041.md) | Materializar Model Manifest Contract | Processing;Catalog | `bounded_context` |
| [GEO-0105](../issues/GEO-0105.md) | Criar contratos dos backends | Processing | `bounded_context` |
| [GEO-0107](../issues/GEO-0107.md) | Contrato PromptBundle | Catalog;Editing | `bounded_context` |
| [GEO-1001](../issues/GEO-1001.md) | Implementar EditRouter | Catalog;Processing;Editing | `bounded_context` |
| [GEO-1002](../issues/GEO-1002.md) | Matriz operação × backend | Catalog;Processing;Editing | `bounded_context` |
| [GEO-1004](../issues/GEO-1004.md) | Router audit | Catalog;Processing;Editing | `bounded_context` |
| [GEO-1005](../issues/GEO-1005.md) | Roteamento com hints de template | Catalog;Processing;Editing | `bounded_context` |
| [GEO-1006](../issues/GEO-1006.md) | Roteamento dirigido por template | Catalog;Processing;Editing | `bounded_context` |
| [GEO-1007](../issues/GEO-1007.md) | Model Manager | Catalog;Processing;Editing | `bounded_context` |
| [GEO-1101](../issues/GEO-1101.md) | Adapter LaMa | Editing | `adapter` |
| [GEO-1201](../issues/GEO-1201.md) | Selecionar versão e licença | Catalog | `governance` |
| [GEO-1202](../issues/GEO-1202.md) | Adapter QwenImageEditBackend | Editing | `adapter` |
| [GEO-1301](../issues/GEO-1301.md) | Adapter ComfyUI/SDXL | Editing | `adapter` |
| [GEO-1401](../issues/GEO-1401.md) | Adapter PowerPaint | Editing | `adapter` |
| [GEO-1403](../issues/GEO-1403.md) | Benchmark PowerPaint vs Qwen | Processing | `quality` |
| [GEO-1501](../issues/GEO-1501.md) | Execução local real | Processing;Analysis | `experimental` |
| [GEO-1502](../issues/GEO-1502.md) | Adapter Text2Earth | Processing;Analysis | `experimental` |
| [GEO-1503](../issues/GEO-1503.md) | Harness de land-use change | Processing;Analysis | `experimental` |
| [GEO-2403](../issues/GEO-2403.md) | Prompt assistant local | Catalog;Editing | `bounded_context` |
| [GEO-3204](../issues/GEO-3204.md) | E2E múltiplos backends | Processing;Editing | `e2e` |

## Regra de passagem

Nenhuma issue deste backlog pode ser implementada em pacote horizontal compartilhado. Cross-context collaboration requires a published contract/event and an explicit consumer slice.
