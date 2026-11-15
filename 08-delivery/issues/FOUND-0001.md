# FOUND-0001 — Materializar o layout normativo do monorepo

## Estado documental

- **Status de implementação:** `DONE`
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — baseline de requisitos que regeu a execução concluída
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.1
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Criar diretórios, manifests e ownership sem implementar funcionalidades de produto.

## Dependências

Nenhuma dependência fundacional explícita.

## Referências obrigatórias

- **ADRs:** ADR-011
- **Documentos arquiteturais:** `03-architecture/MONOREPO_LAYOUT.md`
- **Contratos:** Nenhum contrato específico; atualizar documentação afetada.

## Entregáveis mínimos

- [x] artefato técnico/documental versionado;
- [x] ownership e fronteiras explícitos;
- [x] testes ou validações automatizadas adequadas ao escopo;
- [x] exemplos válidos e inválidos quando houver contrato — `N/A`, nenhum contrato foi alterado;
- [x] riscos, lacunas, migration e rollback registrados — migration `N/A`;
- [x] matriz de rastreabilidade atualizada.

## Critérios de aceite

- [x] não inventa requisito de produto ainda não aprovado na Fase B;
- [x] respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- [x] não cria dependência circular, função redundante ou módulo genérico sem owner;
- [x] lint/typecheck/test/doctor aplicáveis passam;
- [ ] revisão humana independente concluída — `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; não representa `PASS`;
- [x] evidências anexadas ao handoff agregado.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Status da correção Fase C:** `IMPLEMENTED_IN_REPOSITORY` — enquadramento, destinos e slices aplicados; implementação funcional da issue segue o status documental próprio.
- **Bounded Context primário:** `N/A`
- **Escopo transversal:** `PLATFORM` — explicitamente não é um Bounded Context
- **Bounded Contexts impactados:** Nenhum
- **Classificação:** `cross_context_foundation`
- **Aggregates/conceitos:** ArchitecturePolicy
- **Regra de ownership:** Estrutura e gates que governam todos os contextos; não possui dados de negócio.
- **Integração:** domínio/aplicação não importam outro contexto; usar port local, contrato publicado, evento versionado e outbox.
- **Destinos normativos:** `/platform/architecture`.

### Slices de implementação

| Escopo | Papel | Destino |
|---|---|---|
| PLATFORM | governança/adapters/harness sem write ownership de negócio | `/platform/architecture` |

<!-- PHASE_C_DDD_END -->
## Definition of Done

A issue só pode ser marcada `DONE` após integração revisada. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0001@A0.1` | `IMPLEMENTATION_OWNER` | Criar diretórios, manifests e ownership sem implementar funcionalidades de produto. | YES | `DONE` |

### Dependências

- **Dependências normativas da Fase B:** nenhuma explícita.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.1<-ENTRY`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0001.md`](../file-plans/FOUND-0001.md)
- **Estado:** manifests e ownership estruturais da raiz foram materializados; nenhum runtime ou diretório vazio foi criado. A entrega foi integrada pela PR `#25`, com CI `GREEN`, no commit `c63ca81ea86e2473b839db930e170fcaa533f60e`; a GitHub Issue `#8` está `CLOSED`. Setup, doctor e toolchain executável pertencem à FOUND-0008.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar o layout normativo do monorepo” e no objetivo: Criar diretórios, manifests e ownership sem implementar funcionalidades de produto. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar o layout normativo do monorepo” e no objetivo: Criar diretórios, manifests e ownership sem implementar funcionalidades de produto. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar o layout normativo do monorepo” e no objetivo: Criar diretórios, manifests e ownership sem implementar funcionalidades de produto. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar o layout normativo do monorepo” e no objetivo: Criar diretórios, manifests e ownership sem implementar funcionalidades de produto. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Materializar o layout normativo do monorepo” e no objetivo: Criar diretórios, manifests e ownership sem implementar funcionalidades de produto. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0001.md`](../test-plans/FOUND-0001.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** critérios técnicos aplicáveis `PASS`; a revisão humana independente permanece `WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`, sem equivalência a `PASS`. Evidência agregada em `/10-audit/evidence/FOUND-0001/A0.1/review.json`.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0001/A0.1/review.json`;
- `REPORT`: `/10-audit/evidence/FOUND-0001/A0.1/review.json#/criteria`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0001.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0001.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos do plano:** Tech Lead + QA independente + SRE/Operations; a exceção A0.1 aplicada está registrada abaixo.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `DONE`; integração revisada pela PR `#25`, CI `GREEN`, commit `c63ca81ea86e2473b839db930e170fcaa533f60e`.
- **Governança temporária A0.1:** `CODEX_REVIEW=COMPLETED`; `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`, com assurance reduzida e sem equivalência a `PASS` humano independente.
- **Review do Owner:** `COMPLETED / APPROVED_FOR_CI`.
- **Deferred Owner re-review:** `COMPLETED / APPROVED_FOR_MERGE`.
- **Expiração do waiver:** `A0_1_EXIT`; não se estende automaticamente a A0.2, piloto ou produção.
- **Limite de promoção:** `A0_EXIT=NOT_EXECUTED`; `PILOT_LAUNCH=NO_GO_CURRENTLY`; `PRODUCTION_READINESS=NO_GO_CURRENTLY`. O encerramento desta issue não autoriza nenhuma dessas promoções.
- **Segregação:** o waiver temporário não declara revisão humana independente; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->

## Correção documental — Issue #27: escopos de rollback

Esta correção somente-documentação distingue duas operações independentes; não executa rollback e preserva FOUND-0001 `DONE` / GitHub Issue #8 `CLOSED`.

1. **Finalização de documentação/evidência:** em branch dedicada a partir de `main`, identificar e conferir o commit integrado do PR de finalização documental e usar `git revert <commit-da-finalizacao-documental>` em PR revisado, sem reescrever histórico compartilhado. O diff fica restrito a `08-delivery/issues/FOUND-0001.md`, `08-delivery/file-plans/FOUND-0001.md`, `08-delivery/test-plans/FOUND-0001.md` e `10-audit/evidence/FOUND-0001/A0.1/review.json`. Não reverte automaticamente a implementação original, manifests ou file-state da Fase F; preserva evidência integrada por registro corretivo e mantém `DONE` / `CLOSED` enquanto não houver rollback real da implementação.
2. **Implementação original:** decisão separada, conforme `review.json#/rollback/post_merge`; usa `git revert c63ca81ea86e2473b839db930e170fcaa533f60e` em branch dedicada e PR revisado. Inclui a restauração das oito células de file-state da ocorrência na Fase F e todas as validações de `review.json#/rollback/mandatory_post_rollback_validation`, preservando linhas de outras issues e snapshots históricos de review.

Os escopos não se acionam mutuamente. Esta correção não altera implementação, manifests ou matrizes históricas da Fase F. Permanecem os controles de solo-review A0.1, waiver sem equivalência a `PASS`, expiração em `A0_1_EXIT`, `A0_EXIT=NOT_EXECUTED` e bloqueios de piloto e produção.
