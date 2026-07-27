# FOUND-0008 — Configurar lint, typecheck e formatting unificados

## Estado documental

- **Status de implementação original:** `DONE` — issue GitHub `#15` fechada; PR `#28` integrada pelo merge commit `70813433f3897685c8e0486ebdbf976061f73eac`
- **Corrective follow-up:** `PASS_AUTHOR_VALIDATION` — issue GitHub `#36`; revisão independente, CI conclusivo e merge permanecem pendentes
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.1
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Fixar ferramentas e comandos reprodutíveis para Python e TypeScript.

## Corrective follow-up — Windows CRLF materialization

- **Canonical work item:** `FOUND-0008`
- **Occurrence:** `FOUND-0008@A0.1`
- **Nature:** `corrective follow-up`
- **Issue corretiva:** `#36` — `[FOUND-0008] Follow-up: fix Windows CRLF materialization for TypeScript format-check`
- **Entrega original preservada:** issue `#15` `CLOSED`; PR `#28` e merge commit `70813433f3897685c8e0486ebdbf976061f73eac` permanecem históricos e não são reabertos nem reescritos.
- **Causa técnica:** `.gitattributes` não declarava `*.ts eol=lf`; com Git para Windows e `core.autocrlf=true`, `tools/toolchain/fixtures/valid.ts` era materializado como CRLF embora o blob versionado já fosse LF.
- **Correção autorizada:** acrescentar `*.ts text eol=lf` em `.gitattributes`; nenhum conteúdo funcional, contrato, schema, migration, workflow, validator ou lockfile muda.
- **Integridade da fixture:** `tools/toolchain/fixtures/valid.ts` não recebe diff e preserva o blob `b9139d6b7628c8f98f72277846e526b5a2afda84`.
- **Paths do follow-up:** exatamente `.gitattributes`, os três documentos FOUND-0008, `10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `10-audit/evidence/FOUND-0008/A0.1/review.json` e as duas projeções canônicas.
- **Testes corretivos:** atributo Git, materialização Windows em checkout descartável com `core.autocrlf=true`, LF no index/working tree, ausência de BOM, newline final LF, blob invariável, `format-check`, negativo CRLF, lint, typecheck, doctor, auditoria, registry, validators A–G e Final Readiness.
- **Evidência:** os quatro itens existentes de `review_history` permanecem intactos; o registro `CORRECTIVE_FOLLOW_UP` é append-only em `review.json#/review_history/4`, com evidence cutoff técnico e revisão independente pendente.
- **Concorrência:** PR `#35` permanece draft, inalterada e congelada até a integração deste follow-up.
- **Riscos:** revisão independente e CI do novo head permanecem gates factuais; a correção cobre materialização Git de `*.ts` e não amplia suporte operacional ou de produção.
- **Rollback:** reverter os commits do follow-up por `git revert`, regenerar as projeções canônicas e reexecutar os gates; não usar amend, rebase, force push ou reescrita de histórico.
- **Encerramento do follow-up:** review e merge permanecem pendentes; esta correção não altera o estado histórico `DONE` da entrega original e não promove A0, piloto ou produção.

## Dependências

FOUND-0001

## Decisões de implementação autorizadas

- **Python:** Python `3.12.10`, uv `0.11.29`, Ruff/Ruff Format `0.15.22` e mypy `2.3.0`.
- **JavaScript/TypeScript:** Node `24.18.0`, pnpm `11.15.0`, ESLint `10.7.0`, `@eslint/js` `10.0.1`, `typescript-eslint` `8.64.0`, `globals` `17.7.0`, Prettier `3.9.5` e TypeScript `6.0.3`.
- **Pins:** todas as dependências diretas da toolchain usam versões exatas, sem `latest`, caret ou tilde; `packageManager` inclui o hash canônico do pnpm.
- **Setup determinístico:** uv sincroniza os grupos pinados `dev` e `audit` em modo locked com `--python 3.12.10 --no-python-downloads --no-managed-python`; pnpm executa via Corepack e instala em modo frozen. O bootstrap canônico usa exclusivamente `corepack pnpm@11.15.0 --config.verify-deps-before-run=false run setup`; nenhum `pip install` separado integra o fluxo.
- **Runtimes:** `.python-version` e `.node-version` são normativos. A issue não instala nem substitui Python ou Node e proíbe `uv python install`.
- **Lockfiles:** `/uv.lock` e `/pnpm-lock.yaml` são gerados somente após o hard gate documental e a comprovação dos runtimes exatos.
- **Doctor:** `/tools/toolchain/doctor.py` é read-only/offline, portável Windows/Linux, desabilita rede do Corepack e uv, valida manifests contra locks em modo fail-closed, não instala nem corrige o host e agrega falhas em exit code não zero.
- **Fixtures:** `/tools/toolchain/fixtures/valid.py` e `/tools/toolchain/fixtures/valid.ts` garantem targets reais e não vazios para lint, format e typecheck.
- **Interfaces públicas:** `corepack pnpm@11.15.0 run lint`, `format`, `format-check`, `typecheck` e `doctor`, com fachada equivalente no `Makefile`; checks usam `verifyDepsBeforeRun: error`, preflight de `.venv` e uv `--no-sync`. Somente o setup recebe o override explícito de bootstrap.
- **Projeções geradas:** `/10-audit/phase-f-validation.json` e `/10-audit/final-readiness-validation.json` são regeneradas apenas por seus validators canônicos, nunca editadas manualmente.

