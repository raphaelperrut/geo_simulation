# FOUND-0008 — Configurar lint, typecheck e formatting unificados

## Estado documental

- **Status de implementação:** `IN_PROGRESS` — review independente anterior decidiu `CHANGES_REQUESTED`; remediação autoral em curso, sem promover `DONE`, Owner review, exits, piloto ou produção
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.1
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Fixar ferramentas e comandos reprodutíveis para Python e TypeScript.

## Dependências

FOUND-0001

## Decisões de implementação autorizadas

- **Python:** Python `3.12.10`, uv `0.11.29`, Ruff/Ruff Format `0.15.22` e mypy `2.3.0`.
- **JavaScript/TypeScript:** Node `24.18.0`, pnpm `11.15.0`, ESLint `10.7.0`, `@eslint/js` `10.0.1`, `typescript-eslint` `8.64.0`, `globals` `17.7.0`, Prettier `3.9.5` e TypeScript `6.0.3`.
- **Pins:** todas as dependências diretas da toolchain usam versões exatas, sem `latest`, caret ou tilde; `packageManager` inclui o hash canônico do pnpm.
- **Setup determinístico:** uv executa em modo locked/frozen com `--python 3.12.10 --no-python-downloads --no-managed-python`; pnpm executa via Corepack e instala em modo frozen.
- **Runtimes:** `.python-version` e `.node-version` são normativos. A issue não instala nem substitui Python ou Node e proíbe `uv python install`.
- **Lockfiles:** `/uv.lock` e `/pnpm-lock.yaml` são gerados somente após o hard gate documental e a comprovação dos runtimes exatos.
- **Doctor:** `/tools/toolchain/doctor.py` é read-only, portável Windows/Linux, não instala nem corrige o host e agrega falhas em exit code não zero.
- **Fixtures:** `/tools/toolchain/fixtures/valid.py` e `/tools/toolchain/fixtures/valid.ts` garantem targets reais e não vazios para lint, format e typecheck.
- **Interfaces públicas:** `corepack pnpm run lint`, `format`, `format-check`, `typecheck`, `doctor` e `setup`, com fachada equivalente no `Makefile`.
- **Projeções geradas:** `/10-audit/phase-f-validation.json` e `/10-audit/final-readiness-validation.json` são regeneradas apenas por seus validators canônicos, nunca editadas manualmente.

## Fronteiras de ownership

- `FOUND-0009` continua owner exclusivo de unit, contract, integration e E2E por camada/package; esta issue testa somente a própria toolchain e suas fixtures de conformidade.
- `GEO-0004` continua owner exclusivo da materialização de CI; a execução Linux desta toolchain é `DEFERRED_TO_GEO-0004`.
- Nenhum código funcional, workflow, contrato, migration, schema, `.npmrc`, `pnpm-workspace.yaml` ou `turbo.json` integra esta entrega.
- API, banco, frontend, Geo e IA permanecem `N/A`; `PLATFORM` é escopo transversal, não Bounded Context.

## Remediação do review independente

- **Decisão anterior:** `CHANGES_REQUESTED`.
- **PR:** `#28`, preservada `OPEN` e `DRAFT`.
- **Issue:** `#15`, preservada `OPEN`.
- **Nova revisão independente:** `NOT_EXECUTED`.

| Finding | Severidade | Estado antes da implementação | Correção requerida |
|---|---|---|---|
| `RVW-FOUND-0008-001` | `HIGH` | `PENDING_IMPLEMENTATION` | tornar o setup autocontido para a suíte e os validadores de `10-audit` |
| `RVW-FOUND-0008-002` | `HIGH` | `PENDING_IMPLEMENTATION` | validar coerência estrutural entre manifests e locks em modo fail-closed |
| `RVW-FOUND-0008-003` | `HIGH` | `PENDING_IMPLEMENTATION` | impedir materialização ou acesso de rede do Corepack pelo doctor |
| `RVW-FOUND-0008-004` | `MEDIUM` | `PENDING_IMPLEMENTATION` | executar testes de readiness somente em cópia temporária |
| `RVW-FOUND-0008-005` | `MEDIUM` | `PENDING_IMPLEMENTATION` | impedir sync ou criação de `.venv` pelos checks não-setup |
| `RVW-FOUND-0008-006` | `MEDIUM` | `PENDING_IMPLEMENTATION` | tornar a mutação da matriz independente da ordem física das linhas |

