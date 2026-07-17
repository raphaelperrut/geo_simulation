# Relatório completo do sistema GeoSaaS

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
- [`SPRINT_OUTCOMES_CATALOG.md`](SPRINT_OUTCOMES_CATALOG.md)
- [`../03-architecture/ADR_PRACTICAL_GUIDE.md`](../03-architecture/ADR_PRACTICAL_GUIDE.md)
- [`../04-engineering/GITHUB_REPOSITORY_OPERATING_MODEL.md`](../04-engineering/GITHUB_REPOSITORY_OPERATING_MODEL.md)
