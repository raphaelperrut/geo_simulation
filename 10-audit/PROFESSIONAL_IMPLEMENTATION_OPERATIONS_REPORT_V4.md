# Relatório completo do sistema e guia operacional de implementação

**Projeto:** GeoSaaS de simulação, edição e análise geoespacial assistida por IA  
**Edição:** Professional Implementation Operations v4  
**Data:** 2026-07-16  
**Decisão:** implementação fundacional A0.1 liberada após autorização formal do Owner; produto, piloto e produção permanecem sujeitos aos gates documentados.

## Como ler este relatório

Este arquivo consolida a visão do sistema, os resultados esperados dos 35 sprints, a importância e o uso prático das ADRs, o modelo profissional de GitHub e o passo a passo para iniciar as implementações com Codex. Os arquivos individuais dentro do repositório permanecem normativos e mais fáceis de manter; esta consolidação é a versão de leitura executiva e operacional.

## Índice

1. Relatório completo do sistema
2. Resultados esperados por sprint
3. Guia prático de ADRs
4. Modelo operacional do GitHub
5. Guia operacional para iniciar a implementação
6. Modelo operacional e prompts do Codex

---

# Parte I — Relatório completo do sistema

**Versão:** 1.0  
**Data:** 2026-07-16  
**Baseline:** Fases A–G aprovadas documentalmente; implementação liberada apenas para A0.1 após autorização do Owner.  
**Estado de produto:** `BLOCKED_UNTIL_A0_EXIT_PASS`  
**Estado de piloto:** `NO_GO_CURRENTLY`  
**Estado de produção:** `NO_GO_CURRENTLY`

## 1. Resumo executivo

O projeto define um SaaS multi-tenant para simulação, edição, segmentação, processamento e análise geoespacial assistidos por IA. A plataforma combina uma aplicação web cartográfica, APIs e serviços assíncronos, processamento raster/vetorial, armazenamento de artefatos imutáveis, roteamento de modelos de IA, auditoria, observabilidade e controles de segurança/LGPD.

O resultado esperado não é apenas “editar uma imagem”. O sistema deve preservar referência espacial, proveniência, reversibilidade, políticas de fonte, rastreabilidade do modelo, custo computacional, segregação entre organizações e capacidade de reproduzir cada resultado. Uma edição é tratada como um workflow auditável que produz artefatos versionados, e não como uma sobrescrita destrutiva do raster original.

A arquitetura está apta a iniciar implementação, mas a aprovação documental não substitui evidência operacional. A sequência obrigatória continua sendo:

```text
A0.1 → (A0.2 || A0.3) → A0.4 → A0_EXIT → 0.1 → ... → piloto → produção
```

## 2. O produto ao final

Ao término do roadmap, o usuário deverá conseguir:

1. autenticar-se em uma organização e projeto;
2. selecionar ou carregar fontes raster e vetoriais autorizadas;
3. visualizar dados no mapa com metadados e políticas explícitas;
4. delimitar AOI, máscaras, guidance e referências visuais;
5. escolher um caso de edição ou análise governado por template;
6. submeter o workflow e acompanhar progresso assíncrono;
7. executar backends como Qwen, SAM/SAMGeo, LaMa/IOPaint, SDXL/ControlNet e outros aprovados;
8. revisar preview e métricas de qualidade;
9. aceitar, rejeitar, comparar ou desfazer resultados;
10. publicar COG, GeoTIFF, máscara, vetor, preview, thumbnail, auditoria e relatório;
11. exportar produtos com hashes, lineage, versões, políticas e DeliveryManifest;
12. operar com quotas, auditoria, observabilidade, backups, rollback e controles de segurança/LGPD.

## 3. Arquitetura lógica

### 3.1 Aplicações e interfaces

- **Web:** Next.js, React e TypeScript; MapLibre para mapa; Terra Draw e canvas próprio para edição.
- **API:** FastAPI/OpenAPI como control plane e interface estável para clientes.
- **Workers:** Celery/Redis para processamento assíncrono, incluindo workers CPU, geo e GPU.
- **Tile/preview:** TiTiler e publicação baseada em COG.
- **Identidade:** Keycloak via OIDC/OAuth 2.0.

### 3.2 Dados e infraestrutura

- **Banco:** PostgreSQL/PostGIS, com `tenant_id` desde a primeira migration.
- **Object storage:** API S3, com MinIO no ambiente local/piloto.
- **Cache/broker:** Redis sem função de source of truth de negócio.
- **Geo:** GDAL, Rasterio, PyProj, GeoPandas, Shapely e rio-cogeo.
- **Observabilidade:** OpenTelemetry, Prometheus e Grafana.
- **Edge/deploy inicial:** Traefik e Docker Compose endurecido; produção exige topologia resiliente comprovada.

### 3.3 Bounded Contexts

| Contexto | Responsabilidade central |
|---|---|
| Identity | tenants, organizações, papéis, autorização contextual e offboarding |
| Projects | projetos, membros, escopo de trabalho e configuração do projeto |
| Catalog | fontes, políticas, licenças, casos de edição e templates |
| Raster | referência espacial, grids, patches, COG e validação raster |
| Editing | intenções de edição, máscaras, guidance, composição e histórico |
| Segmentation | máscaras inteligentes, classificação e vetorização |
| AI | backends, capabilities, model manifests, routing e inference |
| Storage | Artifact Contract, objetos, hashes, retenção e acesso assinado |
| Processing | workflows, operações, jobs, sagas, quotas e quality gates |
| Analysis | índices, estatísticas, análises e relatórios reproduzíveis |

`PLATFORM` é uma capability transversal, não um Bounded Context. Ela fornece toolchain, observabilidade, segurança, composição e governança, sem assumir ownership de regras de negócio.

## 4. Fluxo ponta a ponta

```text
Usuário/cliente
  → Identity/Projects
  → Catalog/ProviderPolicy
  → Editing ou Analysis
  → Processing materializa ExecutionPlan
  → AI Router seleciona backend/modelo elegível
  → Worker executa CPU/GPU
  → Raster/Segmentation validam referência e qualidade
  → Storage registra Artifact imutável
  → Processing publica preview/resultado
  → usuário revisa/aceita/rejeita
  → exportação + DeliveryManifest + Audit
```

Cada etapa deve propagar `tenant_id`, `organization_id`, `project_id`, `correlation_id`, `workflow_run_id`, `operation_id`, `job_id` e `task_attempt_id` quando aplicável.

## 5. Objetos e contratos centrais