## Fronteiras de ownership

- `FOUND-0009` continua owner exclusivo de unit, contract, integration e E2E por camada/package; esta issue testa somente a própria toolchain e suas fixtures de conformidade.
- `GEO-0004` continua owner exclusivo da materialização de CI; a execução Linux desta toolchain é `DEFERRED_TO_GEO-0004`.
- Nenhum código funcional, workflow, contrato, migration, schema, `.npmrc` ou `turbo.json` integra esta entrega. `/pnpm-workspace.yaml` entra exclusivamente para configurar `verifyDepsBeforeRun: error`, preservando os roots materializados por FOUND-0001 e a evolução futura de GEO-0001.
- API, banco, frontend, Geo e IA permanecem `N/A`; `PLATFORM` é escopo transversal, não Bounded Context.

## Histórico de review, remediações e aprovação final

- **Primeiro review independente:** `CHANGES_REQUESTED`.
- **Primeira rerevisão independente:** `CHANGES_REQUESTED`.
- **Terceira revisão independente:** `APPROVED_FOR_OWNER_REVIEW`.
- **Novos findings na terceira revisão:** nenhum.
- **Owner review:** `APPROVED_WITH_DEFERRED_RISKS`.
- **PR:** `#28`, preservada `OPEN` e `DRAFT` até os checks finais.
- **Issue:** `#15`, preservada `OPEN` até o merge confirmado.

| Finding | Severidade original | Resultado da rerevisão / ação autorizada | Estado |
|---|---|---|---|
| `RVW-FOUND-0008-001` | `HIGH` | remediação anterior confirmada pela rerevisão | `REMEDIATED` |
| `RVW-FOUND-0008-002` | `HIGH` | remediação anterior confirmada pela rerevisão | `REMEDIATED` |
| `RVW-FOUND-0008-003` | `HIGH` | remediação anterior confirmada pela rerevisão | `REMEDIATED` |
| `RVW-FOUND-0008-004` | `MEDIUM` | remediação anterior confirmada pela rerevisão | `REMEDIATED` |
| `RVW-FOUND-0008-005` | `MEDIUM` | o guard do pnpm agora falha antes do lifecycle e o preflight de `.venv` continua fail-closed | `REMEDIATED` |
| `RVW-FOUND-0008-006` | `MEDIUM` | remediação anterior confirmada pela rerevisão | `REMEDIATED` |
| `RRV-FOUND-0008-001` | `MEDIUM` | guard estrutural `verifyDepsBeforeRun: error`, bootstrap exclusivo de setup e testes em temporários | `REMEDIATED` |
| `RRV-FOUND-0008-002` | `LOW` | contagens stale removidas; doctor atual registrado como `81/81` em todas as entradas correntes | `REMEDIATED` |

Os resultados das remediações anteriores permanecem históricos. A terceira revisão independente confirmou os dois findings da rerevisão como `REMEDIATED`, não abriu novos findings e encaminhou `APPROVED_FOR_OWNER_REVIEW`. O Owner aceitou os riscos residuais de Linux/GEO-0004, Make ausente no Windows e proveniência Python limitada à detecção fail-closed de roots conhecidos, decidindo `APPROVED_WITH_DEFERRED_RISKS`.

### Expansão de escopo autorizada

