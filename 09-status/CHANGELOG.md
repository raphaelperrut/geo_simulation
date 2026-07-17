
## 2026-07-16 — Professional Implementation Operations v4

- relatório completo do sistema;
- catálogo de resultados dos 35 sprints;
- guia prático de ADRs;
- guia operacional de implementação com Codex;
- modelo profissional de GitHub, branches, commits, PRs, CI e environments;
- Issue Forms, PR template, workflow de governança e Dependabot;
- scripts dry-run para bootstrap do repositório e importação de issues por sprint.

A0.1 permanece dependente de autorização formal do Owner; nenhuma issue foi marcada como implementada.

# Changelog

## 2.2.0 — Fase G CTO Review revalidada v2 (2026-07-16)

- corrigido validator suscetível a falso positivo documental;
- criados 22 work packages, evidence register e 16 dependências críticas;
- separados A0_EXIT, PILOT_BUILD_START, PILOT_LAUNCH e PRODUCTION;
- corrigidos DAG A0 e baseline ativa 80 ADRs/15 contratos;
- ampliados TCO, GPU, fila, backup/ransomware, auditoria, observabilidade, malicious inputs, residência e operating model;
- piloto e produção permanecem `NO_GO_CURRENTLY`.


## 2026-07-16 — Fase G CTO Review — snapshot v1 substituído

> O rótulo `GO_PILOT` abaixo foi substituído pela revalidação v2; não constitui autorização vigente de lançamento.

- parecer histórico `GO_WITH_CONDITIONS / GO_PILOT`; produção permanecia `NO_GO`;
- criados ADR-077–080 para FinOps, portabilidade, SRE/capacidade e LGPD;
- separado piloto single-host de produção resiliente;
- adicionados padrões de custo/GPU, filas/DR/rollback, vendor exit e privacy/security;
- criadas matrizes de achados, controles, riscos e investimento;
- adicionado validator da Fase G com regressão A–F.

## 2026-07-15 — Fase F revalidada V2

- corrigida revisão agregada de 12 issues multi-sprint, agora com 243 ocorrências;
- substituída classificação binária de superfícies por modos semânticos;
- restaurados 1588 critérios canônicos da Fase B e removida contagem indevida de 4204 checkboxes;
- criados 229 planos de arquivo e 229 planos de teste;
- adicionadas 304 dependências de execução em camada separada;
- corrigidos 40 planos transversais/operacionais sem entrega específica e reforçado o gate `DELIVERY`;
- tornada idempotente a atualização de changelog/status e criada atestação SHA-256 dos validators A–E;
- regenerados dossiês, matrizes, templates, validator e relatório da Fase F;
- implementação permanece `NOT_STARTED`.

## 1.9.0 — Fase F Revisão Sprint por Sprint (2026-07-15)

- revisados 35 sprints e 229 issues na cadeia Sprint→Issue→Dependências→Arquivos→API→Banco→Frontend→Geo→IA→Testes→Artefatos→Critérios→Review;
- criados 35 dossiês de sprint e blocos executáveis em todas as issues;
- criadas matrizes de sprint, issue e superfícies técnicas;
- formalizados gates de entrada/encerramento, segregação de reviewer, oráculos de aceite, artefatos e rollback;
- criado padrão normativo, templates e validator da Fase F;
- preservado `NOT_STARTED`: aprovação documental não declara implementação;
- implementação permanece bloqueada até A0 PASS.

## 1.8.0 — Fase E Especificações (2026-07-15)

- expandido PromptBundle para especificação v2 com JSON/YAML, versionamento, hash, assinatura, herança, composição, compilação, validação e compatibilidade;
- definido Edit Case Registry v2 com estados, workflow, schema, versionamento, rollback e artifacts;
- definido AIBackend v2 com interface uniforme `supports/estimate/execute/validate/publish`;
- criado Template Contract v1 e separado do Template Lifecycle v2;
- expandido Artifact Contract v2 para COG, GeoTIFF, Mask, Vector, Audit, Report, Thumbnail e Preview;
- adicionados schemas, fixtures, cenários, YAML, Protocol Python de referência, matriz, relatório e validator da Fase E;
- contratos núcleo aumentados de 14 para 15; schemas/fixtures de 20 para 21;
- implementação permanece bloqueada até A0 PASS.

## 1.7.1 — Fase D ADR definitivo revalidada v2 (2026-07-15)

