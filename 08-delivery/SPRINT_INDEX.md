# Índice de sprints

## Mapeamento DDD — Fase C

Os 35 sprints permanecem como unidades de entrega, mas não definem ownership de domínio. Consulte `../10-audit/PHASE_C_SPRINT_CONTEXT_MATRIX.csv`; cada sprint também contém sua distribuição por contexto. A visão normativa por domínio está em [`../02-product/ROADMAP_BY_BOUNDED_CONTEXT.md`](../02-product/ROADMAP_BY_BOUNDED_CONTEXT.md).

- Total geral: **35**
- Etapa A0: **4 sprints fundacionais**
- Roadmap v1.7 preservado: **31 sprints de produto**
- Ordem após Fase B aprovada: A0.1 → A0.2/A0.3 → A0.4 → Sprint 0.1

O milestone legado identifica a unidade original. No Project v2, `Closure Sprint` continua na escala do repositório e `Delivery Sprint` agrupa a entrega em macro-sprints. A tabela relaciona as escalas. O milestone de uma issue com participação em vários sprints pode divergir de seu sprint de fechamento. Consulte o [registro pós-cutover](../10-audit/PROJECT_V2_CUTOVER_STATE_RECORD_2026-11-13.md) e a [reconciliação de milestones](../10-audit/history/ROADMAP_MILESTONE_RECONCILIATION_2026-10.md).

