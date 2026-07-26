# Plano de arquivos — FOUND-0011

- **Issue:** Definir política de branches, worktrees e ownership
- **Owner primário:** `PLATFORM`
- **Status:** `IN_PROGRESS` — exatamente oito caminhos materializados,
  reconciliados ou regenerados; PR draft e review separado pendentes
- **Regra:** somente os oito caminhos abaixo estão autorizados. Nenhum deles
  declara runtime ou funcionalidade de produto.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.1 | `IMPLEMENTATION_OWNER` | YES | Evitar sobreposição de arquivos centrais entre agentes. |

## Arquivos por ocorrência

### FOUND-0011@A0.1

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0011.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0011.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0011.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | QA/Platform | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `CREATE` | `/10-audit/evidence/FOUND-0011/A0.1/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/CODEOWNERS` | Platform | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/00-governance/BRANCH_AND_WORKTREE_POLICY.md` | Tech Lead | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Reconciliação executada

- **Matriz F:** recebeu somente a linha administrativa da própria matriz e as
  atualizações de operação/estado das linhas de `FOUND-0011@A0.1`; todas as
  linhas de outras ocorrências permanecem byte-equivalentes à baseline.
- **Semântica de `/CODEOWNERS`:** o arquivo físico está `EXISTS` pela linha
  materializadora de `FOUND-0001@A0.1`; a linha modificadora da FOUND-0011
  permanece `PLANNED_NOT_CREATED` para não declarar um segundo materializer,
  conforme a semântica fail-closed do validator da Fase F.
- **Dependência:** `FOUND-0001`, já integrada, materializou `/CODEOWNERS`; esta
  entrega o modifica sem absorver ou reabrir o escopo da FOUND-0001.
- **Serialização:** `FOUND-0001@A0.1 → FOUND-0011@A0.1`, conforme `FCR-003`.
  O registro permanece `RESOLVED` como ordenação obrigatória; não é permissão
  para escrita paralela.
- **Critérios relacionados:** `AC-FOUND-0011-GATE-01` a
  `AC-FOUND-0011-GATE-06`, com resultados factuais no evidence bundle.
- **Superfícies:** API, banco, frontend, Geo, IA, contratos, schemas e
  migrations não são alterados.
- **Evidência:** `/10-audit/evidence/FOUND-0011/A0.1/review.json`.
- **Rollback:** restaurar somente as linhas e os oito caminhos desta ocorrência por
  revert seletivo antes da integração ou `git revert` em PR após integração;
  preservar as linhas da FOUND-0001 e o `FCR-003`.

## Autorizações preparatórias integradas

As autorizações das PRs preparatórias foram reconciliadas com a implementação
materializada. Elas preservam a matriz F e a projeção de Final Readiness como
artefatos administrativos derivados, sem ampliar runtime ou funcionalidade.

### Reconciliação da matriz F

- **Caminho e operação futura:** `MODIFY_EXISTING` em `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`.
- **Owner:** `PLATFORM`.
- **Issue e ocorrência:** `FOUND-0011`; `FOUND-0011@A0.1`.
- **Estado:** arquivo físico `EXISTS`; operação futura `PLANNED_NOT_IMPLEMENTED`; inclusão administrativa `DOCUMENT_ONLY`, sem declarar runtime.
- **Justificativa:** reconciliar o estado físico de `/CODEOWNERS`; diferenciar a existência física do arquivo da mudança específica da FOUND-0011; registrar a criação futura da política de branches e worktrees; preservar a rastreabilidade da Fase F; vincular caminhos, critérios, ownership, testes e evidência; e eliminar o bloqueador `PLANNING_BLOCKED_FILE_PLAN`.
- **Dependência:** `FOUND-0001`, já integrada, materializou `/CODEOWNERS`; esta autorização não absorve escopo nem altera a entrega da FOUND-0001.
- **Critérios relacionados:** `AC-FOUND-0011-GATE-01`, `AC-FOUND-0011-GATE-03`, `AC-FOUND-0011-GATE-04`, `AC-FOUND-0011-GATE-05` e `AC-FOUND-0011-GATE-06`, todos preservados em `NOT_EXECUTED`.
- **Serialização:** `FOUND-0001@A0.1 → FOUND-0011@A0.1`; `FCR-003`; `/CODEOWNERS`. A modificação futura da matriz permanece serializada sob owner único e não pode ocorrer em paralelo com outro escritor do mesmo arquivo.
- **Colisões relevantes:** `FCR-003` continua `RESOLVED` por dependência direta bloqueante; a futura reconciliação administrativa não cria dependência circular, não altera o collision register e não autoriza caminhos de outra issue.
- **Validação futura:** diff restrito às linhas de `FOUND-0011@A0.1`; validação estrutural da matriz e dos shared paths; `unittest` de `10-audit/tests`; `sync_contract_registry.py --check`; `validate_final_readiness.py --check`; `git diff --check`; e review independente.
- **Evidência futura:** resultados por `criterion_id`, diff exato e review em `/10-audit/evidence/FOUND-0011/A0.1/review.json`; nenhum bundle de evidência é criado por esta alteração preparatória.
- **Rollback desta autorização:** revert seletivo somente da linha e desta seção adicionadas ao file plan, sem alteração da matriz, sem reescrita de histórico e sem impacto sobre a entrega já integrada da FOUND-0001.

## Autorização preparatória para a projeção de Final Readiness

Esta alteração preparatória autoriza a futura regeneração canônica de
`10-audit/final-readiness-validation.json`.

A projeção não é modificada nesta PR.
A implementação principal da FOUND-0011 permanece pausada até o merge e
a revisão desta autorização.

- **Caminho e operação futura:** `MODIFY_EXISTING` em `/10-audit/final-readiness-validation.json`.
- **Owner canônico:** `QA/Platform`, conforme a ocorrência existente de `FOUND-0008@A0.1` para o mesmo caminho na matriz da Fase F e em seu file plan; o owner primário da FOUND-0011 permanece `PLATFORM`.
- **Classificação, ocorrência e estado:** `PHASE_F_ADMIN`; `DOCUMENT_ONLY`; `FOUND-0011@A0.1`; arquivo físico `EXISTS`; operação futura `PLANNED_NOT_IMPLEMENTED`, sem declarar runtime.
- **Justificativa:** a implementação principal da FOUND-0011 modifica legitimamente `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` ao adicionar uma linha administrativa autorizada para a própria ocorrência, elevando `planned_file_rows` de `1880` para `1881`. `/10-audit/final-readiness-validation.json` é a projeção versionada derivada dessa matriz e das demais fontes canônicas; após a alteração da matriz, deve ser regenerada pelo mecanismo canônico para que `10-audit/validate_final_readiness.py --check` deixe de reportar a projeção normativa como stale.
- **Dependência e limitação de escopo:** a regeneração futura depende do merge e da revisão desta autorização e deve refletir somente as alterações já autorizadas nas fontes canônicas da FOUND-0011, inclusive a linha administrativa da matriz. Esta autorização não permite edição manual nem conteúdo arbitrário na projeção, não autoriza outro path e não regenera ou modifica a projeção nesta PR.
- **Critérios relacionados:** `AC-FOUND-0011-GATE-01`, `AC-FOUND-0011-GATE-03`, `AC-FOUND-0011-GATE-04`, `AC-FOUND-0011-GATE-05` e `AC-FOUND-0011-GATE-06`, preservados em `NOT_EXECUTED` nesta alteração preparatória.
- **Teste e validator futuros:** executar `10-audit/validate_final_readiness.py --update` exclusivamente para a regeneração canônica após reconciliar a branch principal com `main`; depois executar `unittest` de `10-audit/tests`, `10-audit/sync_contract_registry.py --check`, `10-audit/validate_final_readiness.py --check` e `git diff --check`. Nenhum validator em modo de escrita integra esta PR.
- **Evidência futura:** registrar o diff exato, hashes e exit codes dos comandos por `criterion_id` em `/10-audit/evidence/FOUND-0011/A0.1/review.json`; a presente PR não cria nem modifica evidência.
- **Serialização operacional:** a branch `foundation/FOUND-0011-branch-worktree-ownership`, na worktree `..\geo_simulation-found-0011`, permanece local, não publicada, frozen e read-only durante esta PR. A retomada deve seguir integralmente o procedimento obrigatório abaixo; não é permitida escrita simultânea nas worktrees preparatória e principal da implementação.
- **Risco:** uma regeneração antecipada, manual ou concorrente pode incorporar fontes não autorizadas, mascarar uma projeção stale ou ampliar o diff. O controle é manter a implementação pausada, usar somente o validator canônico após o merge e revisar que a futura projeção reflita exclusivamente as fontes autorizadas.
- **Rollback desta PR preparatória:** remover somente a entrada de `/10-audit/final-readiness-validation.json` e esta seção do file plan por revert em PR após integração, sem reescrever histórico; não modificar a matriz, a projeção, os sete arquivos da implementação pausada nem a branch principal da implementação; preservar a worktree pausada até a decisão de retomada.
- **Rollback futuro da projeção:** restaurar primeiro as fontes canônicas autorizadas e então regenerar a projeção pelo validator; nunca editar manualmente para simular consistência; executar novamente `10-audit/validate_final_readiness.py --check` e registrar hashes e exit codes.

## Procedimento obrigatório de retomada da implementação principal

Após o review e o squash merge desta PR preparatória:

### 1. Atualização de `main` e preflight da worktree pausada

1. a worktree principal, reservada para `main`, MUST estar limpa e executar
   fast-forward de `main` em relação a `origin/main`;
2. o SHA de `main`, de `origin/main` e de `refs/heads/main` no remote MUST ser
   confirmado e registrado;
3. a autorização integrada do oitavo caminho,
   `10-audit/final-readiness-validation.json`, com owner `QA/Platform`,
   categoria `PHASE_F_ADMIN`, operação `MODIFY_EXISTING`, estado `EXISTS`,
   runtime `DOCUMENT_ONLY`, ocorrência `FOUND-0011@A0.1` e mecanismo
   `10-audit/validate_final_readiness.py --update`, MUST ser confirmada na nova
   `main`;
4. a worktree pausada `..\geo_simulation-found-0011` MUST ser inspecionada
   antes de qualquer operação mutante;
5. qualquer divergência de branch, worktree, refs, autorização, escopo ou
   conteúdo MUST bloquear a retomada.

### 2. Verificação dos sete caminhos antes do checkpoint

Antes do checkpoint, a branch
`foundation/FOUND-0011-branch-worktree-ownership` MUST continuar sem commits
acima da baseline, o staging MUST estar vazio e o diff da implementação MUST
conter exatamente estes sete caminhos:

```text
00-governance/BRANCH_AND_WORKTREE_POLICY.md
08-delivery/issues/FOUND-0011.md
08-delivery/file-plans/FOUND-0011.md
08-delivery/test-plans/FOUND-0011.md
CODEOWNERS
10-audit/PHASE_F_FILE_PLAN_MATRIX.csv
10-audit/evidence/FOUND-0011/A0.1/review.json
```

Os hashes dos sete caminhos MUST ser calculados e registrados antes do
checkpoint. Nenhuma alteração pode ser descartada, restaurada, substituída ou
regenerada. Stash, reset e checkout restaurador MUST NOT ser usados. Qualquer
diferença na quantidade, lista, staging, baseline ou hashes MUST bloquear a
retomada.

### 3. Checkpoint commit local obrigatório

Os sete caminhos MUST ser materializados em um commit local de preservação
antes do merge da nova `main`. O staging MUST ser explícito:

```powershell
git add -- `
  '08-delivery/issues/FOUND-0011.md' `
  '08-delivery/file-plans/FOUND-0011.md' `
  '08-delivery/test-plans/FOUND-0011.md' `
  '00-governance/BRANCH_AND_WORKTREE_POLICY.md' `
  'CODEOWNERS' `
  '10-audit/PHASE_F_FILE_PLAN_MATRIX.csv' `
  '10-audit/evidence/FOUND-0011/A0.1/review.json'
```

