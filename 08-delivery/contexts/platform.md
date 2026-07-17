# Backlog transversal de plataforma

**Issues:** `51`

Este backlog contém composition roots, UI, API, workers, CI/CD, segurança, observabilidade, testes e governança. `PLATFORM` não é Bounded Context e não possui aggregate/schema de negócio.

| Issue | Título | Contextos impactados | Classificação |
|---|---|---|---|
| [FOUND-0001](../issues/FOUND-0001.md) | Materializar o layout normativo do monorepo | — | `cross_context_foundation` |
| [FOUND-0002](../issues/FOUND-0002.md) | Configurar regras automáticas de dependência | — | `cross_context_foundation` |
| [FOUND-0003](../issues/FOUND-0003.md) | Materializar bounded contexts e owners | — | `cross_context_foundation` |
| [FOUND-0004](../issues/FOUND-0004.md) | Definir convenções de módulos e limite de tamanho | — | `cross_context_foundation` |
| [FOUND-0005](../issues/FOUND-0005.md) | Gerar skeleton de domain e application | — | `cross_context_foundation` |
| [FOUND-0006](../issues/FOUND-0006.md) | Centralizar contratos compartilhados | — | `cross_context_foundation` |
| [FOUND-0007](../issues/FOUND-0007.md) | Definir ownership de migrations | — | `cross_context_foundation` |
| [FOUND-0008](../issues/FOUND-0008.md) | Configurar lint, typecheck e formatting unificados | — | `cross_context_foundation` |
| [FOUND-0009](../issues/FOUND-0009.md) | Configurar testes por camada e package | — | `cross_context_foundation` |
| [FOUND-0010](../issues/FOUND-0010.md) | Criar harness mínimo de arquitetura | — | `cross_context_foundation` |
| [FOUND-0011](../issues/FOUND-0011.md) | Definir política de branches, worktrees e ownership | — | `cross_context_foundation` |
| [FOUND-0012](../issues/FOUND-0012.md) | Criar templates de handoff e rollback fundacional | — | `cross_context_foundation` |
| [FOUND-0013](../issues/FOUND-0013.md) | Atualizar AGENTS e context packs para A0 | — | `cross_context_foundation` |
| [FOUND-0014](../issues/FOUND-0014.md) | Executar review independente da fundação modular | — | `cross_context_foundation` |
| [FOUND-0028](../issues/FOUND-0028.md) | Executar review independente de tenancy e execução | Identity;Processing;Storage | `cross_context_review` |
| [FOUND-0042](../issues/FOUND-0042.md) | Executar review independente dos contratos geo/IA | Raster;Catalog;AI | `cross_context_review` |
| [FOUND-0048](../issues/FOUND-0048.md) | Definir baseline de segurança e segredos | — | `platform_security` |
| [FOUND-0049](../issues/FOUND-0049.md) | Definir supply-chain gates e SBOM | — | `platform_security` |
| [FOUND-0051](../issues/FOUND-0051.md) | Definir API-first e geração de clientes | Identity;Projects;Catalog;Raster;Editing;Segmentation;AI;Storage;Processing;Analysis | `integration_architecture` |
| [FOUND-0052](../issues/FOUND-0052.md) | Definir fronteira do cliente GIS opcional | Identity;Projects;Catalog;Raster;Editing;Segmentation;AI;Storage;Processing;Analysis | `integration_architecture` |
| [FOUND-0053](../issues/FOUND-0053.md) | Criar matriz ADR–contrato–sprint–issue | Identity;Projects;Catalog;Raster;Editing;Segmentation;AI;Storage;Processing;Analysis | `cross_context_governance` |
| [FOUND-0054](../issues/FOUND-0054.md) | Criar doctor documental da arquitetura | Identity;Projects;Catalog;Raster;Editing;Segmentation;AI;Storage;Processing;Analysis | `cross_context_governance` |
| [FOUND-0055](../issues/FOUND-0055.md) | Executar Architecture Conformance Review | Identity;Projects;Catalog;Raster;Editing;Segmentation;AI;Storage;Processing;Analysis | `cross_context_governance` |
| [FOUND-0056](../issues/FOUND-0056.md) | Emitir gate A0 Ready for Implementation Planning | Identity;Projects;Catalog;Raster;Editing;Segmentation;AI;Storage;Processing;Analysis | `cross_context_governance` |
| [GEO-0001](../issues/GEO-0001.md) | Criar monorepo modular | — | `delivery_or_platform` |
| [GEO-0002](../issues/GEO-0002.md) | Documentar DDD e bounded contexts | — | `delivery_or_platform` |
| [GEO-0003](../issues/GEO-0003.md) | Criar ADRs iniciais | — | `delivery_or_platform` |
| [GEO-0004](../issues/GEO-0004.md) | Configurar CI | — | `delivery_or_platform` |
| [GEO-0005](../issues/GEO-0005.md) | ADR API-first e clientes | — | `delivery_or_platform` |
| [GEO-0201](../issues/GEO-0201.md) | Configurar FastAPI | — | `delivery_or_platform` |
| [GEO-0202](../issues/GEO-0202.md) | Configurar PostgreSQL + PostGIS | Identity;Projects;Catalog;Raster;Editing;Segmentation;AI;Storage;Processing;Analysis | `delivery_or_platform` |
| [GEO-0203](../issues/GEO-0203.md) | Implementar repositórios | Identity;Projects;Catalog;Raster;Editing;Segmentation;AI;Storage;Processing;Analysis | `delivery_or_platform` |
| [GEO-0207](../issues/GEO-0207.md) | Contratos HTTP mínimos | — | `delivery_or_platform` |
| [GEO-0301](../issues/GEO-0301.md) | Criar app web | — | `delivery_or_platform` |
| [GEO-2405](../issues/GEO-2405.md) | Erros amigáveis | Processing;AI;Catalog | `delivery_or_platform` |
| [GEO-2701](../issues/GEO-2701.md) | Dataset de regressão | Identity;Projects;Catalog;Raster;Editing;Segmentation;AI;Storage;Processing;Analysis | `delivery_or_platform` |
| [GEO-2702](../issues/GEO-2702.md) | Runner de benchmark | Identity;Projects;Catalog;Raster;Editing;Segmentation;AI;Storage;Processing;Analysis | `delivery_or_platform` |
| [GEO-2703](../issues/GEO-2703.md) | Scorecard | Identity;Projects;Catalog;Raster;Editing;Segmentation;AI;Storage;Processing;Analysis | `delivery_or_platform` |
| [GEO-2704](../issues/GEO-2704.md) | Release gate | Identity;Projects;Catalog;Raster;Editing;Segmentation;AI;Storage;Processing;Analysis | `delivery_or_platform` |
| [GEO-3001](../issues/GEO-3001.md) | Ambiente beta | — | `delivery_or_platform` |
| [GEO-3002](../issues/GEO-3002.md) | Tarefas de validação | — | `delivery_or_platform` |
| [GEO-3003](../issues/GEO-3003.md) | Feedback UX | — | `delivery_or_platform` |
| [GEO-3004](../issues/GEO-3004.md) | Correção de blockers | — | `delivery_or_platform` |
| [GEO-3101](../issues/GEO-3101.md) | Inventariar mocks/stubs/fixtures | — | `delivery_or_platform` |
| [GEO-3102](../issues/GEO-3102.md) | Substituir por integrações reais | — | `delivery_or_platform` |
| [GEO-3103](../issues/GEO-3103.md) | Bloquear mocks em produção | — | `delivery_or_platform` |
| [GEO-3104](../issues/GEO-3104.md) | Revisar modularização | — | `delivery_or_platform` |
| [GEO-3105](../issues/GEO-3105.md) | Bloqueio de mocks em produção | — | `delivery_or_platform` |
| [GEO-3301](../issues/GEO-3301.md) | Deploy produção | — | `delivery_or_platform` |
| [GEO-3304](../issues/GEO-3304.md) | Plano de suporte | — | `delivery_or_platform` |
| [GEO-3305](../issues/GEO-3305.md) | Cliente GIS opcional como consumidor da API | Identity;Projects;Catalog;Raster;Editing;Segmentation;AI;Storage;Processing;Analysis | `delivery_or_platform` |