| Sprint (repo) | Milestone legado | Delivery Sprint (Project v2) | Título | Issues | Arquivo |
|---|---|---|---|---|---|
| A0.1 | Sprint 01 | SPRINT-001 | Fundação modular, boundaries e governança de código | FOUND-0001–FOUND-0014 | [sprints/sprint-a0-1-fundacao-modular-boundaries-e-governanca-de-codigo.md](sprints/sprint-a0-1-fundacao-modular-boundaries-e-governanca-de-codigo.md) |
| A0.2 | Sprint 02 | SPRINT-001 | Tenancy, persistência, execução e artefatos | FOUND-0015–FOUND-0028 | [sprints/sprint-a0-2-tenancy-persistencia-execucao-e-artefatos.md](sprints/sprint-a0-2-tenancy-persistencia-execucao-e-artefatos.md) |
| A0.3 | Sprint 03 | SPRINT-001 | Contratos geoespaciais, fontes, prompts, templates e IA | FOUND-0029–FOUND-0042 | [sprints/sprint-a0-3-contratos-geoespaciais-fontes-prompts-templates-e-ia.md](sprints/sprint-a0-3-contratos-geoespaciais-fontes-prompts-templates-e-ia.md) |
| A0.4 | Sprint 04 | SPRINT-001 | Qualidade, observabilidade, segurança e conformance gate | FOUND-0043–FOUND-0056 | [sprints/sprint-a0-4-qualidade-observabilidade-seguranca-e-conformance-gate.md](sprints/sprint-a0-4-qualidade-observabilidade-seguranca-e-conformance-gate.md) |
| 0.1 | Sprint 05 | SPRINT-001 | Preparação do ambiente + estrutura | GEO-0001, GEO-0004, GEO-0005, GEO-0201 parcial, GEO-0202 parcial | [sprints/sprint-0-1-preparacao-do-ambiente-estrutura.md](sprints/sprint-0-1-preparacao-do-ambiente-estrutura.md) |
| 0.2 | Sprint 06 | SPRINT-001 | Teste e validação do ambiente | GEO-0004, GEO-0201, GEO-0202, GEO-1007 parcial, GEO-2705 parcial | [sprints/sprint-0-2-teste-e-validacao-do-ambiente.md](sprints/sprint-0-2-teste-e-validacao-do-ambiente.md) |
| 0.3 | Sprint 07 | SPRINT-001 | Fundação, arquitetura, contexto e documentação estrutural a ser seguida | GEO-0002, GEO-0003, GEO-0005, ADRs obrigatórios, bounded contexts | [sprints/sprint-0-3-fundacao-arquitetura-contexto-e-documentacao-estrutural-a-ser-seguida.md](sprints/sprint-0-3-fundacao-arquitetura-contexto-e-documentacao-estrutural-a-ser-seguida.md) |
| 1.1 | Sprint 08 | SPRINT-002 | Domínio base, contratos e entidades centrais | GEO-0101, GEO-0102, GEO-0103, GEO-0104, GEO-0105 | [sprints/sprint-1-1-dominio-base-contratos-e-entidades-centrais.md](sprints/sprint-1-1-dominio-base-contratos-e-entidades-centrais.md) |
| 1.2 | Sprint 09 | SPRINT-002 | API, persistência e RunRegistry mínimo | GEO-0201, GEO-0202, GEO-0203, GEO-0204, GEO-0205, GEO-0206, GEO-0207 | [sprints/sprint-1-2-api-persistencia-e-runregistry-minimo.md](sprints/sprint-1-2-api-persistencia-e-runregistry-minimo.md) |
| 1.3 | Sprint 10 | SPRINT-003 | Frontend base, mapa e painel de camadas | GEO-0301, GEO-0302, GEO-0303, GEO-0304, GEO-0305 | [sprints/sprint-1-3-frontend-base-mapa-e-painel-de-camadas.md](sprints/sprint-1-3-frontend-base-mapa-e-painel-de-camadas.md) |
| 1.4 | Sprint 11 | SPRINT-003 | Políticas de fonte, aceite e auditoria mínima | GEO-0401, GEO-0402, GEO-0403, GEO-0404, GEO-2801 parcial, GEO-2803 parcial, GEO-2804 parcial | [sprints/sprint-1-4-politicas-de-fonte-aceite-e-auditoria-minima.md](sprints/sprint-1-4-politicas-de-fonte-aceite-e-auditoria-minima.md) |
| 1.5 | Sprint 12 | SPRINT-004 | GeoRaster Core: leitura, patch e validação geoespacial | GEO-0501, GEO-0502, GEO-0503, GEO-0504, GEO-0505, GEO-0506, GEO-0507, GEO-0508 | [sprints/sprint-1-5-georaster-core-leitura-patch-e-validacao-geoespacial.md](sprints/sprint-1-5-georaster-core-leitura-patch-e-validacao-geoespacial.md) |
| 1.6 | Sprint 13 | SPRINT-004 | Tile service e overlay georreferenciado reversível | GEO-0601, GEO-0602, GEO-0603, GEO-0604, GEO-0605 | [sprints/sprint-1-6-tile-service-e-overlay-georreferenciado-reversivel.md](sprints/sprint-1-6-tile-service-e-overlay-georreferenciado-reversivel.md) |
| 1.7 | Sprint 14 | SPRINT-004 | Geo Edit Canvas mínimo: AOI, máscara e seleção manual | GEO-0701, GEO-0703, GEO-0704 | [sprints/sprint-1-7-geo-edit-canvas-minimo-aoi-mascara-e-selecao-manual.md](sprints/sprint-1-7-geo-edit-canvas-minimo-aoi-mascara-e-selecao-manual.md) |
| 1.8 | Sprint 15 | SPRINT-005 | Jobs assíncronos e orquestração básica | GEO-0901, GEO-0902, GEO-0903, GEO-0904 | [sprints/sprint-1-8-jobs-assincronos-e-orquestracao-basica.md](sprints/sprint-1-8-jobs-assincronos-e-orquestracao-basica.md) |
| 1.9 | Sprint 16 | SPRINT-005 | Kimi Planner, máscara e Qwen Image Edit via AI Router | GEO-0801, GEO-1001, GEO-1002, GEO-1003, GEO-1004, GEO-1201, GEO-1202, GEO-1203 | [sprints/sprint-1-9-qwen-image-edit-e-ai-router-mvp.md](sprints/sprint-1-9-qwen-image-edit-e-ai-router-mvp.md) |
| 1.10 | Sprint 17 | SPRINT-006 | Composição, publicação, preview, histórico e undo/redo | GEO-1601, GEO-1603, GEO-1604, GEO-1605, GEO-1701, GEO-1702, GEO-1703, GEO-1704, GEO-2201 | [sprints/sprint-1-10-composicao-publicacao-preview-historico-e-undo-redo.md](sprints/sprint-1-10-composicao-publicacao-preview-historico-e-undo-redo.md) |
| 1.11 | Sprint 18 | SPRINT-006 | Exportação básica, observabilidade e harness mínimo | GEO-2301, GEO-2302, GEO-2304, GEO-2601, GEO-2606, GEO-2701, GEO-2702, GEO-2703, GEO-2705 | [sprints/sprint-1-11-exportacao-basica-observabilidade-e-harness-minimo.md](sprints/sprint-1-11-exportacao-basica-observabilidade-e-harness-minimo.md) |
| 1.12 | Sprint 19 | SPRINT-006 | Beta MVP, correção de blockers e remoção de mocks | GEO-3001, GEO-3002, GEO-3003, GEO-3004, GEO-3101, GEO-3102, GEO-3103, GEO-3104, GEO-2605 | [sprints/sprint-1-12-beta-mvp-correcao-de-blockers-e-remocao-de-mocks.md](sprints/sprint-1-12-beta-mvp-correcao-de-blockers-e-remocao-de-mocks.md) |
| 2.1 | Sprint 20 | SPRINT-007 | Canvas avançado, guidance split e referências visuais | GEO-0306, GEO-0606, GEO-0702, GEO-0705, GEO-0706, GEO-0707, GEO-0708, GEO-2402, GEO-2405 | [sprints/sprint-2-1-canvas-avancado-guidance-split-e-referencias-visuais.md](sprints/sprint-2-1-canvas-avancado-guidance-split-e-referencias-visuais.md) |
| 2.2 | Sprint 21 | SPRINT-007 | Edit Case Registry e Template Compiler | GEO-0106, GEO-0107, GEO-0208, GEO-0209, GEO-1005, GEO-1006, GEO-1607, GEO-2406, GEO-2409, GEO-2410, GEO-2707, GEO-2805, GEO-2403 | [sprints/sprint-2-2-edit-case-registry-e-template-compiler.md](sprints/sprint-2-2-edit-case-registry-e-template-compiler.md) |
| 2.3 | Sprint 22 | SPRINT-007 | SAM 3 e SAMGeo para seleção inteligente | GEO-0801, GEO-0802, GEO-0803, GEO-0804, GEO-0805 | [sprints/sprint-2-3-sam-3-e-samgeo-para-selecao-inteligente.md](sprints/sprint-2-3-sam-3-e-samgeo-para-selecao-inteligente.md) |
| 2.4 | Sprint 23 | SPRINT-007 | LaMa/IOPaint para remoção e cleanup | GEO-1101, GEO-1102, GEO-1103 | [sprints/sprint-2-4-lama-iopaint-para-remocao-e-cleanup.md](sprints/sprint-2-4-lama-iopaint-para-remocao-e-cleanup.md) |
| 2.5 | Sprint 24 | SPRINT-007 | SDXL + ControlNet para edição guiada por geometria | GEO-1301, GEO-1302, GEO-1303, GEO-1304 | [sprints/sprint-2-5-sdxl-controlnet-para-edicao-guiada-por-geometria.md](sprints/sprint-2-5-sdxl-controlnet-para-edicao-guiada-por-geometria.md) |
| 2.6 | Sprint 25 | SPRINT-007 | PowerPaint para inserção/substituição mascarada e benchmark | GEO-1401, GEO-1402, GEO-1403 | [sprints/sprint-2-6-powerpaint-para-insercao-substituicao-mascarada-e-benchmark.md](sprints/sprint-2-6-powerpaint-para-insercao-substituicao-mascarada-e-benchmark.md) |
| 2.7 | Sprint 26 | SPRINT-008 | Segmentação semântica, raster classificado e vetorização | GEO-1801, GEO-1802, GEO-1803, GEO-1901, GEO-1902, GEO-1903, GEO-1904 | [sprints/sprint-2-7-segmentacao-semantica-raster-classificado-e-vetorizacao.md](sprints/sprint-2-7-segmentacao-semantica-raster-classificado-e-vetorizacao.md) |
| 2.8 | Sprint 27 | SPRINT-009 | Comparação, relatórios e exportação avançada | GEO-2202, GEO-2203, GEO-2303, GEO-2304, GEO-2305, GEO-1606 | [sprints/sprint-2-8-comparacao-relatorios-e-exportacao-avancada.md](sprints/sprint-2-8-comparacao-relatorios-e-exportacao-avancada.md) |
| 2.9 | Sprint 28 | SPRINT-009 | UX SaaS completa, multi-tenant e quotas | GEO-2401, GEO-2404, GEO-2406, GEO-2407, GEO-2408, GEO-2502, GEO-2503 | [sprints/sprint-2-9-ux-saas-completa-multi-tenant-e-quotas.md](sprints/sprint-2-9-ux-saas-completa-multi-tenant-e-quotas.md) |
| 2.10 | Sprint 29 | SPRINT-010 | Observabilidade, diagnóstico, harness e governança operacional | GEO-2602, GEO-2603, GEO-2604, GEO-2704, GEO-2706, GEO-2802, GEO-3105 | [sprints/sprint-2-10-observabilidade-diagnostico-harness-e-governanca-operacional.md](sprints/sprint-2-10-observabilidade-diagnostico-harness-e-governanca-operacional.md) |
| 2.11 | Sprint 30 | SPRINT-010 | Performance operacional, registros avançados e Release Candidate | GEO-2902, GEO-2903, GEO-2905, GEO-2906, GEO-2907, GEO-3201, GEO-3202, GEO-3203, GEO-3204, GEO-3206 | [sprints/sprint-2-11-performance-operacional-registros-avancados-e-release-candidate.md](sprints/sprint-2-11-performance-operacional-registros-avancados-e-release-candidate.md) |
| 3.1 | Sprint 31 | SPRINT-011 | Text2Earth-inpainting experimental | GEO-1501, GEO-1502, GEO-1503 | [sprints/sprint-3-1-text2earth-inpainting-experimental.md](sprints/sprint-3-1-text2earth-inpainting-experimental.md) |
| 3.2 | Sprint 32 | SPRINT-011 | Índices espectrais e estatísticas zonais | GEO-2001, GEO-2002, GEO-2003, GEO-2004, GEO-3205 | [sprints/sprint-3-2-indices-espectrais-e-estatisticas-zonais.md](sprints/sprint-3-2-indices-espectrais-e-estatisticas-zonais.md) |
| 3.3 | Sprint 33 | SPRINT-011 | Motor geoespacial analítico e relatórios | GEO-2101, GEO-2102, GEO-2103 | [sprints/sprint-3-3-motor-geoespacial-analitico-e-relatorios.md](sprints/sprint-3-3-motor-geoespacial-analitico-e-relatorios.md) |
| 3.4 | Sprint 34 | SPRINT-012 | Escala, tiling avançado, overlap e mosaicagem | GEO-2901, GEO-2902, GEO-2903, GEO-2904, GEO-2905, GEO-2906, GEO-2907 | [sprints/sprint-3-4-escala-tiling-avancado-overlap-e-mosaicagem.md](sprints/sprint-3-4-escala-tiling-avancado-overlap-e-mosaicagem.md) |
| 3.5 | Sprint 35 | SPRINT-012 | Produção, disaster recovery, suporte e cliente GIS opcional | GEO-3301, GEO-3302, GEO-3303, GEO-3304, GEO-3305 | [sprints/sprint-3-5-producao-disaster-recovery-suporte-e-cliente-gis-opcional.md](sprints/sprint-3-5-producao-disaster-recovery-suporte-e-cliente-gis-opcional.md) |

