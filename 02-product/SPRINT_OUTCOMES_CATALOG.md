# Catálogo de resultados esperados por sprint

**Versão:** 1.0  
**Data:** 2026-07-16  
**Regra:** “resultado esperado” descreve o incremento verificável; não equivale a `DONE` sem critérios, testes, evidências, revisão e gate de saída.

## Como usar este catálogo

Antes de iniciar um sprint:

1. leia a linha correspondente abaixo;
2. abra o dossiê em `08-delivery/sprints/`;
3. confira as issues, dependências, planos de arquivo e teste;
4. defina a demonstração de encerramento;
5. não aceite uma soma de arquivos como resultado: o sprint precisa produzir comportamento ou controle verificável.

## Visão completa

| Sprint | Macroetapa | Tema | O que deve existir ao final | Demonstração de encerramento | Issues |
|---|---|---|---|---|---|
| A0.1 | Fundação arquitetural | Fundação modular, boundaries e governança de código | Materializar o monorepo, a direção de dependências, os bounded contexts, ownership e controles anti-monólito. | Abrir o repositório, executar os comandos de governança e demonstrar que boundaries, ownership, lint, typecheck e testes arquiteturais impedem violações. | `FOUND-0001–FOUND-0014` |
| A0.2 | Fundação arquitetural | Tenancy, persistência, execução e artefatos | Estabelecer isolamento multi-tenant, UoW/outbox, modelo de execução e Artifact Contract antes de endpoints e workers. | Criar um fluxo mínimo persistente com tenant scope, UoW/outbox, Job/TaskAttempt e Artifact imutável; provar idempotência e isolamento. | `FOUND-0015–FOUND-0028` |
| A0.3 | Fundação arquitetural | Contratos geoespaciais, fontes, prompts, templates e IA | Converter a arquitetura aprovada em contratos executáveis e testáveis para o núcleo geo/IA. | Validar fixtures válidas e inválidas dos contratos geo/IA; provar que um backend só é elegível quando supports/estimate/execute/validate/publish obedecem ao contrato. | `FOUND-0029–FOUND-0042` |
| A0.4 | Fundação arquitetural | Qualidade, observabilidade, segurança e conformance gate | Completar quality gates, diagnósticos, segurança, DR, rastreabilidade e liberar ou bloquear o Sprint 0.1. | Executar o conformance gate, security baseline, observabilidade e restore/rollback de laboratório; emitir decisão formal A0_EXIT. | `FOUND-0043–FOUND-0056` |
| 0.1 | Preparação técnica | Preparação do ambiente + estrutura | Ambiente local reproduzível, stack mínima de desenvolvimento e base de repositório pronta para os próximos sprints. | Subir a stack de desenvolvimento com um único comando e obter health checks verdes em ambiente limpo. | `GEO-0001, GEO-0004, GEO-0005, GEO-0201 parcial, GEO-0202 parcial` |
| 0.2 | Preparação técnica | Teste e validação do ambiente | Ambiente validado tecnicamente, com diagnóstico claro para evitar avançar sobre uma base instável. | Executar diagnóstico reproduzível de CPU/GPU, banco, storage, filas e dependências; documentar falhas e correções. | `GEO-0004, GEO-0201, GEO-0202, GEO-1007 parcial, GEO-2705 parcial` |
| 0.3 | Preparação técnica | Fundação, arquitetura, contexto e documentação estrutural a ser seguida | Base arquitetural clara, usada como referência obrigatória para todos os sprints seguintes. | Fazer uma revisão arquitetural do código inicial e demonstrar que o layout implementado segue os ADRs e bounded contexts. | `GEO-0002, GEO-0003, GEO-0005, ADRs obrigatórios, bounded contexts` |
| 1.1 | MVP | Domínio base, contratos e entidades centrais | Domínio testável e independente de framework, pronto para ser persistido e exposto por API. | Executar testes de domínio sem FastAPI, banco ou Redis; demonstrar entidades, value objects e invariantes centrais. | `GEO-0101, GEO-0102, GEO-0103, GEO-0104, GEO-0105` |
| 1.2 | MVP | API, persistência e RunRegistry mínimo | Backend persistente e rastreável, capaz de sustentar o fluxo MVP por API. | Criar e consultar um WorkflowRun pela API, persistir estado e auditar transições com tenant scope. | `GEO-0201, GEO-0202, GEO-0203, GEO-0204, GEO-0205, GEO-0206, GEO-0207` |
| 1.3 | MVP | Frontend base, mapa e painel de camadas | Primeira UI navegável e conectada à API, pronta para receber ferramentas de seleção. | Abrir a aplicação web, navegar no mapa e visualizar camadas consumindo a API tipada. | `GEO-0301, GEO-0302, GEO-0303, GEO-0304, GEO-0305` |
| 1.4 | MVP | Políticas de fonte, aceite e auditoria mínima | Fluxo MVP com governança mínima de fonte e auditoria de ações críticas. | Tentar uma operação permitida e outra proibida por ProviderPolicy; verificar audit trail e mensagens seguras. | `GEO-0401, GEO-0402, GEO-0403, GEO-0404, GEO-2801 parcial, GEO-2803 parcial, GEO-2804 parcial` |
| 1.5 | MVP | GeoRaster Core: leitura, patch e validação geoespacial | Core raster confiável para alimentar IA e compor resultados sem perder georreferenciamento. | Ler raster real, extrair patch, preservar CRS/grid/nodata e rejeitar input incompatível. | `GEO-0501, GEO-0502, GEO-0503, GEO-0504, GEO-0505, GEO-0506, GEO-0507, GEO-0508` |
| 1.6 | MVP | Tile service e overlay georreferenciado reversível | Resultado da IA aparece como overlay georreferenciado e reversível no mapa. | Publicar COG/preview e exibir overlay alinhado; desativar ou reverter sem alterar o ativo-fonte. | `GEO-0601, GEO-0602, GEO-0603, GEO-0604, GEO-0605` |
| 1.7 | MVP | Geo Edit Canvas mínimo: AOI, máscara e seleção manual | Usuário controla exatamente a área editável no MVP. | Desenhar AOI/máscara, validar geometria e enviar seleção normalizada ao backend. | `GEO-0701, GEO-0703, GEO-0704` |
| 1.8 | MVP | Jobs assíncronos e orquestração básica | Pipeline assíncrono funcional para execução de edição por IA. | Enfileirar, acompanhar, cancelar e repetir job com idempotência, retry e estados consistentes. | `GEO-0901, GEO-0902, GEO-0903, GEO-0904` |
| 1.9 | MVP | Kimi Planner, máscara e Qwen Image Edit via AI Router | Edição IA planejada por contrato, mascarada por segmentação e executada por Qwen com lineage completo. | Demonstrar Kimi Planner → PlannerResult → ExecutionPlan → SAM/SAMGeo Mask Artifact → PromptBundle → AI Router → Qwen Image Edit, com fallback explícito. | `GEO-0801, GEO-1001, GEO-1002, GEO-1003, GEO-1004, GEO-1201, GEO-1202, GEO-1203` |
| 1.10 | MVP | Composição, publicação, preview, histórico e undo/redo | Fluxo de revisão e reversibilidade completo no MVP. | Comparar antes/depois, publicar preview, navegar no histórico e executar undo/redo sem destruir versões anteriores. | `GEO-1601, GEO-1603, GEO-1604, GEO-1605, GEO-1701, GEO-1702, GEO-1703, GEO-1704, GEO-2201` |
| 1.11 | MVP | Exportação básica, observabilidade e harness mínimo | MVP exportável, observável e minimamente validado, com provenance sintética fail-closed. | Exportar imagem visual modificada por IA somente após marcação detectável, verificar C2PA/watermark e integridade geoespacial, orientar o usuário e manter métricas/traces/logs correlacionados e harness mínimo. | `GEO-2301, GEO-2302, GEO-2304, GEO-2601, GEO-2606, GEO-2701, GEO-2702, GEO-2703, GEO-2705` |
| 1.12 | MVP | Beta MVP, correção de blockers e remoção de mocks | MVP validado e tecnicamente limpo para evoluir ao SaaS operacional. | Executar roteiro beta ponta a ponta sem mocks críticos; fechar blockers ou registrar NO-GO explícito. | `GEO-3001, GEO-3002, GEO-3003, GEO-3004, GEO-3101, GEO-3102, GEO-3103, GEO-3104` |
| 2.1 | SaaS operacional / Release Candidate | Canvas avançado, guidance split e referências visuais | Edição guiada mais controlável e UX compatível com casos reais de simulação. | Usar guidance, referências e ferramentas avançadas de canvas em um caso real de simulação. | `GEO-0306, GEO-0606, GEO-0702, GEO-0705, GEO-0706, GEO-0707, GEO-0708` |
| 2.2 | SaaS operacional / Release Candidate | Edit Case Registry e Template Compiler | Sistema extensível por casos de uso, com governança, versionamento e testes. | Cadastrar caso/template versionado, compilar, validar e executar sem alterar código de negócio. | `GEO-0106, GEO-0107, GEO-0208, GEO-0209, GEO-1005, GEO-1006, GEO-1607, GEO-2406, GEO-2409, GEO-2410, GEO-2707, GEO-2805` |
| 2.3 | SaaS operacional / Release Candidate | SAM 3 e SAMGeo para seleção inteligente | Seleção inteligente integrada ao fluxo de edição e vetorização. | Selecionar feição com SAM/SAMGeo, revisar máscara e converter resultado conforme contrato. | `GEO-0801, GEO-0802, GEO-0803, GEO-0804, GEO-0805` |
| 2.4 | SaaS operacional / Release Candidate | LaMa/IOPaint para remoção e cleanup | Fluxo robusto de remoção/limpeza como ferramenta operacional do SaaS. | Remover objeto com LaMa/IOPaint, revisar artefatos e comparar qualidade com baseline. | `GEO-1101, GEO-1102, GEO-1103` |
| 2.5 | SaaS operacional / Release Candidate | SDXL + ControlNet para edição guiada por geometria | Guided Edit operacional para feições lineares e estruturais. | Editar feição linear/estrutural com ControlNet e medir aderência geométrica. | `GEO-1301, GEO-1302, GEO-1303, GEO-1304` |
| 2.6 | SaaS operacional / Release Candidate | PowerPaint para inserção/substituição mascarada e benchmark | Segundo backend de substituição/inserção validado comparativamente. | Executar PowerPaint no mesmo benchmark e produzir comparação objetiva de qualidade, latência e custo. | `GEO-1401, GEO-1402, GEO-1403` |
| 2.7 | SaaS operacional / Release Candidate | Segmentação semântica, raster classificado e vetorização | Capacidade GIS operacional de extrair dados vetoriais dos resultados. | Gerar raster classificado e vetor topologicamente validado a partir de segmentação. | `GEO-1801, GEO-1802, GEO-1803, GEO-1901, GEO-1902, GEO-1903, GEO-1904` |
| 2.8 | SaaS operacional / Release Candidate | Comparação, relatórios e exportação avançada | Entregáveis geoespaciais auditáveis para uso técnico/gerencial, com provenance interoperável e robustecida. | Produzir comparação, relatório auditável e exportações avançadas com DeliveryManifest completo, interoperabilidade C2PA, recovery/robustez, verificação após transformações suportadas e evidência negativa/tamper. | `GEO-2202, GEO-2203, GEO-2303, GEO-2304, GEO-2305, GEO-1606` |
| 2.9 | SaaS operacional / Release Candidate | UX SaaS completa, multi-tenant e quotas | SaaS operacional com UX de produto, governança por organização e controle de consumo. | Demonstrar isolamento entre organizações, quotas, consumo, UX de projeto e administração. | `GEO-2401, GEO-2402, GEO-2403, GEO-2404, GEO-2405, GEO-2406, GEO-2407, GEO-2408, GEO-2502, GEO-2503` |
| 2.10 | SaaS operacional / Release Candidate | Observabilidade, diagnóstico, harness e governança operacional | Operação madura o suficiente para Release Candidate. | Diagnosticar falha real usando observabilidade, runbook e pacote de diagnóstico; verificar alertas e ownership. | `GEO-2602, GEO-2603, GEO-2604, GEO-2605, GEO-2704, GEO-2706, GEO-2802, GEO-3105` |
| 2.11 | SaaS operacional / Release Candidate | Performance operacional, registros avançados e Release Candidate | RC dos fluxos disponíveis até 2.11; E2E espectral somente em 3.2. | Executar cenário de carga/uso real, fechar critérios de RC sem exigir GEO-3205 e emitir decisão de promoção. | `GEO-2902, GEO-2903, GEO-2905, GEO-2906, GEO-2907, GEO-3201, GEO-3202, GEO-3203, GEO-3204, GEO-3206` |
| 3.1 | Expansão analítica / produção | Text2Earth-inpainting experimental | Backend experimental avaliado com evidência técnica. | Executar experimento Text2Earth com benchmark, limitações, custo e decisão de adoção ou rejeição. | `GEO-1501, GEO-1502, GEO-1503` |
| 3.2 | Expansão analítica / produção | Índices espectrais e estatísticas zonais | Análise espectral e zonal com E2E analítico real após o cálculo. | Calcular índices e estatísticas zonais com CRS, máscaras, nodata e unidades auditáveis; executar GEO-3205 após GEO-2002. | `GEO-2001, GEO-2002, GEO-2003, GEO-2004, GEO-3205` |
| 3.3 | Expansão analítica / produção | Motor geoespacial analítico e relatórios | Plataforma passa de editor visual para ambiente de análise geoespacial. | Executar análise geoespacial composta e gerar relatório reproduzível com definição imutável. | `GEO-2101, GEO-2102, GEO-2103` |
| 3.4 | Expansão analítica / produção | Escala, tiling avançado, overlap e mosaicagem | Processamento robusto em escala com custo e memória controlados. | Processar AOI grande com tiling/overlap/mosaico, controlar memória e medir throughput/custo. | `GEO-2901, GEO-2902, GEO-2903, GEO-2904, GEO-2905, GEO-2906, GEO-2907` |
| 3.5 | Expansão analítica / produção | Produção, disaster recovery, suporte e cliente GIS opcional | Plataforma pronta para operação institucional/produção. | Executar restore, DR, rollback, suporte, segurança e gate produtivo; somente então promover para produção. | `GEO-3301, GEO-3302, GEO-3303, GEO-3304, GEO-3305` |

