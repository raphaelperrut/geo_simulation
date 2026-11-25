# Modelo operacional do repositório GitHub

**Versão:** 1.0  
**Data:** 2026-07-16  
**Objetivo:** criar um repositório profissional, rastreável, seguro e adequado ao uso intensivo do Codex.

## 1. Modelo recomendado

- criar o repositório inicialmente como **privado**;
- usar uma organização GitHub quando houver mais de um projeto, equipe ou necessidade institucional;
- manter `main` como única branch permanente;
- usar desenvolvimento trunk-based com branches curtas e pull requests;
- habilitar apenas **Squash merge** e exclusão automática da branch após merge;
- não criar branch `develop`;
- manter documentação e decisões dentro do repositório, não em wiki paralela;
- usar GitHub Projects para fluxo e campos; Milestones para sprints;
- manter Issues como unidade de trabalho e PR como unidade de integração.

Rulesets permitem controlar push, merge, assinatura e checks; GitHub os recomenda como mecanismo de governança de branches e tags. Issue Forms fornecem entrada estruturada, e templates de PR padronizam as informações de revisão.

## 2. Configurações iniciais

### General

- Default branch: `main`.
- Features: Issues `ON`, Projects `ON`, Wiki `OFF`, Discussions `OFF` inicialmente.
- Pull Requests: Squash merge `ON`; merge commits `OFF`; rebase merge `OFF`; auto-merge `ON`.
- Automatically delete head branches: `ON`.
- Releases: usar tags SemVer; não publicar pacote produtivo durante A0.

### Actions

- Workflow permissions padrão: **Read repository contents**.
- Permitir escrita somente com `permissions:` explícito no job/workflow.
- Actions permitidas: GitHub-owned e conjunto explicitamente aprovado.
- Dependabot para GitHub Actions habilitado.
- Segredos nunca ficam em variáveis de repositório comuns quando um Environment é mais adequado.

### Security

- Secret scanning e push protection: `ON` quando disponíveis no plano.
- Dependabot alerts e security updates: `ON`.
- Private vulnerability reporting: `ON` se o repositório se tornar público.
- Commit/tag signing: recomendado; obrigatório em `main` quando todos os bots e colaboradores estiverem preparados.
- Nenhum PAT clássico em workflow; preferir `GITHUB_TOKEN`, OIDC ou GitHub App com menor privilégio.

## 3. Ruleset de `main`

### Regras comuns

- bloquear delete e force push;
- exigir pull request;
- exigir resolução de todas as conversas;
- exigir status checks;
- exigir branch atualizada antes do merge quando houver risco de integração;
- exigir histórico linear;
- impedir bypass rotineiro por administradores;
- restringir push direto;
- exigir PR title no formato definido abaixo.

### Modo solo rigoroso

Use enquanto apenas você puder aprovar PRs:

- required approvals: `0` para evitar deadlock;
- PR obrigatório;
- Codex review e checklist humano obrigatórios por processo;
- checks obrigatórios;
- auto-merge somente depois de todos os checks e conversas resolvidas;
- registrar no PR por que não houve reviewer humano independente.

Esse modo é uma concessão temporária. O autor não deve usar o Codex como prova única de correção.

### Modo equipe

Ative assim que houver reviewer independente:

- required approvals: `1` no geral;
- `2` para segurança, contratos públicos, migrations destrutivas, identity, release e produção;
- require review from Code Owners;
- dismiss stale approvals;
- require approval of the most recent push por pessoa diferente do autor;
- merge queue quando houver volume suficiente de PRs concorrentes.

## 4. CODEOWNERS

O arquivo deve ser ativado somente após substituir os placeholders por usuários ou equipes válidos. Estrutura recomendada:

```text
*                                           @OWNER
/03-architecture/                           @ARCHITECT @OWNER
/05-contracts/                              @ARCHITECT @API_CONTRACT_OWNER
/contexts/identity/                         @IDENTITY_OWNER @SECURITY_OWNER
/contexts/projects/                         @PROJECTS_OWNER
/contexts/catalog/                          @CATALOG_OWNER @LEGAL_OWNER
/contexts/raster/                           @GEO_OWNER
/contexts/editing/                          @EDITING_OWNER @FRONTEND_OWNER
/contexts/segmentation/                     @SEGMENTATION_OWNER @GEO_OWNER
/contexts/ai/                               @AI_OWNER
/contexts/storage/                          @STORAGE_OWNER @SECURITY_OWNER
/contexts/processing/                       @PROCESSING_OWNER @SRE_OWNER
/contexts/analysis/                         @ANALYSIS_OWNER @GEO_OWNER
/migrations/                                @DATABASE_OWNER @TECH_LEAD
/.github/workflows/                         @DEVOPS_OWNER @SECURITY_OWNER
```

## 5. Labels

### Tipo

`type:foundation`, `type:feature`, `type:bug`, `type:spike`, `type:adr`, `type:security`, `type:docs`, `type:chore`.

### Prioridade

`priority:p0`, `priority:p1`, `priority:p2`, `priority:p3`.

### Área

`area:platform`, `area:backend`, `area:frontend`, `area:geo`, `area:ai`, `area:data`, `area:devops`, `area:security`, `area:privacy`, `area:docs`.

### Governança

`needs-adr`, `breaking-change`, `blocked`, `needs-evidence`, `risk:high`, `risk:blocker`.

Status deve ficar no GitHub Project, não duplicado em labels.

## 6. Milestones e GitHub Project

Crie um milestone para cada sprint, começando apenas por `A0.1`. Não importe as 229 issues de uma vez; isso reduz foco e cria backlog ruidoso.

Campos recomendados no Project:

- Status: Backlog, Ready, In Progress, In Review, Blocked, Done;
- Sprint;
- Priority;
- Type;
- Bounded Context;
- Risk;
- Owner;
- Estimate;
- Gate;
- Evidence status.

Views recomendadas: Current Sprint, Ready, Blocked, Architecture/ADR, Security & Privacy, CTO Gates e Roadmap.

## 7. Branches

Formato:

```text
foundation/FOUND-0001-monorepo-layout
feat/GEO-0701-aoi-tool
fix/GEO-0903-idempotency-race
adr/ADR-081-topic
spike/GEO-1501-text2earth-benchmark
docs/FOUND-0013-agents-context
chore/FOUND-0008-toolchain
```

Regras:

- branch parte de `main` verde;
- uma issue principal por branch/PR;
- duração preferencial inferior a três dias;
- rebase/merge de `main` antes da revisão final quando necessário;
- branches de agentes paralelos usam worktrees separadas;
- migrations, schemas e contratos centrais têm owner único e serialização.

## 8. Commits

Use Conventional Commits com o ID da issue:

```text
build(platform): bootstrap monorepo [FOUND-0001]
ci(repo): add architecture validation [FOUND-0008]
feat(raster): validate grid alignment [GEO-0504]
fix(processing): deduplicate retry delivery [GEO-0903]
docs(adr): record inference admission control [ADR-081]
```

Boas práticas:

- commit pequeno, coerente e compilável;
- não misturar refactor amplo e feature;
- não commitar segredos, dados reais, checkpoints ou artefatos grandes;
- assinar commits/tags quando configurado;
- no `main`, usar squash merge com o título da PR como mensagem final.

## 9. Pull requests

Título:

```text
<type>(<scope>): <resultado> [ISSUE-ID]
```

A PR deve conter:

- issue e sprint;
- resultado e fora de escopo;
- ADRs e contratos;
- arquivos e migrations;
- testes/comandos/resultados;
- segurança, privacidade e dados;
- screenshots/artefatos quando aplicável;
- evidências;
- riscos e rollback.

Tamanho: preferir PRs revisáveis. Se a mudança for grande por natureza, decompor por commits e explicar a estratégia de revisão.

## 10. CI recomendada por estágio

### Agora — documentação e governança

- validar JSON/CSV/links Markdown;
- executar validadores A–G e final readiness;
- validar título da PR;
- impedir diff gerado pelos validadores;
- monitorar dependências de Actions.

### A0.1