- `WorkflowRun → Operation → Job → TaskAttempt` separa intenção, etapa lógica, unidade assíncrona e tentativa física.
- `Artifact` é imutável e inclui URI controlada, SHA-256, media type, tamanho, classificação, owner, proveniência e metadados geo.
- `PromptBundle` fixa prompt original/compilado, parâmetros, referências, template e hashes.
- `EditCaseRegistry` governa capacidades, schemas, templates, políticas e backends elegíveis.
- `AIBackend` implementa `supports() → estimate() → execute() → validate() → publish()`.
- `ExecutionPlan` torna dependências, recursos, backend, políticas, gates e artefatos esperados reproduzíveis.
- `QualityGate` registra métrica, limiar, severidade, evidência e política de bloqueio.
- `ModelManifest` fixa checkpoint, hash, licença, runtime, precisão, VRAM, limitações e benchmark.
- `DeliveryManifest` fecha a cadeia de entrega com artefatos, hashes, lineage, qualidade e warnings.

## 6. Requisitos não funcionais essenciais

### Segurança e privacidade

Menor privilégio, autorização server-side, isolamento por tenant, secrets fora do repositório, supply-chain scanning, validação/quarentena de uploads, criptografia, classificação de dados, trilha de auditoria, RIPD/LGPD e gestão de incidentes.

### Resiliência

Idempotência, optimistic concurrency, retries limitados, backpressure, poison-message handling, cancelamento cooperativo, restore testado, RPO/RTO, rollback de aplicação/banco/modelo/contrato e DR.

### Desempenho e custo

Capacidade deve ser calibrada por throughput, queue age, latência por etapa, VRAM, cold start, tamanho do AOI, pixels processados e custo unitário. Produção permanece bloqueada enquanto TCO e capacidade não estiverem medidos.

### Observabilidade

Logs estruturados, métricas e traces correlacionados; dashboards e alertas devem apontar owner e runbook. Telemetria não pode expor prompts, dados restritos ou segredos.

## 7. O que o sistema não deve fazer

- sobrescrever ativos-fonte;
- executar fonte ou modelo sem política/licença/manifesto;
- tratar Redis como banco definitivo;
- embutir regra de negócio em rota, UI ou worker;
- importar domínio de outro contexto;
- permitir endpoint ou schema inventado fora de requisito/ADR/contrato;
- declarar integração real usando mock;
- declarar produção por ter executado apenas Docker Compose em host único;
- declarar conformidade LGPD sem inventário, papéis, bases, retenção, direitos e incident response;
- declarar custo conhecido sem benchmark e medição.

## 8. Marcos de produto

- **A0:** fundação executável e gates; nenhum valor funcional ao usuário ainda.
- **Sprints 0.x:** ambiente e arquitetura materializados.
- **Sprints 1.x:** MVP completo, com primeira edição IA real, revisão, histórico, exportação e beta.
- **Sprints 2.x:** SaaS operacional, múltiplos backends, segmentação, multi-tenancy, quotas, observabilidade e RC.
- **Sprints 3.x:** experimentos, analytics, escala e produção institucional.

## 9. Estado de prontidão

A documentação e a arquitetura podem orientar implementação. O primeiro movimento permitido é registrar `A0_START=GO` e executar `FOUND-0001`. O projeto não deve pular diretamente para frontend, FastAPI ou GPU: isso produziria código antes dos boundaries, ownership, toolchain e quality gates que impedem retrabalho estrutural.

## 10. Documentos operacionais relacionados

- [`../00-governance/START_HERE.md`](../00-governance/START_HERE.md)
- [`../01-orchestration/IMPLEMENTATION_OPERATIONS_GUIDE.md`](../01-orchestration/IMPLEMENTATION_OPERATIONS_GUIDE.md)
- [`SPRINT_OUTCOMES_CATALOG.md`](../02-product/SPRINT_OUTCOMES_CATALOG.md)
- [`../03-architecture/ADR_PRACTICAL_GUIDE.md`](../03-architecture/ADR_PRACTICAL_GUIDE.md)
- [`../04-engineering/GITHUB_REPOSITORY_OPERATING_MODEL.md`](../04-engineering/GITHUB_REPOSITORY_OPERATING_MODEL.md)

---