## Gates entre macroetapas

### A0.1 → A0.2/A0.3

Exige `FOUND-0014=PASS`, evidências completas, boundaries válidos, toolchain reproduzível e revisão independente.

### A0.2/A0.3 → A0.4

Exige tenancy/persistência/execução/artefatos e contratos geo/IA materializados e testáveis.

### A0.4 → Sprint 0.1

Exige `A0_EXIT=PASS` emitido pelo `FOUND-0056`; essa decisão libera construção funcional, não piloto ou produção.

### Sprint 1.12 → evolução SaaS

Exige beta MVP sem mocks críticos e blockers resolvidos. A liberação a usuários deve passar pelo Pilot Launch Gate.

### Sprint 2.11 → Release Candidate

Exige performance, observabilidade, registros, segurança e operação suficientes para decisão de RC dos fluxos disponíveis. O E2E analítico GEO-3205 não é gate de 2.11: passa a 3.2 após GEO-2002; a promoção produtiva continua sujeita aos gates próprios.

### Sprint 3.5 → produção

Exige evidências CTO válidas: capacidade/custo, topologia resiliente, restore/DR, rollback, segurança, LGPD, suporte, SLO/error budget e exit rehearsal.

## Critério mínimo de aceite de qualquer sprint

- todas as issues com autoridade de encerramento concluídas;
- dependências bloqueantes satisfeitas;
- arquivos alterados dentro do plano ou plano formalmente atualizado;
- contratos, migrations e rollback atualizados quando aplicável;
- testes vinculados a `criterion_id` executados;
- evidências com commit, ambiente, comandos, resultados, hashes e reviewer;
- nenhum `BLOCKER/HIGH` aberto;
- review independente e decisão de gate registradas.