## Reestruturação de backlog — 14/12/2026

Em 14/12/2026 o backlog foi reestruturado no GitHub. Foram criados três milestones novos, e o campo `Delivery Sprint` do Project v2 ganhou três valores novos: `SPRINT-17B`, `SPRINT-18B` e `BACKLOG-FUTURO`.

| Milestone | Título | Delivery Sprint (Project v2) | Composição |
|---|---|---|---|
| 36 | Backlog futuro | BACKLOG-FUTURO | 41 issues: Sprints 26, 29 (exceto #266), 32, 33, 34 e 35; parciais de Sprint 28 (#254, #260, #261, #262) e Sprint 30 (#278); e epics #73, #76, #82, #307, #309, #310, #311 |
| 37 | Sprint 17B - Casos de uso e roteamento de ferramentas | SPRINT-17B | Epic #480 + filhas #481–#488 |
| 38 | Sprint 18B - Integracao com o sistema de planejamento e encapsulamento | SPRINT-18B | Epic #492 + filhas #493–#497 |

Movimentações de issues (milestone novo):

- #255 (`GEO-2402`) e #258 (`GEO-2405`) → Sprint 20 (2.1).
- #256 (`GEO-2403`) → Sprint 21 (2.2).
- #266 (`GEO-2605`) → Sprint 19 (1.12).
- #305 → Sprint 22 (2.3); #306 → Sprint 23 (2.4); #308 → Sprint 31 (3.1).

Do epic #480, as issues #489 e #490 permanecem no Sprint 17 (1.10) e a #491 no Sprint 20 (2.1).

## Revisão executável — Fase F

Cada sprint possui um dossiê em `../10-audit/phase-f-reviews/`, e cada issue inclui o bloco “Plano executável e revisão — Fase F”. A matriz normativa está em `../10-audit/PHASE_F_SPRINT_REVIEW_MATRIX.csv`. Aprovação documental não altera o status de implementação.