- format/lint Python e TypeScript;
- typecheck;
- testes por package;
- architecture/dependency tests;
- ownership/file collision checks;
- lockfile consistency.

### A0.2/A0.3

- migration checks;
- contract/schema tests e fixtures negativas;
- integration tests com PostGIS/Redis/S3;
- geo conformance;
- AIBackend/model-manifest conformance sem exigir GPU em todo PR.

### A0.4 e adiante

- SAST, secret scanning, dependency review, SBOM e container scan;
- smoke/E2E;
- benchmark em pipeline controlado;
- deploy em ambientes com approvals;
- evidence bundle e release provenance.

## 11. Environments

Criar progressivamente:

- `development`: sem dados reais;
- `staging`: integração completa e dados sintéticos/sanitizados;
- `pilot`: aprovação manual, usuários controlados, sem SLO produtivo;
- `production`: required reviewers, branch/tag restrita, secrets próprios e gate CTO.

Um job associado a Environment deve obedecer às protection rules antes de acessar seus segredos.

## 12. Arquivos já incluídos nesta baseline

- `.github/ISSUE_TEMPLATE/*.yml` — forms estruturados;
- `.github/pull_request_template.md`;
- `.github/workflows/repository-governance.yml`;
- `.github/dependabot.yml`;
- `.github/CODEOWNERS.example`;
- scripts de bootstrap e importação em `04-engineering/github/`.

Esses arquivos profissionalizam o repositório documental. Eles não marcam `FOUND-0001` ou `FOUND-0011` como implementadas; a issue só termina após evidência e revisão.

## 13. Referências oficiais

- [GitHub — rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
- [GitHub — Issue Forms](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms)
- [GitHub — pull request templates](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/creating-a-pull-request-template-for-your-repository)
- [GitHub — secure use of Actions](https://docs.github.com/en/actions/reference/security/secure-use)
- [GitHub — workflow token permissions](https://docs.github.com/actions/reference/authentication-in-a-workflow)
- [GitHub — environments](https://docs.github.com/actions/deployment/targeting-different-environments/using-environments-for-deployment)
- [GitHub — signed commits](https://docs.github.com/en/authentication/managing-commit-signature-verification/about-commit-signature-verification)

## 14. Projeção de dependencies por ocorrência

A fonte de verdade permanece nas matrizes B/F e no
[modelo de dependências](../03-architecture/REQUIREMENT_DEPENDENCY_DAG.md).
ISSUE_CLOSURE pode ser projetada como native blocked by somente quando
native_projectable=YES para o par inteiro. OCCURRENCE_EVIDENCE não deve
manter blocker nativo que aguarde o encerramento posterior do produtor.
O mesmo vale para prerequisite de closure aplicável somente a ocorrência
tardia do consumidor: ela não bloqueia seu trabalho inicial.
Os modos derivados CONTRACT_GATE_NO_FULL_CLOSURE, CONTRACT_AND_EVIDENCE_GATE
e CONTRACT_AND_INTEGRATION_GATE (FOUND-0057) são sempre native_projectable=NO
e permanecem visíveis apenas pelo binding; não alteram vínculos nativos.

Relações NO continuam visíveis pelo binding (IDs, occurrence, capability,
artifact e evidence), usando Gate/Evidence status e referência à matriz,
sem simular satisfação por fechamento de Issue. Distinguir sempre total
normativo, derivado, bindings e pares native-projectable. Os 80 pares
normativos incluem somente 79 elegíveis a native blocked by; 304 derivados
permanecem em camada distinta. Elegibilidade não autoriza sincronização.

Dependency-unblocked != Ready: além de prerequisites satisfeitas, exigir
Issue OPEN, occurrence no Sprint autorizado, gates satisfeitos, nenhuma
condição explícita Blocked/In Review e autorização de execução. Issue futura
desbloqueada continua Backlog, sem blocker artificial para serializar Sprints.

IDs internos legados permanecem canônicos. Em sincronização futura autorizada,
GEO-3205@3.2 corresponde a Sprint 32 — Índices espectrais e estatísticas zonais,
não mais Sprint 30. Esta alteração local não modifica milestones, dependencies
ou Project Status remotos.
