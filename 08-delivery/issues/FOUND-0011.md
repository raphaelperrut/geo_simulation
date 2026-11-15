# FOUND-0011 — Definir política de branches, worktrees e ownership

## Estado atual reconciliado — tarefa vmpipe f717f0bbc70c

- **Status de implementação:** `DONE` — issue `CLOSED`, integrada pelos PRs [#32](https://github.com/raphaelperrut/geo_simulation/pull/32).
- **Review humana:** `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`; waiver não é PASS; expira em `A0_1_EXIT`.
- **Continuidade:** integração concluída; nenhuma pendência histórica de merge, CI ou review abaixo representa estado atual. Checks desta tarefa constam no bundle FOUND-0014, sem atribuí-los aos heads históricos.
- **Controles:** solo-review A0.1 preservado; Codex review != review humano independente; BLOCKER/HIGH aberto impede integração. Sem autorização de A0_1_EXIT, A0_EXIT, piloto ou produção.
- **Evidência/handoff:** `10-audit/evidence/FOUND-0014/A0.1/review.json` e `10-audit/reviews/A0.1_MODULAR_FOUNDATION_REVIEW.md`.

## Histórico, antes da integração

> Todo o conteúdo abaixo é registro histórico preservado, inclusive checkboxes, tabelas, estados e pendências. Foi supersedido pelo estado atual acima; não constitui pendência atual nem aprovação independente.

## Estado documental

- **Status de implementação:** `IN_PROGRESS` — remediação documental da PR #32
  concluída até o evidence cutoff; CI do novo HEAD e review separado dependem
  de verificação externa pós-commit
- **Prontidão documental:** `REQUIREMENTS_APPROVED` — pronta para planejamento/execução no A0, respeitando dependências e gates
- **Etapa:** A0 — Fundação arquitetural
- **Sprint:** A0.1
- **Fonte:** Fase A consolidada, aprovada em 2026-07-15
- **Autoridade:** ADRs aceitos, contratos da Fase A e revisão de requisitos da Fase B

## Objetivo

Evitar sobreposição de arquivos centrais entre agentes.

## Dependências

Nenhuma dependência fundacional explícita.

## Referências obrigatórias

- **ADRs:** ADRs gerais aplicáveis.
- **Contratos:** Nenhum contrato específico; atualizar documentação afetada.

## Entregáveis mínimos

- [x] artefato técnico/documental versionado na branch da issue;
- [x] ownership e fronteiras explícitos;
- [x] testes ou validações automatizadas adequadas ao escopo definidos;
- [x] exemplos válidos e inválidos do branch naming definidos;
- [x] riscos, lacunas, migration `N/A` e rollback registrados;
- [x] matriz de rastreabilidade reconciliada nas linhas da ocorrência.

## Critérios de aceite

- [x] não inventa requisito de produto ainda não aprovado na Fase B;
- [x] respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- [x] não cria dependência circular, função redundante ou módulo genérico sem owner;
- [ ] lint/typecheck/test/doctor aplicáveis passam — suíte `57/57`, registry,
  readiness, lint, typecheck e doctor aprovados; `format-check` permanece
  vermelho por falha CRLF preexistente e fora do escopo;
- [ ] revisão independente concluída;
- [x] evidências factuais anexadas ao handoff local.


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

## Implementação local da ocorrência

- **Política normativa:** `/00-governance/BRANCH_AND_WORKTREE_POLICY.md`.
- **Branch:** `foundation/FOUND-0011-branch-worktree-ownership`.
- **Worktree escritora:** diretório irmão `geo_simulation-found-0011`; a
  worktree principal permanece reservada para `main`.
- **Branch taxonomy:** `foundation`, `feat`, `fix`, `docs`, `chore`, `adr` e
  `spike`, com work ID obrigatório, regex aprovada e limite de 100 caracteres.
- **Sincronização:** rebase somente antes do primeiro push; após publicação,
  merge de `origin/main`; force push proibido.
- **Concorrência:** preflight obrigatório de issue, owner, dependências, gate,
  collision register, worktrees, branches, PRs e caminhos planejados.
- **Arquivos centrais:** writes sobrepostos são serializados; ausência de lock,
  claim ou lease não autoriza escrita concorrente.
- **Ownership:** o ownership de Bounded Contexts da `FOUND-0003` é preservado;
  esta issue governa somente a capacidade transversal `PLATFORM`.
- **CODEOWNERS:** fallback e regras existentes preservados; cobertura central
  explícita usa apenas `@raphaelperrut`.
- **Modo de operação:** `CURRENT_SINGLE_OWNER_MODE`; CODEOWNERS, Codex review e
  Owner review não criam segregação humana.
- **Enforcement remoto:** rulesets, branch protection, required approvals,
  required CODEOWNERS review, Teams, colaboradores e outras configurações
  remotas permanecem fora do escopo e exigem follow-up autorizado.
- **Superfícies de produto:** API, banco, frontend, Geo e IA permanecem `N/A`;
  contratos, schemas, migrations e runtime permanecem inalterados.
- **Evidência agregada:** `/10-audit/evidence/FOUND-0011/A0.1/review.json`.
- **Rollback:** antes da integração, descartar/reverter somente a branch; após
  integração, usar branch dedicada e `git revert` por PR, restaurando somente
  as linhas da ocorrência e preservando histórico/evidência.
- **Handoff:** branch e PR draft devem ser entregues para review separado; esta
  ocorrência não será marcada `DONE` antes de review e integração.

## Estado factual da retomada

- **Finding:** `P32-CI-001` bloqueou o job `validate` do workflow
  `repository-governance` (run `30192264445`, job `89767521155`): a matriz
  possuía `1881` linhas, mas `phase-f-validation.json` permanecia versionada
  com `file_plan_rows=1880`.
- **Autorizações:** a PR #31 integrou o oitavo caminho
  `/10-audit/final-readiness-validation.json`; a PR #33 integrou o nono caminho
  `/10-audit/phase-f-validation.json` no squash commit
  `e633169cfc3c33bdefd0c134be82b5a045b41fc9`.
- **Preservação:** os sete caminhos anteriores foram preservados no checkpoint
  local `c4f54592cf4d522495047b81e0a34abf51d17a3b`.
- **Sincronização atual:** `main`, `origin/main` e o remote foram confirmados em
  `e633169cfc3c33bdefd0c134be82b5a045b41fc9`; essa ref foi integrada por
  `git merge main`, sem amend, stash, rebase ou force push.
- **Conflito:** somente `/08-delivery/file-plans/FOUND-0011.md`; resolução
  consciente preservou a implementação, as autorizações das PRs #31/#33, os
  procedimentos históricos e as decisões DR-01 a DR-09. Merge commit:
  `35831117a00171c60f3031cc6785e4302631f46d`.
- **Projeção F:** regenerada exclusivamente por `validate_phase_f.py`, sem
  edição manual; diff exclusivo `file_plan_rows: 1880 → 1881`,
  `status=PASS`, `errors=[]`.
- **Projeção final:** `validate_final_readiness.py --update` e `--check`
  retornaram `0`; o arquivo permaneceu byte-idêntico, com
  `planned_file_rows=1881`, fases A–G `PASS` e `errors=[]`.
- **Suítes:** sequência A–G e registry PASS; auditoria 57/57; readiness PASS.
  Na worktree da issue, a toolchain foi bloqueada por
  `ERR_PNPM_VERIFY_DEPS_BEFORE_RUN`; na comparação ambiental da `main`, lint,
  typecheck e doctor passaram, com doctor 81/81.
- **Falha preexistente:** `format-check` permanece vermelho somente em
  `tools/toolchain/fixtures/valid.ts`, fora do escopo e sem alteração nesta
  issue; os blobs e SHA-256 de `main` e da branch são idênticos.
- **Escopo final:** exatamente nove caminhos documentais/administrativos,
  nenhum décimo caminho.
- **CI incorporado:** o commit
  `a16e1e895ddac9eb59581f5591b2e9489e6921a3` é o
  `evidence_cutoff_commit`. O run `30220869971` foi concluído com `SUCCESS`
  nesse mesmo `headSha`; os jobs `pr-title` (`89842985151`) e `validate`
  (`89842985122`) também concluíram com `SUCCESS`.
- **Finding desta remediação:** `R32-EVID-001` é remediado no conteúdo pela
  adoção formal do evidence cutoff. O CI do novo commit documental não é
  incorporado no próprio commit: usa
  `current_head_ci_attestation_mode=EXTERNAL_POST_COMMIT_REVIEW` e
  `current_head_ci_embedded_in_same_commit=false`.
- **Estado remoto:** a mesma PR #32 permanece aberta e draft. Após o push, o
  reviewer deve comprovar externamente que o run verde aponta exatamente para
  o HEAD atual e que não existe commit posterior.
- **Causalidade:** o CI do próprio commit somente existe depois de sua criação e
  publicação. Não será criado outro commit exclusivamente para registrar esse
  CI; tal commit recursivo é proibido.
- **Próximo gate:** novo review separado; GATE-05 permanece pendente, a issue
  #18 permanece aberta e `IN_PROGRESS`, e nenhum gate A0/piloto/produção foi
  promovido.

## Definition of Done

A issue só pode ser marcada `DONE` após integração revisada. Conclusão desta issue não autoriza implementação funcional além do escopo fundacional.

<!-- PHASE_F_REVIEW_START -->
## Plano executável e revisão — Fase F revalidada

### Sprint e ocorrências

| Ocorrência | Papel | Escopo exclusivo | Pode encerrar a issue? | Status |
|---|---|---|---:|---|
| `FOUND-0011@A0.1` | `IMPLEMENTATION_OWNER` | Evitar sobreposição de arquivos centrais entre agentes. | YES | `IN_PROGRESS` |

### Dependências

- **Dependências normativas da Fase B:** nenhuma explícita.
- **Dependências de execução derivadas na Fase F:** `FOUND-0001` — serializa a edição de `CODEOWNERS` após o layout base.
- **Gate(s) de sprint:** `A0.1<-ENTRY`.
- **Regra:** dependência derivada organiza execução técnica; não amplia requisito funcional nem substitui a autoridade da Fase B.

### Arquivos

- **Plano completo:** [`08-delivery/file-plans/FOUND-0011.md`](../file-plans/FOUND-0011.md)
- **Estado:** exatamente nove caminhos autorizados foram materializados,
  reconciliados ou regenerados na branch da issue. Nenhum runtime ou arquivo
  funcional faz parte da entrega.
- **Mudança fora do plano:** exige owner, justificativa, análise de colisão e novo review.

### API, Banco, Frontend, Geo e IA

| Superfície | Modo | Justificativa semântica |
|---|---|---|
| API | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir política de branches, worktrees e ownership” e no objetivo: Evitar sobreposição de arquivos centrais entre agentes. |
| Banco | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir política de branches, worktrees e ownership” e no objetivo: Evitar sobreposição de arquivos centrais entre agentes. |
| Frontend | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir política de branches, worktrees e ownership” e no objetivo: Evitar sobreposição de arquivos centrais entre agentes. |
| Geo | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir política de branches, worktrees e ownership” e no objetivo: Evitar sobreposição de arquivos centrais entre agentes. |
| IA | `N/A` | não há mudança nem obrigação específica nesta superfície; decisão baseada em “Definir política de branches, worktrees e ownership” e no objetivo: Evitar sobreposição de arquivos centrais entre agentes. |

### Testes

- **Plano completo:** [`08-delivery/test-plans/FOUND-0011.md`](../test-plans/FOUND-0011.md)
- **Critérios canônicos vinculados:** `6` (`0` requisitos funcionais + `6` gates de issue).
- **Estado:** plano detalhado materializado; resultados factuais são registrados
  após execução em `/10-audit/evidence/FOUND-0011/A0.1/review.json`.

### Artefatos

- `AUDIT`: `/10-audit/evidence/FOUND-0011/A0.1/review.json`;
- `REPORT`: `/10-audit/evidence/FOUND-0011/A0.1/review.json#/criteria`;
- `FILE_PLAN`: `/08-delivery/file-plans/FOUND-0011.md`;
- `TEST_PLAN`: `/08-delivery/test-plans/FOUND-0011.md`;
- artefatos técnicos adicionais conforme os modos de superfície, sempre com hash, lineage, versão, ambiente e owner.

### Critérios

- A fonte canônica é `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`; checkboxes auxiliares não são recontados como critérios de aceite.
- Cada critério possui `criterion_id`, oráculo canônico, tipo de teste, evidência planejada e estado de execução.
- Issues multi-sprint somente podem ser encerradas pela ocorrência com `closure_authority=YES`, após validar evidências das ocorrências anteriores.

### Review

- **Reviewers mínimos:** Tech Lead + QA independente.
- **Resultado documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** `IN_PROGRESS` — materializada na PR draft #32, com CI verde
  versionado até `a16e1e895ddac9eb59581f5591b2e9489e6921a3`; CI do novo HEAD
  sujeito a `EXTERNAL_POST_COMMIT_REVIEW` e review separado ainda pendente.
- **Governança temporária A0.1:** `CODEX_REVIEW=NOT_EXECUTED`;
  `OWNER_REVIEW=NOT_EXECUTED`; `OWNER_DEFERRED_REVIEW=NOT_EXECUTED`;
  `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`, sem
  equivalência a `PASS` e com expiração em `A0_1_EXIT`.
- **Enforcement remoto:** `NOT_EXECUTED / OUT_OF_SCOPE`; nenhuma proteção
  remota é declarada por esta implementação.
- **Saídas operacionais futuras:** `APPROVED`, `CHANGES_REQUESTED` ou `BLOCKED`.
- **Segregação:** autor não pode ser o único aprovador; `BLOCKER/HIGH` impede merge ou encerramento.

<!-- PHASE_F_REVIEW_END -->