- reaberta a aprovação da Fase D e auditados conteúdo, metadados, rastreabilidade e grafo de dependências;
- normalizados ADR-001–041 no mesmo template definitivo aplicado aos ADRs posteriores;
- removidos quatro ciclos de dependência: 042↔067, 043↔057, 050↔059 e 052↔058;
- adicionados ADR-073 a ADR-076 para cliente web, toolchain reproduzível, contrato vetorial e publicação/exportação;
- ampliada a série para ADR-001–076: 75 Accepted e 1 Superseded;
- fortalecido o validator para conferir todos os ADRs, sequência, metadata duplicada, issues, dependências, supersession, matrizes, links e validators legados;
- regenerados relatórios, manifesto, auditoria e checksums;
- implementação permanece bloqueada até A0 PASS.

## 1.7.0 — Fase D ADR definitivo (2026-07-15)

- preservados ADR-001–041 e ampliada a série para ADR-072;
- adicionados 31 ADRs para decisões antes implícitas/dispersas;
- criados ADRs dedicados para FastAPI, PostgreSQL/PostGIS, Object Model, Edit Bundle, Versioning, Audit, Raster Pipeline e Inference Engine;
- criado lifecycle/governança de ADRs, registro definitivo, matrizes e validator;
- atualizados baseline, status, manifest e checksums;
- implementação permanece bloqueada até A0 PASS.

## 1.5.0 — Fase C Domain-Driven Design (2026-07-15)

- definidos 10 Bounded Contexts canônicos;
- substituído layout horizontal por organização context-first;
- ADR-013 superseded e ADR-041 aceito;
- criada linguagem ubíqua, catálogo de aggregates/invariantes, eventos e Context Map;
- mapeadas e anotadas 229 issues, 35 sprints e 41 ADRs;
- resolvidas sobreposições Editing/Processing, Raster/Storage e Catalog/AI;
- criadas matrizes e validator da Fase C;
- implementação permanece bloqueada até A0 PASS.

## 1.4.0 — Fase B revalidada v2 (2026-07-15)

- reaberta a Requirements Review e corrigidas 7 pendências adicionais;
- completados normativamente 12 escopos historicamente truncados;
- criada matriz de 1.588 linhas para requisitos/aceites e seus oráculos;
- criada matriz de dependências das 229 issues;
- normalizada prioridade `MUST-PROD`;
- eliminado conflito entre sequência A0 e DAG;
- delimitadas sobreposições `FOUND-*` × `GEO-*`;
- validator da Fase B ampliado para conferir conteúdo, matrizes, referências, ciclos, truncamentos e hash da fonte.

## 1.3.0 — Phase B Requirements Review (2026-07-15)

- reviewed 35 sprints, 229 issues, acceptance criteria and 40 ADRs;
- resolved 12 requirement blockers;
- added quantitative requirements, roles, limits, quotas, retention, RPO/RTO and SLOs;
- normalized job states and workflow schema;
- resolved Google view-only semantics and multi-sprint overlaps;
- added dependency DAG, matrices and automated Phase B validation;
- implementation remains blocked until A0 PASS.

## 1.2.0 — Phase A AR revalidation (2026-07-15)

- promoted 14 core contracts from draft baseline to normative v1.0.0;
- added 15 Draft 2020-12 schemas plus valid/invalid fixtures;
- closed AR-B01–AR-B12 and AR-H01–AR-H12 at architecture-document level;
- added identity, retention, cache, immutable edit history, benchmark and modularity policies;
- amended affected sprints and issues without changing the preserved roadmap source;
- added automated validation and updated checksums.

## 2026-07-15 — Fase A consolidada

- revisão arquitetural concluída e aprovada;
- ADRs expandidos de 10 para 40;
- bounded contexts, monorepo, tenancy, workflow, artifacts, geo e IA normatizados;
- 14 contratos arquiteturais núcleo concluídos como baseline `0.1.0-draft`;
- etapa A0 adicionada com 4 sprints e 56 issues `FOUND-*`;
- roadmap, registros, governança, status e rastreabilidade atualizados;
- implementação bloqueada até a Fase B;
- checksums e auditoria regenerados.

## 2026-07-11 — versão definitiva v3 revisada

- extração integral de 31 sprints e 173 issues do roadmap v1.7;
- baseline tecnológico e ADRs 001–010;
- detalhamento das issues, rastreabilidade e pacote documental.

## 2026-07-15 — Fase C DDD revalidada v2

- materializado skeleton context-first;
- removido FOUNDATION como pseudo-contexto;
- migrados destinos ativos de sprint;
- adicionados backlogs por contexto e public contracts ausentes;
- contratos producer-owned com registry gerado;
- validator DDD fortalecido.