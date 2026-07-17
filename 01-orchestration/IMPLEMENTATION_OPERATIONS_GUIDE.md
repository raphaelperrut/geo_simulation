# Guia operacional para iniciar a implementação

**Versão:** 1.0  
**Data:** 2026-07-16  
**Público:** Owner, Tech Lead, QA e agentes Codex  
**Primeira issue:** `FOUND-0001`

## 1. O que fazer com o Markdown recebido

O Markdown não é um documento para “executar inteiro” nem um prompt único. Ele é um sistema de navegação e controle. O procedimento correto é abrir o repositório na raiz, seguir `START_HERE`, escolher uma única issue liberada e fornecer ao Codex apenas o contexto necessário.

A ordem de leitura humana inicial é:

1. `00-governance/START_HERE.md`;
2. `02-product/SYSTEM_COMPLETE_REPORT.md`;
3. `02-product/SPRINT_OUTCOMES_CATALOG.md`;
4. `03-architecture/ADR_PRACTICAL_GUIDE.md`;
5. `04-engineering/GITHUB_REPOSITORY_OPERATING_MODEL.md`;
6. este guia;
7. `01-orchestration/CODEX_OPERATING_MODEL.md`;
8. dossiê A0.1 e `FOUND-0001`.

Depois disso, o trabalho diário passa a ser issue-driven.

## 2. Decisão administrativa zero

Antes do primeiro código, registre formalmente que você, como Owner, autoriza `A0_START`.

1. copie `07-templates/GATE_DECISION.md`;
2. crie `09-status/gates/A0_START_2026-07-16.md`;
3. decisão: `GO`;
4. escopo autorizado: apenas A0.1;
5. registre responsáveis atuais, mesmo que uma pessoa acumule papéis;
6. deixe explícito que produto, piloto e produção continuam bloqueados.

Exemplo de responsabilidades iniciais:

| Papel | Responsabilidade | Pode ser acumulado? |
|---|---|---|
| Owner | escopo, prioridade e gates | sim |
| Tech Lead | arquitetura e integração | sim |
| Platform Owner | monorepo/toolchain/CI | sim |
| QA independente | review não autoral | idealmente outra pessoa |
| Security reviewer | segurança/segredos | pode ser consultor/reviewer periódico |

Se ainda não houver QA humano independente, use o modo solo rigoroso do GitHub e registre a exceção; busque revisão externa antes dos gates A0_EXIT, piloto e produção.

## 3. Preparar a estação Windows

Instale e valide:

```powershell
git --version
gh --version
python --version
node --version
codex --version
```

Ferramentas recomendadas:

- Git for Windows;
- GitHub CLI (`gh`);
- VS Code;
- Codex CLI/app;
- Python 3.12;
- Node LTS que será fixado formalmente no A0.1;
- Docker Desktop/WSL2 somente quando o sprint exigir.

Não decida versões definitivas fora da issue responsável. Registre a versão atual apenas como ambiente de bootstrap.

## 4. Extrair e iniciar o Git

No PowerShell:

```powershell
$zip = "AI_Engineering_Repository_GeoSaaS_Professional_Implementation_Operations_v4.zip"
$dest = "$HOME\source\geosaas"
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Expand-Archive -Path $zip -DestinationPath $dest -Force
Set-Location "$dest\geo-ai-engineering-repository"

git init -b main
git config user.name "SEU NOME"
git config user.email "SEU EMAIL VERIFICADO NO GITHUB"
git status
```

Antes do commit, abra o diretório e confirme que a raiz contém `AGENTS.md`, `README.md`, `00-governance` e `08-delivery`.

## 5. Criar o repositório GitHub

Autentique:

```powershell
gh auth login
gh auth status
```

Crie o repositório privado:

```powershell
gh repo create SEU_ORG_OU_USUARIO/NOME_DO_REPO --private --source . --remote origin
```

Faça o commit da baseline documental:

