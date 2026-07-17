# AGENTS.md — regras obrigatórias para Codex e agentes de engenharia

## Estado atual

`ARCHITECTURE_REVIEW: COMPLETE`; `REQUIREMENTS_REVIEW: COMPLETE / APPROVED`; `DOMAIN_DRIVEN_DESIGN: COMPLETE / APPROVED`; `ADR_DEFINITIVE: COMPLETE / APPROVED`; `SPECIFICATIONS: COMPLETE / APPROVED`; `SPRINT_REVIEW: COMPLETE`; `CTO_REVIEW: GO_WITH_CONDITIONS`; `NEXT_STAGE: A0.1`; produção bloqueada até evidências da Fase G.

## Fonte de verdade — ordem

1. `00-governance/START_HERE.md`;
2. requisitos aprovados da Fase B;
3. `03-architecture/DECISION_REGISTER.md` e ADRs aplicáveis;
4. baseline e documentos de boundaries/dependências;
5. sprint A0/GEO vigente e issues atribuídas;
6. contratos em `05-contracts/`, priorizando `PHASE_E_SPECIFICATION_SUITE.md`;
7. schemas, fixtures e validators aplicáveis.

## Regras de execução

- Confirme o contexto primário na matriz da Fase C; UI/backend/worker não são contextos.
- Não importe domínio/aplicação de outro contexto nem escreva schema alheio.
- Fluxo cross-context usa contrato/evento e process manager em Processing.

- Trabalhe somente no sprint/issues atribuídos.
- Não invente requisito, endpoint, papel, modelo, formato, limite ou integração.
- Não substitua tecnologia/decisão sem ADR sucessor.
- Não use mock, stub, fixture ou fallback como integração real.
- Preserve tenant/organization/project scope, imutabilidade, CRS, grid, nodata, hashes, lineage e política.
- Mudança de API, evento, banco, storage, artifact ou model manifest exige contrato/migration/rollback.
- Rotas e UI não contêm regra de negócio; workers usam application services/UoW.
- Proíba dependências circulares, `utils/common/helpers` sem owner, funções duplicadas e arquivos de responsabilidade múltipla.
- Execute `make lint`, `make typecheck`, `make test`, `make contracts` e `make doctor` quando existirem no sprint.
- Não faça merge automático; produza handoff para Integrador/Reviewer.

## Paralelização

Somente com contrato estável, ownership de arquivos não sobreposto, migrations/schemas centrais com owner único e branch/worktree própria.

## Encerramento

Entregue resumo, requisitos/ADRs, arquivos, contratos, migrations, testes/comandos/resultados, evidências, riscos, pendências e rollback usando `07-templates/HANDOFF.md`.


## Gate de execução — Fase F

Antes de implementar ou revisar qualquer issue, seguir `06-quality/SPRINT_REVIEW_STANDARD.md`, a ficha da issue e o dossiê do sprint em `10-audit/phase-f-reviews/`. Toda entrega deve declarar dependências, arquivos, API, banco, frontend, geo, IA, testes, artefatos, critérios e review. `N/A` deve ser justificado; autor não pode ser o único aprovador.

## Gate de execução — Fase G

Não declarar piloto lançado, produção, SLA, baixo lock-in, conformidade LGPD ou custo conhecido sem os gates e evidências de `06-quality/CTO_REVIEW_STANDARD.md` e `06-quality/PHASE_G_EVIDENCE_AND_PROMOTION_STANDARD.md`. A0 PASS só libera decisão de iniciar Sprint 0.1. Single-host é candidato a piloto controlado; backend/modelo/GPU exige benchmark e custo; mudança stateful exige restore/migration/rollback; dado pessoal/restrito exige privacy/security/residency gate; suporte exige operating model.