# Parte II — Resultados esperados por sprint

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
| 1.9 | MVP | Qwen Image Edit e AI Router MVP | Primeira edição IA real do SaaS, integrada ao pipeline geoespacial. | Executar uma edição real com Qwen por meio do AI Router e obter artefatos, diagnóstico e lineage. | `GEO-1001, GEO-1002, GEO-1004, GEO-1201, GEO-1202, GEO-1203` |
| 1.10 | MVP | Composição, publicação, preview, histórico e undo/redo | Fluxo de revisão e reversibilidade completo no MVP. | Comparar antes/depois, publicar preview, navegar no histórico e executar undo/redo sem destruir versões anteriores. | `GEO-1601, GEO-1603, GEO-1604, GEO-1605, GEO-1701, GEO-1702, GEO-1703, GEO-1704, GEO-2201` |
| 1.11 | MVP | Exportação básica, observabilidade e harness mínimo | MVP exportável, observável e minimamente validado. | Exportar produto básico, visualizar métricas/traces/logs correlacionados e rodar harness mínimo. | `GEO-2301, GEO-2302, GEO-2304, GEO-2601, GEO-2606, GEO-2701, GEO-2702, GEO-2703, GEO-2705` |
| 1.12 | MVP | Beta MVP, correção de blockers e remoção de mocks | MVP validado e tecnicamente limpo para evoluir ao SaaS operacional. | Executar roteiro beta ponta a ponta sem mocks críticos; fechar blockers ou registrar NO-GO explícito. | `GEO-3001, GEO-3002, GEO-3003, GEO-3004, GEO-3101, GEO-3102, GEO-3103, GEO-3104` |
| 2.1 | SaaS operacional / Release Candidate | Canvas avançado, guidance split e referências visuais | Edição guiada mais controlável e UX compatível com casos reais de simulação. | Usar guidance, referências e ferramentas avançadas de canvas em um caso real de simulação. | `GEO-0306, GEO-0606, GEO-0702, GEO-0705, GEO-0706, GEO-0707, GEO-0708` |
| 2.2 | SaaS operacional / Release Candidate | Edit Case Registry e Template Compiler | Sistema extensível por casos de uso, com governança, versionamento e testes. | Cadastrar caso/template versionado, compilar, validar e executar sem alterar código de negócio. | `GEO-0106, GEO-0107, GEO-0208, GEO-0209, GEO-1005, GEO-1006, GEO-1607, GEO-2406, GEO-2409, GEO-2410, GEO-2707, GEO-2805` |
| 2.3 | SaaS operacional / Release Candidate | SAM 3 e SAMGeo para seleção inteligente | Seleção inteligente integrada ao fluxo de edição e vetorização. | Selecionar feição com SAM/SAMGeo, revisar máscara e converter resultado conforme contrato. | `GEO-0801, GEO-0802, GEO-0803, GEO-0804, GEO-0805` |
| 2.4 | SaaS operacional / Release Candidate | LaMa/IOPaint para remoção e cleanup | Fluxo robusto de remoção/limpeza como ferramenta operacional do SaaS. | Remover objeto com LaMa/IOPaint, revisar artefatos e comparar qualidade com baseline. | `GEO-1101, GEO-1102, GEO-1103` |
| 2.5 | SaaS operacional / Release Candidate | SDXL + ControlNet para edição guiada por geometria | Guided Edit operacional para feições lineares e estruturais. | Editar feição linear/estrutural com ControlNet e medir aderência geométrica. | `GEO-1301, GEO-1302, GEO-1303, GEO-1304` |
| 2.6 | SaaS operacional / Release Candidate | PowerPaint para inserção/substituição mascarada e benchmark | Segundo backend de substituição/inserção validado comparativamente. | Executar PowerPaint no mesmo benchmark e produzir comparação objetiva de qualidade, latência e custo. | `GEO-1401, GEO-1402, GEO-1403` |
| 2.7 | SaaS operacional / Release Candidate | Segmentação semântica, raster classificado e vetorização | Capacidade GIS operacional de extrair dados vetoriais dos resultados. | Gerar raster classificado e vetor topologicamente validado a partir de segmentação. | `GEO-1801, GEO-1802, GEO-1803, GEO-1901, GEO-1902, GEO-1903, GEO-1904` |
| 2.8 | SaaS operacional / Release Candidate | Comparação, relatórios e exportação avançada | Entregáveis geoespaciais auditáveis para uso técnico/gerencial. | Produzir comparação, relatório auditável e exportações avançadas com DeliveryManifest. | `GEO-2202, GEO-2203, GEO-2303, GEO-2304, GEO-2305, GEO-1606` |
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

---

# Parte III — Importância e uso prático das ADRs

**Versão:** 1.0  
**Data:** 2026-07-16  
**Baseline:** ADR-001 a ADR-080; 79 `Accepted`, 1 `Superseded`.

## 1. O que é uma ADR

Uma Architecture Decision Record registra uma decisão arquitetural que possui consequência duradoura: contexto, problema, alternativas, decisão, impactos, riscos, migração e rollback. Ela evita que decisões críticas fiquem apenas em conversas, memória individual ou código sem justificativa.

## 2. Por que as ADRs são especialmente importantes neste sistema

Este projeto mistura geoespacial, SaaS multi-tenant, processamento assíncrono e modelos de IA. Sem ADRs, escolhas locais podem quebrar propriedades sistêmicas, por exemplo:

- uma rota FastAPI pode ignorar tenant scope;
- um worker pode sobrescrever um raster-fonte;
- um modelo pode ser trocado sem hash/licença/benchmark;
- um cache pode virar source of truth;
- uma migration pode não ter rollback;
- um frontend pode criar uma regra autoritativa divergente;
- um serviço pode introduzir lock-in incompatível com a estratégia de saída.

As ADRs são o vínculo entre intenção e código. Elas também reduzem retrabalho: o Codex e os desenvolvedores não precisam rediscutir a stack e as invariantes em cada issue.

## 3. Hierarquia prática

1. requisito aprovado define **o que** deve ser atendido;
2. ADR define **como e por quê** a arquitetura resolve o problema;
3. contrato define **a forma verificável de interação**;
4. issue define **o incremento executável**;
5. teste/evidência prova **que a implementação obedece** aos itens anteriores.

Nenhuma ADR isolada autoriza feature não prevista nos requisitos.

## 4. ADRs que você consultará desde o primeiro dia

| Grupo | ADRs principais | Aplicação prática |
|---|---|---|
| Monorepo e boundaries | 011, 012, 041, 042, 074 | layout, direção de dependências, contexts, ownership e toolchain |
| Tenancy e autorização | 007, 014, 015, 061, 072 | Keycloak, escopo, classificação e ciclo do tenant |
| Persistência e execução | 016–019, 031, 055–057, 060 | UoW/outbox, jobs, idempotência, sagas, locking e quotas |
| Artefatos e geo | 020–024, 059, 071, 075–076 | imutabilidade, COG, CRS/grid, uploads, vetor e delivery |
| IA | 006, 010, 025–030, 033, 070 | prompt, backend, capability, routing, modelo e inference |
| API/frontend | 001, 004–005, 037, 066–067, 073 | mapa, estado, canvas, API-first, progresso e cliente web |
| Qualidade/operação | 034–036, 063–065, 068, 077–080 | observabilidade, segurança, CI/CD, deploy, custo, portabilidade, SRE e LGPD |

## 5. Quando uma nova ADR é obrigatória

Crie proposta de ADR antes do código quando a mudança:

- troca tecnologia ou padrão aprovado;
- altera boundary ou ownership de dados;
- cria dependência cross-context relevante;
- modifica contrato público ou semântica de evento;
- altera modelo de persistência, concorrência ou consistência;
- introduz fornecedor/serviço com lock-in material;
- muda topologia, segurança, privacidade, retenção ou DR;
- altera estratégia de IA, modelo, runtime ou roteamento;
- estabelece uma regra que afetará mais de uma issue/sprint.

Não crie ADR para detalhes reversíveis e locais, como nome de variável ou pequena refatoração interna.

## 6. Procedimento de mudança

1. abra issue `type:adr` com problema e decisão necessária;
2. marque `needs-adr` nas issues bloqueadas;
3. crie branch `adr/ADR-NNN-tema`;
4. copie o template vigente;
5. descreva alternativas reais, incluindo “não fazer nada”;
6. registre consequências positivas e negativas;
7. inclua migration, compatibilidade e rollback;
8. faça review por arquitetura e owners afetados;
9. somente após `Accepted`, atualize contratos, planos e issues;
10. se substituir decisão existente, crie ADR sucessora e marque a anterior `Superseded`; nunca reescreva a história.

## 7. Como o Codex deve usar ADRs