```powershell
git add .
git commit -S -m "chore(repo): establish approved architecture baseline [A0-START]"
git push -u origin main
```

Caso a assinatura ainda não esteja configurada, não use `-S` até concluir a configuração; não simule assinatura.

## 6. Aplicar a configuração GitHub

Execute primeiro em dry-run:

```powershell
./04-engineering/github/bootstrap_repository.ps1 `
  -Repository "SEU_ORG_OU_USUARIO/NOME_DO_REPO" `
  -Mode Solo
```

Depois revise os comandos e aplique:

```powershell
./04-engineering/github/bootstrap_repository.ps1 `
  -Repository "SEU_ORG_OU_USUARIO/NOME_DO_REPO" `
  -Mode Solo `
  -Apply
```

O script configura opções não destrutivas, cria labels e milestones. Ruleset, owners e secrets exigem revisão manual conforme `GITHUB_REPOSITORY_OPERATING_MODEL.md`.

## 7. Ativar CODEOWNERS

1. copie `.github/CODEOWNERS.example` para `.github/CODEOWNERS`;
2. substitua todos os placeholders;
3. no modo solo, use seu handle como owner temporário;
4. ao adicionar equipe, distribua ownership por contexto;
5. nunca deixe handles inválidos e presuma que review está protegido.

## 8. Configurar o ruleset

Em **Settings → Rules → Rulesets**, crie `main-protection` para a branch `main`.

No modo solo:

- require pull request;
- 0 approvals;
- required status check `repository-governance / validate`;
- require conversation resolution;
- block force pushes/deletions;
- require linear history;
- restrinja bypass.

No modo equipe, altere para 1 aprovação e Code Owner review. Repositórios privados precisam de plano GitHub compatível para rulesets, environments e algumas proteções.

## 9. Criar o Project e o milestone A0.1

Crie um Project “GeoSaaS Delivery” com os campos indicados no modelo GitHub. Crie apenas o milestone `A0.1` inicialmente.

Importe as issues A0.1 em dry-run:

```powershell
python 04-engineering/github/import_sprint_issues.py `
  --repo "SEU_ORG_OU_USUARIO/NOME_DO_REPO" `
  --sprint A0.1
```

Aplique após revisar:

```powershell
python 04-engineering/github/import_sprint_issues.py `
  --repo "SEU_ORG_OU_USUARIO/NOME_DO_REPO" `
  --sprint A0.1 `
  --apply
```

Não importe sprints futuros ainda.

## 10. Validar a baseline local

```powershell
python 10-audit/sync_contract_registry.py --check
python 10-audit/validate_phase_a.py
python 10-audit/validate_phase_b.py
python 10-audit/validate_phase_c.py
python 10-audit/validate_phase_d.py
python 10-audit/validate_phase_e.py
python 10-audit/validate_phase_f.py
python 10-audit/validate_phase_g.py
python 10-audit/validate_final_readiness.py
```

Todos devem retornar `PASS`. Se um falhar depois da extração, não inicie código; investigue integridade, caminhos ou ambiente.

## 11. Iniciar FOUND-0001 com Codex

### 11.1 Criar branch

```powershell
git switch main
git pull --ff-only
git switch -c foundation/FOUND-0001-monorepo-layout
```

### 11.2 Iniciar o Codex na raiz

```powershell
codex
```

Confirme que o diretório exibido é a raiz do repositório. Use `/status` e `/permissions` para verificar sessão e permissões.

### 11.3 Prompt de planejamento

```text
Execute somente planejamento para FOUND-0001 no Sprint A0.1.
Leia AGENTS.md, START_HERE, PROJECT_STATUS, a issue, file plan, test plan,
ADR-011 e MONOREPO_LAYOUT. Não altere arquivos.
Entregue: invariantes, dependências, plano em etapas, arquivos permitidos,
comandos, riscos, rollback e critérios que permanecerão NOT_EXECUTED até teste real.
```

