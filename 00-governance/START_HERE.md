# Início operacional

## Estado atual

- `ARCHITECTURE_REVIEW: COMPLETE`
- `ARCHITECTURE_STATUS: APPROVED`
- `REQUIREMENTS_REVIEW: COMPLETE / APPROVED`
- `DOMAIN_DRIVEN_DESIGN: COMPLETE / APPROVED`
- `ADR_DEFINITIVE: COMPLETE / APPROVED`
- `SPECIFICATIONS: COMPLETE / REVALIDATED / APPROVED`
- `SPRINT_REVIEW: COMPLETE / APPROVED_DOCUMENTALLY_REVALIDATED`
- `CTO_REVIEW: COMPLETE / GO_WITH_CONDITIONS`
- `PRODUCTION_READINESS: NO_GO_UNTIL_PHASE_G_EVIDENCE`
- `NEXT_STAGE: A0.1`
- `FOUNDATION_IMPLEMENTATION: READY_TO_START_A0.1_WITH_OWNER_AUTHORIZATION`
- `PRODUCT_IMPLEMENTATION: BLOCKED_UNTIL_A0_EXIT_PASS`

## Ordem obrigatória de leitura

1. `AGENTS.md`;
2. `09-status/PROJECT_STATUS.md`;
3. `03-architecture/DECISION_REGISTER.md` e ADRs aplicáveis;
4. `03-architecture/baseline/REFERENCE_ARCHITECTURE.md`;
5. ADR-041, `03-architecture/ddd/README.md` e `10-audit/PHASE_C_REVALIDATION_REPORT_V2.md`;
6. `10-audit/PHASE_D_ADR_DEFINITIVE_REPORT.md` e os ADRs aplicáveis da série 001–082;
7. `05-contracts/PHASE_E_SPECIFICATION_SUITE.md`, `10-audit/PHASE_E_SPECIFICATIONS_REPORT.md` e `10-audit/PHASE_E_REVALIDATION_REPORT_V2.md`;
8. `06-quality/SPRINT_REVIEW_STANDARD.md`, `10-audit/PHASE_F_SPRINT_BY_SPRINT_REPORT.md` e o dossiê do sprint vigente;
9. `06-quality/CTO_REVIEW_STANDARD.md` e `10-audit/PHASE_G_CTO_REVIEW_REPORT.md`;
10. `03-architecture/MONOREPO_LAYOUT.md`, boundaries e dependency rules;
11. `05-contracts/README.md` e contratos afetados;
12. Fase B concluída/requisitos aprovados;
13. sprint A0 vigente e issues `FOUND-*` atribuídas.

## Sequência obrigatória

A0.1 → A0.2/A0.3 → A0.4 → Sprint 0.1. Não iniciar código funcional antes de Gate A0 PASS e autorização do Owner.

## Bloqueios

- requisito, endpoint, papel, modelo ou capacidade inventada;
- mudança da stack/ADR sem sucessor;
- mock, fallback ou fixture apresentado como integração real;
- fonte/modelo sem política, licença e manifesto;
- ativo-fonte sobrescrito ou artefato sem lineage;
- ausência de tenant scope, autorização server-side ou outbox aplicável;
- dependência circular, módulo genérico sem owner ou arquivo gigante sem decomposição;
- contrato/migration incompatível sem rollback.

## Estado após Requirements Review

Fase B `COMPLETE / APPROVED`. Próxima etapa: A0.1. Nenhuma feature antes de A0.1–A0.4 PASS.


## Estado após Domain-Driven Design

Fase C `COMPLETE / REVALIDATED / APPROVED`. Fase D `COMPLETE / REVALIDATED / APPROVED`, com ADR-001–082. Fase E `COMPLETE / REVALIDATED / APPROVED`, com seis especificações históricas e conformance executável ampliada por PlannerResult e Artifact v2.1. Fase F `COMPLETE / APPROVED_DOCUMENTALLY_REVALIDATED`, com 35 dossiês, 230 issues e 245 ocorrências revisadas. Próxima etapa de implementação: A0.1, liberada para planejamento e execução após autorização explícita do Owner; funcionalidades de produto permanecem bloqueadas até `A0_EXIT PASS`.

## Gate adicional da Fase G

A0/piloto podem avançar dentro dos limites aprovados. Produção permanece bloqueada até capacidade/custo calibrados, topologia resiliente, restore e rollback testados, observabilidade operacional, security/privacy evidence e exit rehearsal. `PILOT_SINGLE_HOST` não recebe SLO de produção.

## Guia operacional principal

Antes de iniciar `FOUND-0001`, leia nesta ordem:

1. [`../02-product/SYSTEM_COMPLETE_REPORT.md`](../02-product/SYSTEM_COMPLETE_REPORT.md);
2. [`../02-product/SPRINT_OUTCOMES_CATALOG.md`](../02-product/SPRINT_OUTCOMES_CATALOG.md);
3. [`../03-architecture/ADR_PRACTICAL_GUIDE.md`](../03-architecture/ADR_PRACTICAL_GUIDE.md);
4. [`../04-engineering/GITHUB_REPOSITORY_OPERATING_MODEL.md`](../04-engineering/GITHUB_REPOSITORY_OPERATING_MODEL.md);
5. [`../01-orchestration/IMPLEMENTATION_OPERATIONS_GUIDE.md`](../01-orchestration/IMPLEMENTATION_OPERATIONS_GUIDE.md);
6. [`../01-orchestration/CODEX_OPERATING_MODEL.md`](../01-orchestration/CODEX_OPERATING_MODEL.md).

O procedimento exato de GitHub, Codex, branch, issue, commit, PR, CI e evidência está no guia operacional. Não use o relatório completo como um único prompt.