Antes de editar:

```text
Leia a issue, o plano de arquivos, o plano de testes e todas as ADRs listadas em “Referências obrigatórias”.
Resuma as invariantes arquiteturais que restringem a implementação.
Não faça mudanças ainda. Aponte qualquer conflito entre issue, ADR e contrato.
```

Durante a revisão:

```text
Compare o diff com as ADRs aplicáveis. Liste violações por severidade, com arquivo e linha.
Verifique boundaries, ownership, tenant scope, idempotência, imutabilidade, contratos, migration e rollback.
Não aprove por aparência; exija testes e evidências.
```

## 8. Antipadrões

- “O ADR está aceito, portanto já está implementado.”
- alterar o ADR antigo para parecer que a decisão sempre foi outra;
- citar dezenas de ADRs sem explicar quais invariantes afetam a issue;
- criar ADR após o código apenas para legitimar uma escolha já feita;
- usar ADR para esconder requisito novo;
- aprovar ADR sem owner, migration ou rollback quando há estado persistente.

## 9. Evidência esperada em PR

Toda PR deve listar ADRs consultadas e explicar:

- como cada uma foi obedecida;
- se houve interpretação ou tradeoff;
- quais testes verificam a decisão;
- se existe impacto de migration/rollback;
- se uma nova ADR é necessária.

---

# Parte IV — Configuração profissional do GitHub

**Versão:** 1.0  
**Data:** 2026-07-16  
**Objetivo:** criar um repositório profissional, rastreável, seguro e adequado ao uso intensivo do Codex.

## 1. Modelo recomendado

- criar o repositório inicialmente como **privado**;
- usar uma organização GitHub quando houver mais de um projeto, equipe ou necessidade institucional;
- manter `main` como única branch permanente;
- usar desenvolvimento trunk-based com branches curtas e pull requests;
- habilitar apenas **Squash merge** e exclusão automática da branch após merge;
- não criar branch `develop`;
- manter documentação e decisões dentro do repositório, não em wiki paralela;
- usar GitHub Projects para fluxo e campos; Milestones para sprints;
- manter Issues como unidade de trabalho e PR como unidade de integração.

Rulesets permitem controlar push, merge, assinatura e checks; GitHub os recomenda como mecanismo de governança de branches e tags. Issue Forms fornecem entrada estruturada, e templates de PR padronizam as informações de revisão.

## 2. Configurações iniciais

### General

- Default branch: `main`.
- Features: Issues `ON`, Projects `ON`, Wiki `OFF`, Discussions `OFF` inicialmente.
- Pull Requests: Squash merge `ON`; merge commits `OFF`; rebase merge `OFF`; auto-merge `ON`.
- Automatically delete head branches: `ON`.
- Releases: usar tags SemVer; não publicar pacote produtivo durante A0.

### Actions

- Workflow permissions padrão: **Read repository contents**.
- Permitir escrita somente com `permissions:` explícito no job/workflow.
- Actions permitidas: GitHub-owned e conjunto explicitamente aprovado.
- Dependabot para GitHub Actions habilitado.
- Segredos nunca ficam em variáveis de repositório comuns quando um Environment é mais adequado.

### Security

- Secret scanning e push protection: `ON` quando disponíveis no plano.
- Dependabot alerts e security updates: `ON`.
- Private vulnerability reporting: `ON` se o repositório se tornar público.
- Commit/tag signing: recomendado; obrigatório em `main` quando todos os bots e colaboradores estiverem preparados.
- Nenhum PAT clássico em workflow; preferir `GITHUB_TOKEN`, OIDC ou GitHub App com menor privilégio.

## 3. Ruleset de `main`

### Regras comuns

- bloquear delete e force push;
- exigir pull request;
- exigir resolução de todas as conversas;
- exigir status checks;
- exigir branch atualizada antes do merge quando houver risco de integração;
- exigir histórico linear;
- impedir bypass rotineiro por administradores;
- restringir push direto;
- exigir PR title no formato definido abaixo.

### Modo solo rigoroso

Use enquanto apenas você puder aprovar PRs:

- required approvals: `0` para evitar deadlock;
- PR obrigatório;
- Codex review e checklist humano obrigatórios por processo;
- checks obrigatórios;
- auto-merge somente depois de todos os checks e conversas resolvidas;
- registrar no PR por que não houve reviewer humano independente.

Esse modo é uma concessão temporária. O autor não deve usar o Codex como prova única de correção.

### Modo equipe

Ative assim que houver reviewer independente:

- required approvals: `1` no geral;
- `2` para segurança, contratos públicos, migrations destrutivas, identity, release e produção;
- require review from Code Owners;
- dismiss stale approvals;
- require approval of the most recent push por pessoa diferente do autor;
- merge queue quando houver volume suficiente de PRs concorrentes.

## 4. CODEOWNERS

O arquivo deve ser ativado somente após substituir os placeholders por usuários ou equipes válidos. Estrutura recomendada:

```text
*                                           @OWNER
/03-architecture/                           @ARCHITECT @OWNER
/05-contracts/                              @ARCHITECT @API_CONTRACT_OWNER
/contexts/identity/                         @IDENTITY_OWNER @SECURITY_OWNER
/contexts/projects/                         @PROJECTS_OWNER
/contexts/catalog/                          @CATALOG_OWNER @LEGAL_OWNER
/contexts/raster/                           @GEO_OWNER
/contexts/editing/                          @EDITING_OWNER @FRONTEND_OWNER
/contexts/segmentation/                     @SEGMENTATION_OWNER @GEO_OWNER
/contexts/ai/                               @AI_OWNER
/contexts/storage/                          @STORAGE_OWNER @SECURITY_OWNER
/contexts/processing/                       @PROCESSING_OWNER @SRE_OWNER
/contexts/analysis/                         @ANALYSIS_OWNER @GEO_OWNER
/migrations/                                @DATABASE_OWNER @TECH_LEAD
/.github/workflows/                         @DEVOPS_OWNER @SECURITY_OWNER
```

## 5. Labels

### Tipo

`type:foundation`, `type:feature`, `type:bug`, `type:spike`, `type:adr`, `type:security`, `type:docs`, `type:chore`.

### Prioridade

`priority:p0`, `priority:p1`, `priority:p2`, `priority:p3`.

### Área

`area:platform`, `area:backend`, `area:frontend`, `area:geo`, `area:ai`, `area:data`, `area:devops`, `area:security`, `area:privacy`, `area:docs`.

### Governança

