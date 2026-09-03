# Fonte de verdade e controle de mudança

## Hierarquia

1. requisitos aprovados na Fase B;
2. desenho DDD aprovado na Fase C e matriz de ownership;
3. ADRs aceitos e baseline arquitetural;
4. contratos versionados;
5. sprint e issue atribuídos;
6. código, migrations e testes integrados;
7. roadmap v1.7 preservado como fonte histórica em `99-source/`.

Em conflito, interromper e registrar blocker; não escolher silenciosamente.

## Princípios preservados

Base geoespacial imutável, overlays reversíveis, sintético rotulado, processamento por ROI/patch/máscara/tile, domínio desacoplado, API-first, tenancy, proveniência, teste, documentação e rollback.

## Controle de mudança

Toda alteração material indica requisito/issue, motivo, bounded context owner, impacto em contrato/dados, migration, rollback, testes e ADR quando aplicável.

## Revalidação da Fase A

O parecer consolidado e a matriz de resolução do relatório AR estão em [`10-audit/PHASE_A_ARCHITECTURE_REVIEW_REVALIDATION.md`](../10-audit/PHASE_A_ARCHITECTURE_REVIEW_REVALIDATION.md). Contratos v1 e seus JSON Schemas prevalecem sobre descrições draft anteriores.

## Truncamentos históricos

Trechos com reticências no roadmap preservado são evidência histórica, não requisito normativo. Os 12 fragmentos ligados a escopo foram completados normativamente na revalidação da Fase B; os 11 narrativos restantes não controlam implementação, conforme [`TRUNCATION_RESOLUTION.md`](../10-audit/TRUNCATION_RESOLUTION.md).

## Requirements Review

A baseline aprovada está em [`02-product/REQUIREMENTS_BASELINE.md`](../02-product/REQUIREMENTS_BASELINE.md) e o parecer completo em [`10-audit/PHASE_B_REQUIREMENTS_REVIEW_REPORT.md`](../10-audit/PHASE_B_REQUIREMENTS_REVIEW_REPORT.md).


## Domain-Driven Design

As fronteiras canônicas, linguagem, aggregates, eventos e owners estão em `03-architecture/ddd/`, no ADR-041 e em `02-product/ROADMAP_BY_BOUNDED_CONTEXT.md`. A matriz de issue é normativa e impede que a organização histórica por tecnologia redefina ownership.

## ADR definitivo

A baseline vigente de decisões está em `03-architecture/DECISION_REGISTER.md`, ADR-001–082 e `10-audit/PHASE_D_ADR_MATRIX.csv`. Matrizes ADR históricas permanecem preservadas quando declarado; em conflito de status ou escopo, prevalece o registro atual, incluindo ADR-081 e ADR-082 sem criar contexto ou registry novos.

## Sprint Review — Fase F

Após contratos e decisões, a execução é governada pelo padrão `06-quality/SPRINT_REVIEW_STANDARD.md`. Os dossiês de `10-audit/phase-f-reviews/` e as matrizes `PHASE_F_*` são a fonte normativa para dependências, arquivos, superfícies técnicas, testes, artefatos, critérios e review de cada sprint/issue. `PASS_DOCUMENTAL` não equivale a `DONE`.
