# Desenho estratégico DDD

## Problema corrigido

O roadmap histórico descreve entregas por tecnologia e superfície — UI, backend, IA, geoprocessamento, storage e jobs — e frequentemente agrupa, na mesma issue ou sprint, regras pertencentes a domínios diferentes. Essa organização é útil para planejamento de especialidades, mas não pode controlar ownership de regras e dados.

## Subdomínios

| Tipo | Bounded Contexts | Razão |
|---|---|---|
| Core | Editing, Raster, Segmentation, Analysis | Diferenciam o produto: edição geoespacial reversível, integridade raster, extração semântica e análise auditável. |
| Supporting | Projects, Catalog, AI, Processing | Sustentam o fluxo principal e concentram regras específicas do produto. |
| Generic | Identity, Storage | Capacidades necessárias, substituíveis por adapters, sem transferir-lhes regras dos contextos core. |

## Critérios usados para as fronteiras

Uma fronteira existe quando há linguagem própria, invariantes próprias, owner de dados único, ritmo de mudança próprio e necessidade de integração explícita. A presença de uma tecnologia diferente não cria uma fronteira de domínio.

## Decisões estruturais

1. Dez Bounded Contexts canônicos; capacidades transversais permanecem plataforma, não pseudo-contextos.
2. Organização context-first no monorepo.
3. Cada aggregate é alterado somente pelo contexto owner.
4. Integração síncrona por API/port publicado; assíncrona por evento versionado e outbox.
5. Identificadores externos são referências opacas; não permitem navegar objetos internos de outro contexto.
6. Read models compostos são descartáveis e não se tornam fonte de verdade.
7. Process managers/sagas pertencem a Processing e nunca assumem invariantes internas dos participantes.
8. Audit trail e observabilidade são projeções de eventos; não são owners universais dos dados emitidos.
9. Interfaces web, API, GIS e workers executam casos de uso; não contêm regra vinculante.
10. External providers, runtimes de IA, GDAL/Rasterio, fila e S3/MinIO são protegidos por Anti-Corruption Layers.

## Shared Kernel mínimo

Somente IDs opacos, envelope de evento, tipos de tempo, erro contratual e primitives geoespaciais estritamente estáveis podem ser compartilhados. Entities, repositories, policies e services de negócio não entram no Shared Kernel.

## Migração documental para implementação

A0.1 materializa os módulos por contexto, os checks de dependência e ownership. A0.2 materializa Identity, Processing e Storage. A0.3 materializa Catalog, Raster e AI. Os demais contextos são implementados pelos sprints de produto, sempre sobre as fronteiras aqui aprovadas.