`needs-adr`, `breaking-change`, `blocked`, `needs-evidence`, `risk:high`, `risk:blocker`.

Status deve ficar no GitHub Project, não duplicado em labels.

## 6. Milestones e GitHub Project

Crie um milestone para cada sprint, começando apenas por `A0.1`. Não importe as 229 issues de uma vez; isso reduz foco e cria backlog ruidoso.

Campos recomendados no Project:

- Status: Backlog, Ready, In Progress, In Review, Blocked, Done;
- Sprint;
- Priority;
- Type;
- Bounded Context;
- Risk;
- Owner;
- Estimate;
- Gate;
- Evidence status.

Views recomendadas: Current Sprint, Ready, Blocked, Architecture/ADR, Security & Privacy, CTO Gates e Roadmap.

## 7. Branches

Formato:

```text
foundation/FOUND-0001-monorepo-layout
feat/GEO-0701-aoi-tool
fix/GEO-0903-idempotency-race
adr/ADR-081-topic
spike/GEO-1501-text2earth-benchmark
docs/FOUND-0013-agents-context
chore/FOUND-0008-toolchain
```

Regras:

- branch parte de `main` verde;
- uma issue principal por branch/PR;
- duração preferencial inferior a três dias;
- rebase/merge de `main` antes da revisão final quando necessário;
- branches de agentes paralelos usam worktrees separadas;
- migrations, schemas e contratos centrais têm owner único e serialização.

## 8. Commits

Use Conventional Commits com o ID da issue:

```text
build(platform): bootstrap monorepo [FOUND-0001]
ci(repo): add architecture validation [FOUND-0008]
feat(raster): validate grid alignment [GEO-0504]
fix(processing): deduplicate retry delivery [GEO-0903]
docs(adr): record inference admission control [ADR-081]
```

Boas práticas:

- commit pequeno, coerente e compilável;
- não misturar refactor amplo e feature;
- não commitar segredos, dados reais, checkpoints ou artefatos grandes;
- assinar commits/tags quando configurado;
- no `main`, usar squash merge com o título da PR como mensagem final.

## 9. Pull requests

Título:

```text
<type>(<scope>): <resultado> [ISSUE-ID]
```

A PR deve conter:

- issue e sprint;
- resultado e fora de escopo;
- ADRs e contratos;
- arquivos e migrations;
- testes/comandos/resultados;
- segurança, privacidade e dados;
- screenshots/artefatos quando aplicável;
- evidências;
- riscos e rollback.

Tamanho: preferir PRs revisáveis. Se a mudança for grande por natureza, decompor por commits e explicar a estratégia de revisão.

## 10. CI recomendada por estágio

### Agora — documentação e governança

- validar JSON/CSV/links Markdown;
- executar validadores A–G e final readiness;
- validar título da PR;
- impedir diff gerado pelos validadores;
- monitorar dependências de Actions.

### A0.1

- format/lint Python e TypeScript;
- typecheck;
- testes por package;
- architecture/dependency tests;
- ownership/file collision checks;
- lockfile consistency.

### A0.2/A0.3

- migration checks;
- contract/schema tests e fixtures negativas;
- integration tests com PostGIS/Redis/S3;
- geo conformance;
- AIBackend/model-manifest conformance sem exigir GPU em todo PR.

### A0.4 e adiante

- SAST, secret scanning, dependency review, SBOM e container scan;
- smoke/E2E;
- benchmark em pipeline controlado;
- deploy em ambientes com approvals;
- evidence bundle e release provenance.

## 11. Environments

Criar progressivamente:

- `development`: sem dados reais;
- `staging`: integração completa e dados sintéticos/sanitizados;
- `pilot`: aprovação manual, usuários controlados, sem SLO produtivo;
- `production`: required reviewers, branch/tag restrita, secrets próprios e gate CTO.

Um job associado a Environment deve obedecer às protection rules antes de acessar seus segredos.

## 12. Arquivos já incluídos nesta baseline

- `.github/ISSUE_TEMPLATE/*.yml` — forms estruturados;
- `.github/pull_request_template.md`;
- `.github/workflows/repository-governance.yml`;
- `.github/dependabot.yml`;
- `.github/CODEOWNERS.example`;
- scripts de bootstrap e importação em `04-engineering/github/`.

Esses arquivos profissionalizam o repositório documental. Eles não marcam `FOUND-0001` ou `FOUND-0011` como implementadas; a issue só termina após evidência e revisão.

## 13. Referências oficiais