Antes do commit, MUST executar:

```powershell
git diff --cached --name-only
git diff --cached --check
git diff --cached --stat
```

O staged diff MUST conter exatamente os sete caminhos. O checkpoint futuro
MUST ser criado com:

```powershell
git commit -m "docs(repo): checkpoint FOUND-0011 before main synchronization [FOUND-0011]"
```

O checkpoint MUST permanecer local nesse momento e MUST NOT ser publicado
isoladamente. Ele MUST NOT representar conclusão da FOUND-0011 nem promover
qualquer critério ou gate; existe somente para preservar o trabalho e tornar o
merge executável. O SHA do checkpoint, os hashes anteriores e a staged file
list MUST ser registrados na evidência final. Amend, rebase, force push e stash
MUST NOT ser usados.

### 4. Worktree limpa antes do merge

Depois do checkpoint, MUST executar:

```powershell
git status --short --branch --untracked-files=all
git diff --cached --name-only
```

O merge da nova `main` somente pode começar com os sete caminhos preservados no
checkpoint, working tree limpa, staging vazio, SHA do checkpoint registrado e
branch ainda não publicada. Qualquer mudança staged, unstaged ou untracked
MUST bloquear o merge.

### 5. Merge normativo da nova `main`

A referência escolhida MUST estar atualizada, ser confirmada e ter seu SHA
registrado na evidência. A nova `main` MUST ser integrada por merge:

```powershell
git merge main
```

ou, após a confirmação das refs:

```powershell
git merge origin/main
```

Rebase e force push MUST NOT ser usados. O merge MUST preservar o checkpoint e
deve produzir o conflito esperado em
`08-delivery/file-plans/FOUND-0011.md`. Se esse conflito não for produzido, o
diff completo MUST ser inspecionado antes de prosseguir; nenhum arquivo pode
ser descartado silenciosamente.

### 6. Resolução consciente do file plan

O conflito esperado em `08-delivery/file-plans/FOUND-0011.md` MUST ser resolvido
manual e conscientemente. A versão resolvida MUST preservar simultaneamente:

1. as mudanças da implementação principal;
2. a autorização de `10-audit/final-readiness-validation.json`;
3. o owner `QA/Platform`;
4. a categoria `PHASE_F_ADMIN`;
5. o mecanismo `validate_final_readiness.py --update`;
6. as decisões `DR-01` a `DR-09`;
7. este procedimento de checkpoint;
8. este procedimento de retomada;
9. o escopo final de exatamente oito caminhos;
10. rollback e evidência.

Após a resolução, MUST executar:

```powershell
git diff --check
git status --short --branch --untracked-files=all
```

O merge commit somente pode ser concluído depois da resolução e da inspeção.
A evidência MUST registrar o conflito detectado, o arquivo conflitante, a forma
de resolução, a preservação da autorização, o comando de merge e o SHA do merge
commit.

