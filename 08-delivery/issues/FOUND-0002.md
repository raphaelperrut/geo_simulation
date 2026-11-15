# FOUND-0002 — Configurar regras automáticas de dependência

## Estado atual reconciliado — tarefa vmpipe f717f0bbc70c

- **Status de implementação:** `DONE` — issue `CLOSED`, integrada pelos PRs [#39](https://github.com/raphaelperrut/geo_simulation/pull/39).
- **Review humana:** `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; waiver não é PASS; expira em `A0_1_EXIT`.
- **Continuidade:** integração concluída; nenhuma pendência histórica de merge, CI ou review abaixo representa estado atual. Checks desta tarefa constam no bundle FOUND-0014, sem atribuí-los aos heads históricos.
- **Controles:** solo-review A0.1 preservado; Codex review != review humano independente; BLOCKER/HIGH aberto impede integração. Sem autorização de A0_1_EXIT, A0_EXIT, piloto ou produção.
- **Evidência/handoff:** `10-audit/evidence/FOUND-0014/A0.1/review.json` e `10-audit/reviews/A0.1_MODULAR_FOUNDATION_REVIEW.md`.

## Histórico, antes da integração

> Todo o conteúdo abaixo é registro histórico preservado, inclusive checkboxes, tabelas, estados e pendências. Foi supersedido pelo estado atual acima; não constitui pendência atual nem aprovação independente.

## Estado documental

- **Status de implementação:** `PASS_AUTHOR_VALIDATION` — candidato implementado e validado; review separado e CI do draft PR permanecem pendentes
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.1
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Adicionar checks de ciclos, imports proibidos e boundaries no CI.

## Dependências

FOUND-0001

## Decisão de implementação autorizada

- **D-01:** `APPROVED` pelo Owner.
- **Toolchain:** `import-linter==2.13` no grupo de desenvolvimento existente, `uv.lock` regenerado pelo writer canônico e pin/lock validados pelo doctor.
- **Checker comum:** `/tools/architecture/check_dependencies.py` para execução local e CI, derivado dos manifests e matrizes canônicas, sem registry paralelo.
- **Linguagens:** Import Linter efetivo para packages Python importáveis e análise estática determinística dos imports TypeScript suportados.
- **CI:** workflow dedicado `architecture-boundaries`, com instalação locked e sem lógica arquitetural duplicada no YAML.
- **Limites:** nenhum package vazio, `__init__.py` artificial, schema de banco, migration, regra de negócio, harness da FOUND-0010 ou `make test` da FOUND-0009.

## Referências obrigatórias

- **ADRs:** ADR-012
- **Contratos:** Nenhum contrato específico; atualizar documentação afetada.

## Entregáveis mínimos

- [x] artefato técnico/documental versionado;
- [x] ownership e fronteiras explícitos;
- [x] testes ou validações automatizadas adequadas ao escopo;
- [x] exemplos válidos e inválidos quando houver contrato;
- [x] riscos, lacunas, migration e rollback registrados;
- [x] matriz de rastreabilidade atualizada.

## Critérios de aceite

- [x] não inventa requisito de produto ainda não aprovado na Fase B;
- [x] respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- [x] não cria dependência circular, função redundante ou módulo genérico sem owner;
- [x] lint/typecheck/test/doctor aplicáveis passam;
- [ ] revisão independente concluída;
- [x] evidências anexadas ao handoff.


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

## Critérios específicos da revalidação

- [x] usar import-linter, Ruff, análise TypeScript e testes de arquitetura;
- [x] bloquear imports proibidos e acesso cross-context;

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0002@A0.1` | `IMPLEMENTATION_OWNER` | Adicionar checks de ciclos, imports proibidos e boundaries no CI. | YES | `PASS_AUTHOR_VALIDATION` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0001`.
- **Dependências de execução derivadas na Fase F:** `FOUND-0008`.
- **Gate(s) de sprint:** `A0.1<-ENTRY`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0002.md`](../file-plans/FOUND-0002.md)
- **Estado:** caminhos de runtime estão `PLANNED_NOT_CREATED`; somente os documentos de planejamento existem nesta baseline.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Configurar regras automáticas de dependência” e no objetivo: Adicionar checks de ciclos, imports proibidos e boundaries no CI. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Configurar regras automáticas de dependência” e no objetivo: Adicionar checks de ciclos, imports proibidos e boundaries no CI. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Configurar regras automáticas de dependência” e no objetivo: Adicionar checks de ciclos, imports proibidos e boundaries no CI. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Configurar regras automáticas de dependência” e no objetivo: Adicionar checks de ciclos, imports proibidos e boundaries no CI. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Configurar regras automáticas de dependência” e no objetivo: Adicionar checks de ciclos, imports proibidos e boundaries no CI. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0002.md`](../test-plans/FOUND-0002.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `NOT_EXECUTED`; a revisão documental não converte plano em evidência.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0002/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0002.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0002.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente + SRE/Operations.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `PASS_AUTHOR_VALIDATION`; review separado e CI do draft PR permanecem pendentes.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
