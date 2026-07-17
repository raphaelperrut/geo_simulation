# Backlog do Bounded Context Processing

**Type:** `supporting`  
**Issues primárias:** `32`  
**Sprints relacionados:** `12`

Workflows, planos, jobs, tentativas, quotas e process managers cross-context.

## Issues sob write ownership

| Issue | Título | Colaboradores | Classificação |
|---|---|---|---|
| [FOUND-0017](../issues/FOUND-0017.md) | Criar abstração de Unit of Work | Storage | `bounded_context` |
| [FOUND-0018](../issues/FOUND-0018.md) | Definir Transactional Outbox | Storage | `bounded_context` |
| [FOUND-0019](../issues/FOUND-0019.md) | Modelar WorkflowRun e Operation | Storage | `bounded_context` |
| [FOUND-0020](../issues/FOUND-0020.md) | Modelar Job e TaskAttempt | Storage | `bounded_context` |
| [FOUND-0021](../issues/FOUND-0021.md) | Definir idempotência e fingerprints | Storage | `bounded_context` |
| [FOUND-0022](../issues/FOUND-0022.md) | Definir máquina de estados e cancelamento | Storage | `bounded_context` |
| [FOUND-0026](../issues/FOUND-0026.md) | Definir envelope de eventos e correlação | Storage | `bounded_context` |
| [FOUND-0027](../issues/FOUND-0027.md) | Criar testes de contrato de persistência e outbox | Storage | `bounded_context` |
| [FOUND-0043](../issues/FOUND-0043.md) | Materializar Quality Gate Contract | AI;Storage | `platform_application` |
| [FOUND-0044](../issues/FOUND-0044.md) | Definir taxonomia de erros | AI;Storage | `platform_application` |
| [FOUND-0045](../issues/FOUND-0045.md) | Definir pacote de diagnóstico por job | AI;Storage | `platform_application` |
| [FOUND-0046](../issues/FOUND-0046.md) | Definir convenções de logs estruturados | AI;Storage | `platform_application` |
| [FOUND-0047](../issues/FOUND-0047.md) | Definir métricas e traces ponta a ponta | AI;Storage | `platform_application` |
| [GEO-0206](../issues/GEO-0206.md) | RunRegistry e estrutura de artefatos | Storage | `cross_context_integration` |
| [GEO-0901](../issues/GEO-0901.md) | Configurar Redis + worker | — | `platform_adapter` |
| [GEO-0902](../issues/GEO-0902.md) | Lifecycle de EditJob | Editing | `bounded_context` |
| [GEO-0904](../issues/GEO-0904.md) | Progresso em tempo real | — | `bounded_context` |
| [GEO-1603](../issues/GEO-1603.md) | Publicar overlay tiles | Raster;Storage | `cross_context_process` |
| [GEO-2301](../issues/GEO-2301.md) | Export PNG composto | Raster;Storage | `cross_context_process` |
| [GEO-2302](../issues/GEO-2302.md) | Export GeoTIFF composto | Raster;Storage | `cross_context_process` |
| [GEO-2303](../issues/GEO-2303.md) | Export COG | Raster;Storage | `cross_context_process` |
| [GEO-2408](../issues/GEO-2408.md) | Microinterações de geração | Editing;AI | `presentation_adapter` |
| [GEO-2503](../issues/GEO-2503.md) | Quotas | Identity | `bounded_context` |
| [GEO-2601](../issues/GEO-2601.md) | Logs estruturados | Identity;Storage;AI | `operations` |
| [GEO-2602](../issues/GEO-2602.md) | Métricas | Identity;Storage;AI | `operations` |
| [GEO-2603](../issues/GEO-2603.md) | Tracing | Identity;Storage;AI | `operations` |
| [GEO-2604](../issues/GEO-2604.md) | Dashboard operacional | Identity;Storage;AI | `operations` |
| [GEO-2605](../issues/GEO-2605.md) | Pacote de diagnóstico por job | Identity;Storage;AI | `operations` |
| [GEO-2606](../issues/GEO-2606.md) | Taxonomia de erros | Identity;Storage;AI | `operations` |
| [GEO-2903](../issues/GEO-2903.md) | Otimizar fila GPU | AI | `performance` |
| [GEO-3206](../issues/GEO-3206.md) | E2E exportação e auditoria | Storage;Catalog | `e2e` |
| [GEO-3303](../issues/GEO-3303.md) | Monitoramento produção | Storage;AI | `operations` |

## Regra de passagem

Nenhuma issue deste backlog pode ser implementada em pacote horizontal compartilhado. Cross-context collaboration requires a published contract/event and an explicit consumer slice.