### 7. Escopo final obrigatório

O diff final da implementação MUST conter exatamente estes oito caminhos:

```text
00-governance/BRANCH_AND_WORKTREE_POLICY.md
08-delivery/issues/FOUND-0011.md
08-delivery/file-plans/FOUND-0011.md
08-delivery/test-plans/FOUND-0011.md
CODEOWNERS
10-audit/PHASE_F_FILE_PLAN_MATRIX.csv
10-audit/final-readiness-validation.json
10-audit/evidence/FOUND-0011/A0.1/review.json
```

Não existe exceção por subconjunto nesta implementação. Qualquer quantidade ou
lista diferente de exatamente oito caminhos MUST bloquear commit, push e PR.

### 8. Regeneração canônica da projeção

Somente depois do checkpoint, do merge da nova `main`, da resolução consciente,
da matriz F reconciliada e da confirmação dos oito caminhos autorizados, MUST
ser executado:

```powershell
C:\Users\DGEO2CGEO\Documents\GitHub\geo_simulation\.venv\Scripts\python.exe `
  10-audit/validate_final_readiness.py --update
```

Imediatamente depois, MUST ser executado:

```powershell
C:\Users\DGEO2CGEO\Documents\GitHub\geo_simulation\.venv\Scripts\python.exe `
  10-audit/validate_final_readiness.py --check
```

