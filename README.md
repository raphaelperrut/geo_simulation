# AI Engineering Repository — GeoSaaS

Repositório documental para execução controlada do SaaS geoespacial de edição e análise de imagens, preservando a fonte roadmap v1.7 e incorporando as **Fases A — Architecture Review**, **B — Requirements Review**, **C — Domain-Driven Design**, **D — ADR definitivo**, **E — Especificações**, **F — Revisão Sprint por Sprint** e **G — CTO Review** concluídas documentalmente.

## Estado

- `ARCHITECTURE_REVIEW: COMPLETE`
- `ARCHITECTURE_STATUS: APPROVED`
- `REQUIREMENTS_REVIEW: COMPLETE / REVALIDATED / APPROVED`
- `DOMAIN_DRIVEN_DESIGN: COMPLETE / APPROVED`
- `ADR_DEFINITIVE: COMPLETE / APPROVED`
- `SPECIFICATIONS: COMPLETE / REVALIDATED / APPROVED`
- `SPRINT_REVIEW: COMPLETE / APPROVED_DOCUMENTALLY_REVALIDATED`
- `CTO_REVIEW: COMPLETE / GO_WITH_CONDITIONS`
- `PRODUCTION_READINESS: NO_GO_UNTIL_EVIDENCE_GATES`
- `NEXT_STAGE: A0.1`
- `FOUNDATION_IMPLEMENTATION: READY_TO_START_A0.1_WITH_OWNER_AUTHORIZATION`
- `PRODUCT_IMPLEMENTATION: BLOCKED_UNTIL_A0_EXIT_PASS`
- ADRs atuais: **83 registros / 82 Accepted / 1 Superseded**
- contratos arquiteturais núcleo: **16**
- etapa A0: **4 sprints / 56 issues FOUND**
- roadmap v1.7 preservado: **31 sprints / 173 issues GEO históricas**; baseline atual: **174 GEO canônicas**
- código do produto: **ainda não implementado**

## Início

1. Leia `AGENTS.md` e `00-governance/START_HERE.md`.
2. Consulte `09-status/PROJECT_STATUS.md`.
3. Leia a baseline, o relatório da Fase B e `03-architecture/ddd/README.md`.
4. Execute A0.1; após `PASS`, A0.2 e A0.3 podem avançar em paralelo; execute A0.4 após ambos.
5. Use a suíte normativa da Fase E durante A0.2/A0.3.
6. Somente após Gate A0 PASS planeje o Sprint 0.1.

## Estrutura

- `00-governance`: verdade, gates, DoD e início;
- `01-orchestration`: operação de agentes;
- `02-product`: visão e roadmap consolidado;
- `03-architecture`: baseline, DDD canônico, boundaries e ADRs 001–083;
- `04-engineering`: guias por disciplina;
- `05-contracts`: contratos arquiteturais e de suporte;
- `06-quality`: testes, riscos, CTO controls, capacidade/custo, resiliência, portabilidade, LGPD e release gates;
- `07-templates`: tarefas, planos, handoffs e reviews;
- `08-delivery`: A0 + sprints/issues do roadmap;
- `09-status`: estado, decisões e changelog;
- `10-audit`: auditoria, matriz, validação e checksums;
- `99-source`: roadmap original sem alteração.

## Regra crítica

Arquitetura aprovada não significa capacidade implementada. Fonte, modelo, licença, hardware, qualidade, segurança e operação só são declarados válidos após seus gates verificáveis.

## Fase A revalidada

Os 12 bloqueadores e 12 pendências de alta prioridade do Architecture Review foram resolvidos no plano documental. Consulte [`10-audit/PHASE_A_ARCHITECTURE_REVIEW_REVALIDATION.md`](10-audit/PHASE_A_ARCHITECTURE_REVIEW_REVALIDATION.md). Fase B foi concluída e revalidada; a implementação funcional segue bloqueada até A0.1–A0.4 `PASS` e autorização explícita do Owner.

## Fase B concluída

Consulte `10-audit/PHASE_B_REQUIREMENTS_REVIEW_REPORT.md`, `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv` e `10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv`. A revalidação aprovou 19/19 achados resolvidos e libera apenas A0.1.


## Fase C concluída

Consulte `10-audit/PHASE_C_DOMAIN_DRIVEN_DESIGN_REPORT.md`, `03-architecture/ddd/` e as matrizes `PHASE_C_*`. Todas as 230 issues e 35 sprints foram enquadrados nos dez Bounded Contexts canônicos.

## Fase C revalidada

A visão normativa por domínio está em [`02-product/ROADMAP_BY_BOUNDED_CONTEXT.md`](02-product/ROADMAP_BY_BOUNDED_CONTEXT.md). O layout context-first foi materializado em `contexts/`, com `PLATFORM` explicitamente fora da lista de Bounded Contexts.

Relatório vigente da Fase C: [`10-audit/PHASE_C_REVALIDATION_REPORT_V2.md`](10-audit/PHASE_C_REVALIDATION_REPORT_V2.md).

## Fase D concluída e revalidada