### 11.4 Aprovar o plano

Você deve verificar:

- nenhum código funcional;
- nenhum arquivo fora do file plan sem justificativa;
- nenhuma escolha que conflite com ADR-074;
- nenhuma remoção dos documentos de baseline;
- diretórios apps/contexts/platform/infra coerentes;
- toolchain preparada para ser completada por FOUND-0008;
- CODEOWNERS não inventa pessoas/equipes.

### 11.5 Prompt de implementação

Use o prompt do `CODEX_OPERATING_MODEL.md`. Mantenha a sessão focada.

### 11.6 Revisão humana

```powershell
git status
git diff --stat
git diff --check
git diff
```

Leia todo arquivo criado. Não aceite apenas o resumo do agente.

### 11.7 Review independente com Codex

Abra outra thread/agent, em modo somente leitura, e use o prompt de review. Corrija achados BLOCKER/HIGH antes da PR.

### 11.8 Testes e evidência

Execute somente comandos que existem. Registre resultados reais em `review.json`; não marque gates de review independente como PASS se não houve reviewer elegível.

### 11.9 Commit, push e PR

```powershell
git add <arquivos aprovados>
git commit -S -m "build(platform): bootstrap monorepo [FOUND-0001]"
git push -u origin foundation/FOUND-0001-monorepo-layout
gh pr create --draft --title "build(platform): bootstrap monorepo [FOUND-0001]" --fill
```

Preencha o template, vincule a issue GitHub e milestone A0.1. Mantenha draft até CI verde.

## 12. Após o merge de FOUND-0001

1. atualize issue e Project;
2. gere/valide evidência final;
3. inicie apenas issues desbloqueadas;
4. para paralelo, crie worktree por issue;
5. confira `PHASE_F_FILE_COLLISION_REGISTER.csv`;
6. serialize FOUND-0008 e FOUND-0011 nos arquivos centrais;
7. não inicie FOUND-0014 até todas as issues A0.1 e evidências estarem completas.

Exemplo de worktree:

```powershell
git worktree add ..\geosaas-found-0002 -b foundation/FOUND-0002-dependency-rules main
git worktree add ..\geosaas-found-0003 -b foundation/FOUND-0003-context-owners main
```

## 13. Rotina diária profissional

### Início do dia

- sincronizar `main`;
- conferir Project, blockers e CI;
- escolher uma issue Ready;
- ler mudanças recentes em ADRs/contratos;
- abrir branch/worktree.

### Durante

- commits pequenos;
- testes frequentes;
- decisões novas registradas;
- sem secrets/dados reais;
- atualizar issue com risco ou bloqueio imediatamente.

### Antes da PR

- rebase/atualização;
- lint/typecheck/test/contracts/doctor;
- review Codex read-only;
- review humano;
- evidência e rollback;
- PR template completo.

### Encerramento do sprint

- revisar todas as issues e critérios;
- executar demonstração prevista no catálogo;
- validar dossiê Fase F;
- atualizar status/evidências;
- emitir gate formal;
- criar retrospectiva curta com melhorias de AGENTS.md, prompts, CI e templates.

## 14. Quando parar

Pare e abra decisão/ADR quando:

- o file plan está errado;
- requisito e ADR conflitam;
- dependência bloqueante não foi satisfeita;
- precisa alterar contrato público ou migration;
- dado real/restrito será usado;
- o Codex propõe trocar a stack;
- testes exigem desabilitar segurança;
- há risco BLOCKER/HIGH sem owner;
- o resultado depende de benchmark/custo não executado.

## 15. Resultado esperado da primeira semana

- repositório GitHub privado e protegido;
- baseline documental em `main`;
- Project e milestone A0.1;
- issues A0.1 importadas;
- CI de governança verde;
- A0_START registrado;
- FOUND-0001 implementada por PR e revisada;
- plano das próximas issues desbloqueadas;
- nenhum código funcional prematuro.