A projeção é derivada e MUST NOT ser editada manualmente.

### 9. Evidência obrigatória

Depois de `--update`, `--check` e dos demais testes, o arquivo
`10-audit/evidence/FOUND-0011/A0.1/review.json` MUST ser atualizado. Além dos
requisitos já existentes, o bundle MUST registrar explicitamente:

- hashes dos sete caminhos antes do checkpoint;
- SHA do checkpoint e staged file list do checkpoint;
- confirmação da worktree limpa e do staging vazio antes do merge;
- SHA da nova `main`, referência escolhida e comando de merge;
- SHA do merge commit;
- conflito detectado, arquivo conflitante e forma de resolução;
- preservação da autorização e confirmação dos oito caminhos;
- hash da matriz antes e depois;
- hash da projeção antes e depois;
- comando `--update` e seu exit code;
- comando `--check` e seu exit code;
- testes e validators repetidos;
- falhas preexistentes e sua classificação;
- confirmação explícita de que a projeção não foi editada manualmente;
- confirmação de que stash, rebase e force push não foram usados;
- findings, reviews, rollback e estado factual dos gates.

### 10. Fechamento da implementação

Depois da regeneração e da atualização da evidência:

1. todos os testes e validators aplicáveis MUST ser repetidos;
2. `format-check` MUST registrar a falha CRLF factual, caso persista;
3. todo `BLOCKER` e `HIGH` MUST ser resolvido;
4. o diff MUST conter exatamente os oito caminhos autorizados;
5. o checkpoint e o merge commit podem permanecer no histórico da branch;
6. a futura PR principal será integrada a `main` por squash merge, que
   consolidará os commits intermediários;
7. o histórico local MUST NOT ser reescrito ou comprimido;
8. somente após review local a branch pode ser publicada por push normal;
9. a PR principal MUST ser criada como draft;
10. nenhum critério ou gate pode ser promovido sem a evidência factual
    aplicável.

A sequência normativa é:

```text
review e squash merge desta PR
→ fast-forward da main
→ confirmação da autorização do oitavo caminho na main
→ inspeção e hashes dos sete caminhos
→ staging explícito dos sete caminhos
→ checkpoint commit local
→ confirmação de worktree limpa
→ merge da nova main na branch principal
→ conflito real no file plan
→ resolução consciente
→ confirmação de exatamente oito caminhos
→ regeneração canônica da projeção
→ readiness --check
→ repetição de todos os testes e validators
→ atualização de review.json
→ review local
→ commit de conclusão, quando necessário
→ push normal da branch
→ PR draft principal
```

## Decisões do Owner aplicadas

| ID | Decisão aprovada |
|---|---|
| `DR-01` | Autorizar `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` no file plan da FOUND-0011. |
| `DR-02` | Usar a regex aprovada e limite máximo de 100 caracteres para branches. |
| `DR-03` | Permitir exceção automática apenas para `dependabot/**`; outras automações exigem autorização. |
| `DR-04` | Permitir rebase somente antes do primeiro push; após o primeiro push, sincronizar por merge de `main`, sem force push. |
| `DR-05` | Criar worktrees em diretório irmão no padrão `..\geo_simulation-<identificador>`. |
| `DR-06` | Condicionar assinatura de commit à configuração previamente validada. |
| `DR-07` | Usar o prefixo `fix/` para hotfix e aplicar os mesmos gates mínimos. |
| `DR-08` | Definir regras explícitas de CODEOWNERS para caminhos centrais, usando somente o handle real `@raphaelperrut`. |
| `DR-09` | Tratar enforcement remoto em follow-up separado, fora desta alteração preparatória. |