A baseline definitiva está em [`03-architecture/DECISION_REGISTER.md`](03-architecture/DECISION_REGISTER.md) e no relatório [`10-audit/PHASE_D_ADR_DEFINITIVE_REPORT.md`](10-audit/PHASE_D_ADR_DEFINITIVE_REPORT.md). A série contínua ADR-001–083 preserva os IDs históricos e incorpora planejamento semântico e provenance sintética detectável na exportação. A revalidação também eliminou quatro ciclos de dependência e fortaleceu o validator para conferir todos os ADRs.


Relatório de revalidação: [`10-audit/PHASE_D_REVALIDATION_REPORT_V2.md`](10-audit/PHASE_D_REVALIDATION_REPORT_V2.md).


## Fase E concluída e revalidada

A suíte normativa está em [`05-contracts/PHASE_E_SPECIFICATION_SUITE.md`](05-contracts/PHASE_E_SPECIFICATION_SUITE.md), com PromptBundle v2, Edit Case Registry v2, AIBackend v2, Template Contract v1, Template Lifecycle v2 e Artifact Contract v2.1, além do contrato de suporte PlannerResult v1. Os contratos possuem 23 schemas, fixtures positivos/negativos, YAML seguro com hash verificado, dez mensagens wire do AIBackend, corpus dos oito perfis de artifact, binding de referência e validator próprio.

Relatório-base: [`10-audit/PHASE_E_SPECIFICATIONS_REPORT.md`](10-audit/PHASE_E_SPECIFICATIONS_REPORT.md). Revalidação: [`10-audit/PHASE_E_REVALIDATION_REPORT_V2.md`](10-audit/PHASE_E_REVALIDATION_REPORT_V2.md). Validator: `10-audit/validate_phase_e.py`. A aprovação é documental; implementação funcional permanece bloqueada até A0 PASS.


## Fase F concluída e revalidada

A revisão cobre **35 sprints, 230 issues únicas e 245 ocorrências sprint×issue**, inclusive 13 issues reutilizadas em mais de um sprint com papel e autoridade de encerramento definidos por ocorrência. A cadeia normativa é: Sprint → ocorrência da Issue → Dependências → Arquivos → API → Banco → Frontend → Geo → IA → Testes → Artefatos → Critérios → Review.

Foram consolidados **2.007 registros de plano de arquivo**, **955 entregas específicas**, nenhum plano vazio, **1.611 critérios canônicos** e **386 dependências** (79 diretas e 307 derivadas). As superfícies técnicas usam os modos `DIRECT`, `CONTRACT`, `TEST_ONLY`, `CONSUMER` e `N/A`, com justificativa e reviewers especializados. Consulte [`10-audit/PHASE_F_REVALIDATION_REPORT_V2.md`](10-audit/PHASE_F_REVALIDATION_REPORT_V2.md), as matrizes `PHASE_F_*`, os dossiês em `10-audit/phase-f-reviews/` e a atestação [`10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`](10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json).

Os validators das Fases A–F estão em `PASS`. A aprovação é documental: as 230 issues permanecem `NOT_STARTED`. A implementação fundacional pode começar pelo A0.1 mediante autorização do Owner; funcionalidades de produto continuam bloqueadas até `A0_EXIT PASS`.

## Fase G concluída

O CTO Review revalidado encerra a revisão documental com parecer `GO_WITH_CONDITIONS`. A0.1 pode ser iniciado com autorização do Owner; o lançamento do piloto e a produção permanecem `NO_GO CURRENTLY` até seus gates próprios. Foram corrigidas lacunas de TCO/unit economics, vendor lock-in, classes de deploy, SRE/error budget, capacidade/GPU, filas, restore, rollback e LGPD. Consulte [`10-audit/PHASE_G_CTO_REVIEW_REPORT.md`](10-audit/PHASE_G_CTO_REVIEW_REPORT.md) e `06-quality/CTO_REVIEW_STANDARD.md`.

A0.1 permanece a próxima etapa. A0 PASS libera apenas a decisão de iniciar o Sprint 0.1; não lança o piloto. Piloto, produção, SLA, custo unitário e conformidade dependem de evidências executadas e válidas; documentação e validator não substituem benchmark, restore, game day, pentest, RIPD ou aprovação executiva.

## Iniciar implementação profissional

Use [`01-orchestration/IMPLEMENTATION_OPERATIONS_GUIDE.md`](01-orchestration/IMPLEMENTATION_OPERATIONS_GUIDE.md) como procedimento principal. A visão completa está em [`02-product/SYSTEM_COMPLETE_REPORT.md`](02-product/SYSTEM_COMPLETE_REPORT.md), os incrementos por sprint em [`02-product/SPRINT_OUTCOMES_CATALOG.md`](02-product/SPRINT_OUTCOMES_CATALOG.md) e a configuração GitHub em [`04-engineering/GITHUB_REPOSITORY_OPERATING_MODEL.md`](04-engineering/GITHUB_REPOSITORY_OPERATING_MODEL.md).

A atualização das fontes canônicas exige regenerar registros, validações e
atestações conforme [Regeneração documental](CONTRIBUTING.md#regeneração-documental).