### Expansão de escopo autorizada

O Owner autorizou incluir `/10-audit/tests/test_final_readiness_cli.py` e `/10-audit/tests/test_phase_f_shared_path_validation.py`. A pesquisa na matriz F, collision register, file plans, issues, `CODEOWNERS`, histórico Git e referências confirmou owner aplicável `QA/Platform`, inexistência de ocorrência anterior para esses paths, nenhuma colisão aberta e nenhum bloqueio por outra issue. Os testes foram introduzidos com os respectivos validators de auditoria e a correção pertence à FOUND-0008 porque reproduz diretamente os findings `004` e `006`. O inventário normativo passa de 21 para exatamente 23 paths; `FCR-042` não muda.

## Condição de encerramento e evidência

A ocorrência só pode chegar a `DONE` após merge humano, CI obrigatória verde, testes positivos e negativos reproduzíveis, evidência agregada em `/10-audit/evidence/FOUND-0008/A0.1/review.json`, CODEX_REVIEW em sessão separada, Owner review e ausência de `BLOCKER/HIGH`. Esta sessão autora não promove `DONE`, `A0_1_EXIT`, `A0_EXIT`, piloto ou produção.

## Rollback planejado

Rollback preserva histórico compartilhado: descartar apenas mudanças locais classificadas ou reverter, por PR, os commits documental, técnico e de evidência; restaurar manifests e lockfiles em conjunto; remover configs, fixtures e doctor introduzidos; restaurar somente as linhas `FOUND-0008@A0.1`, `FCR-042` e as projeções regeneradas; reinstalar dependências a partir dos locks restaurados e reexecutar toolchain, Fases A–G e readiness. Não usar force-push, reescrever `main` nem apagar evidência integrada.

## Referências obrigatórias

- **ADRs:** ADR-011
- **Contratos:** Nenhum contrato específico; atualizar documentação afetada.

## Entregáveis mínimos

- [ ] artefato técnico/documental versionado;
- [ ] ownership e fronteiras explícitos;
- [ ] testes ou validações automatizadas adequadas ao escopo;
- [ ] exemplos válidos e inválidos quando houver contrato;
- [ ] riscos, lacunas, migration e rollback registrados;
- [ ] matriz de rastreabilidade atualizada.

## Critérios de aceite

- [ ] não inventa requisito de produto ainda não aprovado na Fase B;
- [ ] respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- [ ] não cria dependência circular, função redundante ou módulo genérico sem owner;
- [ ] lint/typecheck/test/doctor aplicáveis passam;
- [ ] revisão independente concluída;
- [ ] evidências anexadas ao handoff.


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
| `FOUND-0008@A0.1` | `IMPLEMENTATION_OWNER` | Fixar ferramentas e comandos reprodutíveis para Python e TypeScript. | YES | `IN_PROGRESS` |

### Dependências

- **Dependências normativas da Fase B:** `FOUND-0001`.
- **Dependências de execução derivadas na Fase F:** nenhuma adicional.
- **Gate(s) de sprint:** `A0.1<-ENTRY`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0008.md`](../file-plans/FOUND-0008.md)
- **Estado:** remediação documental autorizada; o inventário final contém exatamente 23 paths, incluindo os dois testes de auditoria autorizados pelo Owner. As seis correções técnicas permanecem pendentes neste gate documental.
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
- **Estado:** `CHANGES_REQUESTED_REMEDIATION_NOT_EXECUTED`; o review anterior permanece registrado e nenhum finding é representado como corrigido neste gate documental.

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
- **Review independente anterior:** `CHANGES_REQUESTED`.
- **Implementação:** `IN_PROGRESS`.
- **Nova revisão independente:** `NOT_EXECUTED`.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