O Owner autorizou incluir `/10-audit/tests/test_final_readiness_cli.py` e `/10-audit/tests/test_phase_f_shared_path_validation.py`. A pesquisa na matriz F, collision register, file plans, issues, `CODEOWNERS`, histórico Git e referências confirmou owner aplicável `QA/Platform`, inexistência de ocorrência anterior para esses paths, nenhuma colisão aberta e nenhum bloqueio por outra issue. Os testes foram introduzidos com os respectivos validators de auditoria e a correção pertence à FOUND-0008 porque reproduz diretamente os findings `004` e `006`. O inventário normativo passa de 21 para exatamente 23 paths; `FCR-042` não muda.

### Autorização controlada do 24º path

O Owner autorizou condicionalmente `/pnpm-workspace.yaml`. A pesquisa integral confirmou: FOUND-0001 é o materializer histórico; `CODEOWNERS` atribui o path a `@raphaelperrut`; FOUND-0008 depende normativamente de FOUND-0001 e pode acrescentar somente o guard de execução implícita; GEO-0001 preserva a evolução futura dos roots no sprint 0.1. O FCR-048 passa a serializar `FOUND-0001@A0.1` → `FOUND-0008@A0.1` → `GEO-0001@0.1`. Não há colisão incompatível, `.npmrc` continua proibido e nenhum segundo path novo foi autorizado. O inventário máximo passa a exatamente 24 paths.

## Condição de encerramento e evidência

A ocorrência permanece `APPROVED_FOR_MERGE` até o merge humano e a confirmação pós-merge da PR `#28`. A terceira revisão independente e o Owner review foram concluídos sem `BLOCKER/HIGH` aberto. Esta finalização não promove antecipadamente `DONE`, `A0_1_EXIT`, `A0_EXIT`, piloto ou produção.

## Rollback planejado

Rollback preserva histórico compartilhado: descartar apenas mudanças locais classificadas ou reverter, por PR, os commits documental, técnico e de evidência; restaurar manifests e lockfiles em conjunto; remover configs, fixtures e doctor introduzidos; restaurar somente as linhas `FOUND-0008@A0.1`, `FCR-042` e as projeções regeneradas; reinstalar dependências a partir dos locks restaurados e reexecutar toolchain, Fases A–G e readiness. Não usar force-push, reescrever `main` nem apagar evidência integrada.

## Referências obrigatórias

- **ADRs:** ADR-011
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
- [x] revisão independente concluída;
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

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0008@A0.1` | `IMPLEMENTATION_OWNER` | Fixar ferramentas e comandos reprodutíveis para Python e TypeScript. | YES | `APPROVED_FOR_MERGE` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0001`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.1<-ENTRY`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0008.md`](../file-plans/FOUND-0008.md)
- **Estado:** segunda remediação implementada e validada; o inventário final contém exatamente 24 paths com `/pnpm-workspace.yaml`. Terceira revisão independente `APPROVED_FOR_OWNER_REVIEW` e Owner review `APPROVED_WITH_DEFERRED_RISKS`.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Configurar lint, typecheck e formatting unificados” e no objetivo: Fixar ferramentas e comandos reprodutíveis para Python e TypeScript. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Configurar lint, typecheck e formatting unificados” e no objetivo: Fixar ferramentas e comandos reprodutíveis para Python e TypeScript. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Configurar lint, typecheck e formatting unificados” e no objetivo: Fixar ferramentas e comandos reprodutíveis para Python e TypeScript. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Configurar lint, typecheck e formatting unificados” e no objetivo: Fixar ferramentas e comandos reprodutíveis para Python e TypeScript. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Configurar lint, typecheck e formatting unificados” e no objetivo: Fixar ferramentas e comandos reprodutíveis para Python e TypeScript. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0008.md`](../test-plans/FOUND-0008.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** `APPROVED_FOR_MERGE`; todos os findings anteriores permanecem remediados, `RRV-FOUND-0008-001` e `RRV-FOUND-0008-002` foram confirmados como `REMEDIATED` pela terceira revisão independente e o Owner aceitou os riscos deferidos.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0008/<sprint>/review.json`;
- `REPORT`: resultados de testes por `criterion_id`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0008.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0008.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente.
- **Resultado documental anterior:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Primeiro review independente:** `CHANGES_REQUESTED`.
- **Primeira rerevisão independente:** `CHANGES_REQUESTED`.
- **Implementação:** `APPROVED_FOR_MERGE`.
- **Terceira revisão independente:** `APPROVED_FOR_OWNER_REVIEW`.
- **Owner review:** `APPROVED_WITH_DEFERRED_RISKS`.
- **Riscos deferidos:** Linux/GEO-0004, Make ausente no Windows e proveniência Python limitada a roots conhecidos.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