## Critérios, testes, evidência e rollback por caminho

| Caminho | Critérios principais | Testes/oráculo | Evidência | Rollback |
|---|---|---|---|---|
| `/08-delivery/issues/FOUND-0011.md` | GATE-01, GATE-02, GATE-06 | estado factual, superfícies N/A e handoff | `review.json#/criteria` | restaurar ficha anterior |
| `/08-delivery/file-plans/FOUND-0011.md` | GATE-01, GATE-03, GATE-06 | inventário igual aos oito paths | `review.json#/file_plan` | restaurar plano anterior |
| `/08-delivery/test-plans/FOUND-0011.md` | GATE-03, GATE-04, GATE-06 | casos BR/WT/CC/CO/SC e validadores | `review.json#/tests` | restaurar plano anterior |
| `/00-governance/BRANCH_AND_WORKTREE_POLICY.md` | GATE-01, GATE-03 | estrutura normativa, regex e casos negativos | `review.json#/tests` | remover a política por revert |
| `/CODEOWNERS` | GATE-03 | sintaxe, fallback, precedência e handles | `review.json#/codeowners` | restaurar somente as regras centrais adicionadas |
| `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | GATE-01, GATE-03, GATE-06 | diff limitado à ocorrência, schema e validators | `review.json#/file_plan` | restaurar somente as sete linhas da ocorrência |
| `/10-audit/final-readiness-validation.json` | GATE-01, GATE-04, GATE-06 | regenerar exclusivamente por `validate_final_readiness.py --update`; validar por `--check` | `review.json#/commands` | restaurar as fontes canônicas autorizadas e regenerar; nunca editar manualmente |
| `/10-audit/evidence/FOUND-0011/A0.1/review.json` | GATE-04, GATE-05, GATE-06 | JSON parseável, comandos/exit codes/hashes | o próprio bundle; self-hash não registrado | remover antes da integração ou superseder após integração |

## Limites de escopo e review

- Não há ampliação além dos oito caminhos.
- `/10-audit/final-readiness-validation.json` está autorizado com owner
  `QA/Platform`, operação `MODIFY_EXISTING`, estado `EXISTS`, categoria
  `PHASE_F_ADMIN`, runtime `DOCUMENT_ONLY` e ocorrência `FOUND-0011@A0.1`.
- A linha administrativa da matriz eleva `planned_file_rows` de `1880` para
  `1881`; a projeção será regenerada exclusivamente por
  `validate_final_readiness.py --update` e validada em seguida por `--check`.
- Edição manual da projeção é proibida.
- **Checkpoint local:** `c4f54592cf4d522495047b81e0a34abf51d17a3b`,
  contendo exatamente os sete caminhos preservados e sem push isolado.
- **Main integrada:** `main@6d0b7ee9250f292dc1a0ef4c1c842220e78adfdc`
  pelo comando `git merge main`.
- **Conflito e resolução:** somente este file plan entrou em conflito; a
  resolução preservou a implementação principal, a autorização do oitavo
  caminho, as decisões DR-01 a DR-09, evidência e rollback.
- **Merge commit:** `38ba4bce7e541a9e51e39d177c1e7c89b993932e`.
- **Operações ausentes:** nenhum stash, rebase ou force push foi usado.
- **Validação:** projeção regenerada somente por `--update`, `--check=0`, suíte
  específica 40/40, auditoria 57/57, registry/lint/typecheck/doctor aprovados.
- **Falha preexistente:** `format-check=1` somente em
  `tools/toolchain/fixtures/valid.ts`, caminho fora da issue e não alterado.
- `CURRENT_SINGLE_OWNER_MODE` permanece vigente.
- `CODEX_REVIEW`, Owner review e deferred Owner re-review permanecem pendentes
  nesta sessão escritora.
- O waiver de review humano independente não é `PASS` e expira em `A0_1_EXIT`.
- Rulesets, branch protection, required approvals e required CODEOWNERS review
  permanecem follow-up futuro, sem alteração remota nesta issue.