- [GitHub — rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
- [GitHub — Issue Forms](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms)
- [GitHub — pull request templates](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/creating-a-pull-request-template-for-your-repository)
- [GitHub — secure use of Actions](https://docs.github.com/en/actions/reference/security/secure-use)
- [GitHub — workflow token permissions](https://docs.github.com/actions/reference/authentication-in-a-workflow)
- [GitHub — environments](https://docs.github.com/actions/deployment/targeting-different-environments/using-environments-for-deployment)
- [GitHub — signed commits](https://docs.github.com/en/authentication/managing-commit-signature-verification/about-commit-signature-verification)

---

# Parte V — Passo a passo para iniciar a implementação

**Versão:** 1.0  
**Data:** 2026-07-16  
**Público:** Owner, Tech Lead, QA e agentes Codex  
**Primeira issue:** `FOUND-0001`

## 1. O que fazer com o Markdown recebido

O Markdown não é um documento para “executar inteiro” nem um prompt único. Ele é um sistema de navegação e controle. O procedimento correto é abrir o repositório na raiz, seguir `START_HERE`, escolher uma única issue liberada e fornecer ao Codex apenas o contexto necessário.

A ordem de leitura humana inicial é:

1. `00-governance/START_HERE.md`;
2. `02-product/SYSTEM_COMPLETE_REPORT.md`;
3. `02-product/SPRINT_OUTCOMES_CATALOG.md`;
4. `03-architecture/ADR_PRACTICAL_GUIDE.md`;
5. `04-engineering/GITHUB_REPOSITORY_OPERATING_MODEL.md`;
6. este guia;
7. `01-orchestration/CODEX_OPERATING_MODEL.md`;
8. dossiê A0.1 e `FOUND-0001`.

Depois disso, o trabalho diário passa a ser issue-driven.

## 2. Decisão administrativa zero

Antes do primeiro código, registre formalmente que você, como Owner, autoriza `A0_START`.

1. copie `07-templates/GATE_DECISION.md`;
2. crie `09-status/gates/A0_START_2026-07-16.md`;
3. decisão: `GO`;
4. escopo autorizado: apenas A0.1;
5. registre responsáveis atuais, mesmo que uma pessoa acumule papéis;
6. deixe explícito que produto, piloto e produção continuam bloqueados.

Exemplo de responsabilidades iniciais:

| Papel | Responsabilidade | Pode ser acumulado? |
|---|---|---|
| Owner | escopo, prioridade e gates | sim |
| Tech Lead | arquitetura e integração | sim |
| Platform Owner | monorepo/toolchain/CI | sim |
| QA independente | review não autoral | idealmente outra pessoa |
| Security reviewer | segurança/segredos | pode ser consultor/reviewer periódico |

Se ainda não houver QA humano independente, use o modo solo rigoroso do GitHub e registre a exceção; busque revisão externa antes dos gates A0_EXIT, piloto e produção.

## 3. Preparar a estação Windows

Instale e valide:

```powershell
git --version
gh --version
python --version
node --version
codex --version
```

Ferramentas recomendadas:

- Git for Windows;
- GitHub CLI (`gh`);
- VS Code;
- Codex CLI/app;
- Python 3.12;
- Node LTS que será fixado formalmente no A0.1;
- Docker Desktop/WSL2 somente quando o sprint exigir.

Não decida versões definitivas fora da issue responsável. Registre a versão atual apenas como ambiente de bootstrap.

## 4. Extrair e iniciar o Git

No PowerShell:

```powershell
$zip = "AI_Engineering_Repository_GeoSaaS_Professional_Implementation_Operations_v4.zip"
$dest = "$HOME\source\geosaas"
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Expand-Archive -Path $zip -DestinationPath $dest -Force
Set-Location "$dest\geo-ai-engineering-repository"

git init -b main
git config user.name "SEU NOME"
git config user.email "SEU EMAIL VERIFICADO NO GITHUB"
git status
```

Antes do commit, abra o diretório e confirme que a raiz contém `AGENTS.md`, `README.md`, `00-governance` e `08-delivery`.

## 5. Criar o repositório GitHub

Autentique:

```powershell
gh auth login
gh auth status
```

Crie o repositório privado:

```powershell
gh repo create SEU_ORG_OU_USUARIO/NOME_DO_REPO --private --source . --remote origin
```

Faça o commit da baseline documental:

```powershell
git add .
git commit -S -m "chore(repo): establish approved architecture baseline [A0-START]"
git push -u origin main
```

Caso a assinatura ainda não esteja configurada, não use `-S` até concluir a configuração; não simule assinatura.

## 6. Aplicar a configuração GitHub

Execute primeiro em dry-run:

```powershell
./04-engineering/github/bootstrap_repository.ps1 `
  -Repository "SEU_ORG_OU_USUARIO/NOME_DO_REPO" `
  -Mode Solo
```

Depois revise os comandos e aplique:

```powershell
./04-engineering/github/bootstrap_repository.ps1 `
  -Repository "SEU_ORG_OU_USUARIO/NOME_DO_REPO" `
  -Mode Solo `
  -Apply
```

O script configura opções não destrutivas, cria labels e milestones. Ruleset, owners e secrets exigem revisão manual conforme `GITHUB_REPOSITORY_OPERATING_MODEL.md`.

## 7. Ativar CODEOWNERS

1. copie `.github/CODEOWNERS.example` para `.github/CODEOWNERS`;
2. substitua todos os placeholders;
3. no modo solo, use seu handle como owner temporário;
4. ao adicionar equipe, distribua ownership por contexto;
5. nunca deixe handles inválidos e presuma que review está protegido.

## 8. Configurar o ruleset

Em **Settings → Rules → Rulesets**, crie `main-protection` para a branch `main`.

No modo solo:

- require pull request;
- 0 approvals;
- required status check `repository-governance / validate`;
- require conversation resolution;
- block force pushes/deletions;
- require linear history;
- restrinja bypass.

No modo equipe, altere para 1 aprovação e Code Owner review. Repositórios privados precisam de plano GitHub compatível para rulesets, environments e algumas proteções.

## 9. Criar o Project e o milestone A0.1

Crie um Project “GeoSaaS Delivery” com os campos indicados no modelo GitHub. Crie apenas o milestone `A0.1` inicialmente.

Importe as issues A0.1 em dry-run:

```powershell
python 04-engineering/github/import_sprint_issues.py `
  --repo "SEU_ORG_OU_USUARIO/NOME_DO_REPO" `
  --sprint A0.1
```

Aplique após revisar:

```powershell
python 04-engineering/github/import_sprint_issues.py `
  --repo "SEU_ORG_OU_USUARIO/NOME_DO_REPO" `
  --sprint A0.1 `
  --apply
```

Não importe sprints futuros ainda.

## 10. Validar a baseline local

```powershell
python 10-audit/sync_contract_registry.py --check
python 10-audit/validate_phase_a.py
python 10-audit/validate_phase_b.py
python 10-audit/validate_phase_c.py
python 10-audit/validate_phase_d.py
python 10-audit/validate_phase_e.py
python 10-audit/validate_phase_f.py
python 10-audit/validate_phase_g.py
python 10-audit/validate_final_readiness.py
```

Todos devem retornar `PASS`. Se um falhar depois da extração, não inicie código; investigue integridade, caminhos ou ambiente.

## 11. Iniciar FOUND-0001 com Codex

### 11.1 Criar branch

```powershell
git switch main
git pull --ff-only
git switch -c foundation/FOUND-0001-monorepo-layout
```

### 11.2 Iniciar o Codex na raiz

```powershell
codex
```

Confirme que o diretório exibido é a raiz do repositório. Use `/status` e `/permissions` para verificar sessão e permissões.

### 11.3 Prompt de planejamento

```text
Execute somente planejamento para FOUND-0001 no Sprint A0.1.
Leia AGENTS.md, START_HERE, PROJECT_STATUS, a issue, file plan, test plan,
ADR-011 e MONOREPO_LAYOUT. Não altere arquivos.
Entregue: invariantes, dependências, plano em etapas, arquivos permitidos,
comandos, riscos, rollback e critérios que permanecerão NOT_EXECUTED até teste real.
```

### 11.4 Aprovar o plano

Você deve verificar:

- nenhum código funcional;
- nenhum arquivo fora do file plan sem justificativa;
- nenhuma escolha que conflite com ADR-074;
- nenhuma remoção dos documentos de baseline;
- diretórios apps/contexts/platform/infra coerentes;
- toolchain preparada para ser completada por FOUND-0008;
- CODEOWNERS não inventa pessoas/equipes.

### 11.5 Prompt de implementação

Use o prompt do `CODEX_OPERATING_MODEL.md`. Mantenha a sessão focada.

### 11.6 Revisão humana

```powershell
git status
git diff --stat
git diff --check
git diff
```

Leia todo arquivo criado. Não aceite apenas o resumo do agente.

### 11.7 Review independente com Codex

Abra outra thread/agent, em modo somente leitura, e use o prompt de review. Corrija achados BLOCKER/HIGH antes da PR.

### 11.8 Testes e evidência

Execute somente comandos que existem. Registre resultados reais em `review.json`; não marque gates de review independente como PASS se não houve reviewer elegível.

### 11.9 Commit, push e PR

```powershell
git add <arquivos aprovados>
git commit -S -m "build(platform): bootstrap monorepo [FOUND-0001]"
git push -u origin foundation/FOUND-0001-monorepo-layout
gh pr create --draft --title "build(platform): bootstrap monorepo [FOUND-0001]" --fill
```

Preencha o template, vincule a issue GitHub e milestone A0.1. Mantenha draft até CI verde.

## 12. Após o merge de FOUND-0001

1. atualize issue e Project;
2. gere/valide evidência final;
3. inicie apenas issues desbloqueadas;
4. para paralelo, crie worktree por issue;
5. confira `PHASE_F_FILE_COLLISION_REGISTER.csv`;
6. serialize FOUND-0008 e FOUND-0011 nos arquivos centrais;
7. não inicie FOUND-0014 até todas as issues A0.1 e evidências estarem completas.

Exemplo de worktree:

```powershell
git worktree add ..\geosaas-found-0002 -b foundation/FOUND-0002-dependency-rules main
git worktree add ..\geosaas-found-0003 -b foundation/FOUND-0003-context-owners main
```

## 13. Rotina diária profissional

### Início do dia

- sincronizar `main`;
- conferir Project, blockers e CI;
- escolher uma issue Ready;
- ler mudanças recentes em ADRs/contratos;
- abrir branch/worktree.

### Durante

- commits pequenos;
- testes frequentes;
- decisões novas registradas;
- sem secrets/dados reais;
- atualizar issue com risco ou bloqueio imediatamente.

### Antes da PR

- rebase/atualização;
- lint/typecheck/test/contracts/doctor;
- review Codex read-only;
- review humano;
- evidência e rollback;
- PR template completo.

### Encerramento do sprint

- revisar todas as issues e critérios;
- executar demonstração prevista no catálogo;
- validar dossiê Fase F;
- atualizar status/evidências;
- emitir gate formal;
- criar retrospectiva curta com melhorias de AGENTS.md, prompts, CI e templates.

## 14. Quando parar

Pare e abra decisão/ADR quando:

- o file plan está errado;
- requisito e ADR conflitam;
- dependência bloqueante não foi satisfeita;
- precisa alterar contrato público ou migration;
- dado real/restrito será usado;
- o Codex propõe trocar a stack;
- testes exigem desabilitar segurança;
- há risco BLOCKER/HIGH sem owner;
- o resultado depende de benchmark/custo não executado.

## 15. Resultado esperado da primeira semana

- repositório GitHub privado e protegido;
- baseline documental em `main`;
- Project e milestone A0.1;
- issues A0.1 importadas;
- CI de governança verde;
- A0_START registrado;
- FOUND-0001 implementada por PR e revisada;
- plano das próximas issues desbloqueadas;
- nenhum código funcional prematuro.

---

# Parte VI — Operação com Codex

**Versão:** 2.0  
**Data:** 2026-07-16

## 1. Princípio central

Use o Codex como agente de engenharia subordinado ao repositório, não como fonte de requisitos. A fonte de verdade é a cadeia:

```text
START_HERE → status → issue → dependências → ADRs → contratos → file plan → test plan → implementação → evidência → review
```

O Codex lê `AGENTS.md` antes de trabalhar e pode receber regras adicionais em diretórios mais específicos. Mantenha instruções permanentes em `AGENTS.md`; mantenha o prompt da tarefa curto, concreto e ligado a uma única issue.

## 2. Superfície recomendada

No Windows, você pode usar:

- Codex CLI no PowerShell/Windows Terminal;
- extensão no VS Code;
- aplicativo Codex para coordenar tarefas e worktrees;
- Codex web/cloud para tarefas isoladas em repositório conectado.

Instalação oficial do CLI no Windows:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://chatgpt.com/codex/install.ps1 | iex"
```

Alternativa:

```powershell
npm install -g @openai/codex
```

Depois:

```powershell
codex
```

Entre com sua conta ChatGPT. Execute o Codex na raiz do Git para que ele descubra `AGENTS.md` e os documentos do projeto.

## 3. Uma tarefa por unidade independente

Título sugerido:

```text
[SPRINT-ID][ISSUE-ID][DOMÍNIO] resultado verificável
```

A tarefa deve declarar:

- objetivo;
- arquivos permitidos e proibidos;
- dependências;
- ADRs/contratos;
- critérios de aceite;
- comandos de validação;
- artefatos/evidências;
- rollback.

## 4. Ciclo padrão com Codex

### Etapa 1 — Preparar a branch

```powershell
git switch main
git pull --ff-only
git switch -c foundation/FOUND-0001-monorepo-layout
```

### Etapa 2 — Abrir uma sessão de planejamento

Prompt:

```text
Estamos executando FOUND-0001 no Sprint A0.1.
Leia AGENTS.md, 00-governance/START_HERE.md, 09-status/PROJECT_STATUS.md,
08-delivery/issues/FOUND-0001.md, 08-delivery/file-plans/FOUND-0001.md,
08-delivery/test-plans/FOUND-0001.md, ADR-011 e 03-architecture/MONOREPO_LAYOUT.md.
Não altere arquivos. Produza um plano executável, liste invariantes, riscos,
arquivos autorizados, comandos de validação e dúvidas bloqueantes.
```

Revise o plano. Não autorize o agente a ampliar o escopo.

### Etapa 3 — Implementar

```text
Implemente o plano aprovado de FOUND-0001.
Altere somente os arquivos autorizados no file plan ou pare e proponha atualização formal do plano.
Não implemente funcionalidades de produto.
Preserve todos os documentos existentes e não marque critérios como PASS sem execução.
Execute os validadores documentais e os checks que forem materializados.
Ao final, mostre o diff lógico, comandos, resultados, riscos e rollback.
```

### Etapa 4 — Revisar o diff

Use outra sessão/thread ou subagente:

```text
Atue como reviewer independente de FOUND-0001.
Compare a branch com main e leia issue, ADR-011, MONOREPO_LAYOUT, file plan e test plan.
Procure violações de escopo, boundaries, ownership, reprodutibilidade, segurança e manutenção.
Classifique achados como BLOCKER/HIGH/MEDIUM/LOW e cite arquivo/linha.
Não edite nada.
```

### Etapa 5 — Corrigir e validar

Peça ao Codex para corrigir apenas achados aceitos e executar os comandos. Você deve inspecionar o diff e os outputs reais.

### Etapa 6 — Evidência

```text
Com base nos comandos realmente executados e no commit atual, prepare o conteúdo de
10-audit/evidence/FOUND-0001/A0.1/review.json.
Não invente resultado. Qualquer teste não executado deve permanecer NOT_EXECUTED.
Inclua criterion_id, commit, ambiente, comando, exit code, hashes, reviewer, riscos e rollback.
```

### Etapa 7 — Commit e PR

```powershell
git status
git diff --check
git add <arquivos revisados>
git commit -S -m "build(platform): bootstrap monorepo [FOUND-0001]"
git push -u origin foundation/FOUND-0001-monorepo-layout
gh pr create --draft --title "build(platform): bootstrap monorepo [FOUND-0001]" --fill
```

Converta a PR de draft somente após checks verdes e checklist completo.

## 5. Uso de permissões

Comece com permissões restritas. No CLI, use `/permissions` para inspecionar ou ajustar o que o Codex pode fazer. Não conceda execução irrestrita para tarefas de leitura/review. Aumente permissões somente para comandos necessários e conhecidos.

## 6. Paralelização

Depois de `FOUND-0001`:

- use uma branch/worktree por issue;
- paralelize apenas issues sem dependência e sem colisão de arquivos;
- contratos e migrations são serializados;
- o agente principal coordena, e subagentes podem revisar partes independentes;
- não permita que dois agentes alterem `pyproject.toml`, `Makefile`, `CODEOWNERS`, schemas ou migration central simultaneamente.

## 7. Prompts por objetivo

### Diagnóstico de CI

```text
Analise somente a falha de CI desta PR. Reproduza localmente quando possível, identifique causa raiz,
proponha a menor correção e não desabilite checks nem transforme erro em skip.
```

### Segurança

```text
Faça uma revisão de segurança do diff contra ADR-036, ADR-061, ADR-064 e o standard de privacidade.
Priorize secrets, command injection, SSRF, path traversal, uploads, permissões, tenant isolation e logs sensíveis.
```

### Contratos

```text
Verifique compatibilidade backward, schema, exemplos válidos/inválidos, versionamento, migration e rollback.
Não aprove mudança breaking sem ADR/versão/gate.
```

### Sprint review

```text
Revise o sprint pelo encadeamento Sprint → Issue → Dependências → Arquivos → API → Banco → Frontend → Geo → IA → Testes → Artefatos → Critérios → Review.
Use N/A somente com justificativa semântica.
```

## 8. O que nunca delegar sem decisão humana

- aceitar nova ADR;
- aprovar mudança de segurança/LGPD;
- autorizar migration destrutiva;
- promover piloto ou produção;
- selecionar licença jurídica;
- declarar benchmark/custo/SLO;
- aceitar risco BLOCKER/HIGH;
- fazer merge com checks vermelhos;
- usar dados reais/restritos em ambiente de agente sem autorização.

## 9. Critério de qualidade da sessão

Uma boa sessão do Codex:

- leu os arquivos certos;
- permaneceu em uma issue;
- explicou invariantes antes de editar;
- produziu diff pequeno e rastreável;
- executou testes reais;
- não inventou evidência;
- apresentou riscos e rollback;
- deixou o repositório mais verificável.

## 10. Referências oficiais

- [OpenAI — Codex CLI](https://developers.openai.com/codex/cli)
- [OpenAI — AGENTS.md](https://developers.openai.com/codex/agent-configuration/agents-md)
- [OpenAI — melhores práticas](https://developers.openai.com/codex/learn/best-practices)
- [OpenAI — comandos do Codex](https://developers.openai.com/codex/developer-commands)

---

# Parte VII — Biblioteca de prompts Codex

## Planejar issue

```text
Planeje a issue <ID> do sprint <SPRINT>. Leia AGENTS.md, status, issue, dependências,
ADRs, contratos, file plan e test plan. Não edite arquivos.
Liste invariantes, arquivos autorizados, etapas, testes, evidências, riscos e rollback.
```

## Implementar issue

```text
Implemente somente <ID>, conforme o plano aprovado. Não amplie requisitos.
Altere somente arquivos autorizados; se precisar sair do file plan, pare e explique.
Execute checks reais. Não marque evidência como PASS sem execução.
```

## Review independente

```text
Revise o diff de <BRANCH> contra main para a issue <ID>.
Use requisito, ADRs, contratos, file plan e test plan como oráculo.
Procure bugs, segurança, boundaries, tenant isolation, compatibilidade, migration,
rollback, testes insuficientes e evidência inventada. Não edite. Classifique severidade.
```

## Corrigir CI

```text
Reproduza a falha de CI, identifique causa raiz e aplique a menor correção válida.
Não desabilite check, não reduza cobertura, não transforme erro em skip e não amplie escopo.
```

## Atualizar evidência

```text
Prepare a evidência de <ID> usando somente comandos e resultados realmente executados.
Inclua commit, ambiente, criterion_id, comando, exit code, artefatos/hashes, reviewer,
riscos e rollback. Preserve NOT_EXECUTED quando não houver prova.
```

## Preparar PR

```text
Preencha o template de PR para <ID>: resultado, fora de escopo, ADRs, contratos,
arquivos, migrations, testes/resultados, segurança/LGPD, evidências, riscos e rollback.
Não declare DONE se algum gate estiver pendente.
```

## Review de sprint

```text
Faça a revisão do sprint <SPRINT> no encadeamento Sprint → Issue → Dependências →
Arquivos → API → Banco → Frontend → Geo → IA → Testes → Artefatos → Critérios → Review.
Indique PASS, CHANGES_REQUESTED ou BLOCKED com evidências.
```

---

As linhas correntes 2.11/3.2 acima são projeção do Sprint Outcomes Catalog e da alocação occurrence-aware B/F; não redefinem o roadmap histórico.
