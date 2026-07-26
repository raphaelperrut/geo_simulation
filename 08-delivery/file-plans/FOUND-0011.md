# Plano de arquivos — FOUND-0011

- **Issue:** Definir política de branches, worktrees e ownership
- **Owner primário:** `PLATFORM`
- **Status:** `IN_PROGRESS` — exatamente nove caminhos materializados,
  reconciliados ou regenerados; CI verde incorporado até o evidence cutoff,
  com CI do novo HEAD e review separado sujeitos a verificação externa
- **Regra:** somente os nove caminhos abaixo estão autorizados. Nenhum deles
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
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | QA/Platform | `EXISTS` | DOCUMENT_ONLY |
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
- **Rollback:** restaurar somente as linhas e os nove caminhos desta ocorrência por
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

## Autorização preparatória para a projeção da Fase F

Esta alteração preparatória autoriza a futura regeneração canônica de
`10-audit/phase-f-validation.json`. A projeção não é modificada nem regenerada
nesta PR.

- **Caminho, operação e estado físico:** `MODIFY_EXISTING` em `/10-audit/phase-f-validation.json`; arquivo físico `EXISTS`.
- **Classificação e runtime:** `PHASE_F_ADMIN`; `DOCUMENT_ONLY`, sem declarar runtime funcional.
- **Issue, ocorrência e owner canônico:** `FOUND-0011`; `FOUND-0011@A0.1`; `QA/Platform`, conforme o precedente de `FOUND-0008@A0.1` no file plan e na matriz da Fase F. O owner primário da FOUND-0011 permanece `PLATFORM`.
- **Estado de planejamento:** `PLANNED_NOT_IMPLEMENTED` nesta PR preparatória; a futura regeneração permanece bloqueada até o squash merge e o review separado desta autorização.
- **Fonte canônica:** `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, em conjunto com as demais matrizes, planos e registros consumidos por `10-audit/validate_phase_f.py`; a projeção é derivada e não é fonte autoral.
- **Justificativa:** a FOUND-0011 modifica legitimamente `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`; a matriz passa de `1880` para `1881` linhas de dados; `/10-audit/phase-f-validation.json` é uma projeção versionada derivada; `10-audit/validate_phase_f.py` sempre regenera essa projeção; o CI exige byte-equivalência após a regeneração por meio de `git diff --exit-code`; a projeção rastreada está stale em `file_plan_rows=1880`; a regeneração futura deve ocorrer somente pelo validator canônico; e esta PR preparatória não modifica nem regenera a projeção.
- **Finding de CI:** `P32-CI-001` — no workflow `repository-governance`, run `30192264445`, job `89767521155`, o validator F produziu `file_plan_rows=1881` e o passo `git diff --exit-code` falhou no diff exclusivo `1880 → 1881` da projeção F.
- **Validator responsável e comando canônico futuro:** `10-audit/validate_phase_f.py`, executado somente depois da integração desta autorização:

```powershell
C:\Users\DGEO2CGEO\Documents\GitHub\geo_simulation\.venv\Scripts\python.exe `
  10-audit/validate_phase_f.py
```

- **Ausência de modo check:** `validate_phase_f.py` não oferece `--check`; sua execução default escreve a projeção. O freshness da Fase F deve ser comprovado por `regeneração canônica → inspeção do diff → commit da projeção → git diff --exit-code`.
- **Critérios relacionados:** `AC-FOUND-0011-GATE-01`, `AC-FOUND-0011-GATE-03`, `AC-FOUND-0011-GATE-04`, `AC-FOUND-0011-GATE-05` e `AC-FOUND-0011-GATE-06`; esta autorização não promove critério e os estados factuais devem ser registrados na evidência futura.
- **Testes e validação futuros:** depois de regenerar e inspecionar a projeção F, executar:

```powershell
git diff --check

C:\Users\DGEO2CGEO\Documents\GitHub\geo_simulation\.venv\Scripts\python.exe `
  10-audit/validate_final_readiness.py --update

C:\Users\DGEO2CGEO\Documents\GitHub\geo_simulation\.venv\Scripts\python.exe `
  10-audit/validate_final_readiness.py --check
```

Também devem ser repetidos os testes de `10-audit/tests`,
`10-audit/sync_contract_registry.py --check`, a suíte aplicável e os checks de
CI, sempre com comandos e exit codes factuais.

- **Evidência futura:** `/10-audit/evidence/FOUND-0011/A0.1/review.json` deve registrar o finding, a regeneração canônica, hashes antes/depois, diff, comandos, exit codes, ausência de edição manual, suíte e CI final; esta PR não modifica evidência.
- **Serialização:** a PR draft `#32`, a branch `foundation/FOUND-0011-branch-worktree-ownership` e a worktree `..\geo_simulation-found-0011` permanecem congeladas e read-only até o review separado e o squash merge desta PR preparatória.
- **Risco:** regeneração antecipada, manual ou fora da ordem pode incorporar fonte não autorizada, mascarar staleness ou deixar a cascata inconsistente. O controle é manter a PR #32 congelada, usar somente o validator canônico após o merge e revisar o diff antes de qualquer commit.
- **Proibição de edição manual:** `phase-f-validation.json` MUST NOT ser editado manualmente, inclusive para alterar apenas contagem, status ou errors.
- **Rollback desta PR preparatória:** remover somente esta autorização e restaurar as declarações de escopo anteriores por revert do squash commit; não modificar matriz ou projeções, não modificar a PR #32 e não reescrever histórico. Se a autorização for revertida, a PR #32 MUST NOT ser retomada.
- **Rollback futuro da projeção F:** restaurar primeiro as fontes canônicas; executar novamente `validate_phase_f.py`; conferir o diff; executar final readiness `--update`; executar `--check`; repetir os checks; nunca editar manualmente a projeção.

## Autorização preparatória já integrada para a projeção de Final Readiness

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
- **Serialização operacional:** a PR draft `#32`, a branch publicada `foundation/FOUND-0011-branch-worktree-ownership` e a worktree `..\geo_simulation-found-0011` permanecem frozen e read-only durante esta PR. A retomada deve seguir integralmente o procedimento obrigatório abaixo; não é permitida escrita simultânea nas worktrees preparatória e principal da implementação.
- **Risco:** uma regeneração antecipada, manual ou concorrente pode incorporar fontes não autorizadas, mascarar uma projeção stale ou ampliar o diff. O controle é manter a implementação pausada, usar somente o validator canônico após o merge e revisar que a futura projeção reflita exclusivamente as fontes autorizadas.
- **Rollback desta PR preparatória:** remover somente a entrada de `/10-audit/final-readiness-validation.json` e esta seção do file plan por revert em PR após integração, sem reescrever histórico; não modificar a matriz, a projeção, os sete arquivos da implementação pausada nem a branch principal da implementação; preservar a worktree pausada até a decisão de retomada.
- **Rollback futuro da projeção:** restaurar primeiro as fontes canônicas autorizadas e então regenerar a projeção pelo validator; nunca editar manualmente para simular consistência; executar novamente `10-audit/validate_final_readiness.py --check` e registrar hashes e exit codes.

## Procedimento obrigatório de retomada da implementação principal

Após o review e o squash merge desta PR preparatória:

Estado congelado atual: PR draft `#32`; branch publicada
`foundation/FOUND-0011-branch-worktree-ownership`; worktree
`..\geo_simulation-found-0011`. Os passos 2 a 4 abaixo registram o checkpoint
histórico já concluído e MUST NOT ser repetidos. A retomada operacional atual
começa pela atualização da `main`, inspeção read-only da worktree congelada e
merge normal da nova `main` na branch da PR #32.

### 1. Atualização de `main` e preflight da worktree pausada

1. a worktree principal, reservada para `main`, MUST estar limpa e executar
   fast-forward de `main` em relação a `origin/main`;
2. o SHA de `main`, de `origin/main` e de `refs/heads/main` no remote MUST ser
   confirmado e registrado;
3. as autorizações integradas das projeções
   `10-audit/phase-f-validation.json` e
   `10-audit/final-readiness-validation.json`, com owner `QA/Platform`,
   categoria `PHASE_F_ADMIN`, operação `MODIFY_EXISTING`, estado `EXISTS`,
   runtime `DOCUMENT_ONLY`, ocorrência `FOUND-0011@A0.1` e validators
   canônicos `validate_phase_f.py` e
   `validate_final_readiness.py --update`, MUST ser confirmadas na nova `main`;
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

O merge da nova `main` somente pode começar com os commits existentes
preservados, working tree limpa, staging vazio e SHA atual registrado. A branch
publicada deve ser atualizada somente por merge, commits normais e push normal.
Qualquer mudança staged, unstaged ou untracked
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
2. a autorização de `10-audit/phase-f-validation.json`;
3. a autorização de `10-audit/final-readiness-validation.json`;
4. o owner `QA/Platform`;
5. a categoria `PHASE_F_ADMIN`;
6. os mecanismos `validate_phase_f.py` e
   `validate_final_readiness.py --update`;
7. as decisões `DR-01` a `DR-09`;
8. este procedimento de checkpoint;
9. este procedimento de retomada;
10. o escopo final de exatamente nove caminhos;
11. rollback e evidência.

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

O diff final da implementação MUST conter exatamente estes nove caminhos:

```text
00-governance/BRANCH_AND_WORKTREE_POLICY.md
08-delivery/issues/FOUND-0011.md
08-delivery/file-plans/FOUND-0011.md
08-delivery/test-plans/FOUND-0011.md
CODEOWNERS
10-audit/PHASE_F_FILE_PLAN_MATRIX.csv
10-audit/phase-f-validation.json
10-audit/final-readiness-validation.json
10-audit/evidence/FOUND-0011/A0.1/review.json
```

O staging final MUST ser explícito:

```powershell
git add -- `
  '00-governance/BRANCH_AND_WORKTREE_POLICY.md' `
  '08-delivery/issues/FOUND-0011.md' `
  '08-delivery/file-plans/FOUND-0011.md' `
  '08-delivery/test-plans/FOUND-0011.md' `
  'CODEOWNERS' `
  '10-audit/PHASE_F_FILE_PLAN_MATRIX.csv' `
  '10-audit/phase-f-validation.json' `
  '10-audit/final-readiness-validation.json' `
  '10-audit/evidence/FOUND-0011/A0.1/review.json'

git diff --cached --name-only
git diff --cached --stat
git diff --cached --check
```

Não existe exceção por subconjunto nesta implementação. Qualquer quantidade ou
lista diferente de exatamente nove caminhos MUST bloquear commit, push, PR e
merge.

### 8. Regeneração canônica da projeção

Somente depois do checkpoint histórico, do merge da nova `main`, da resolução
consciente, da matriz F reconciliada e da confirmação dos nove caminhos
autorizados, MUST ser executado:

```powershell
C:\Users\DGEO2CGEO\Documents\GitHub\geo_simulation\.venv\Scripts\python.exe `
  10-audit/validate_phase_f.py
```

O diff da projeção F MUST ser inspecionado. Em seguida, MUST ser executado:

```powershell
C:\Users\DGEO2CGEO\Documents\GitHub\geo_simulation\.venv\Scripts\python.exe `
  10-audit/validate_final_readiness.py --update
```

Imediatamente depois, MUST ser executado:

```powershell
C:\Users\DGEO2CGEO\Documents\GitHub\geo_simulation\.venv\Scripts\python.exe `
  10-audit/validate_final_readiness.py --check
```

As projeções são derivadas e MUST NOT ser editadas manualmente.

### 8.1. Cascata e freshness das projeções

```text
PHASE_F_FILE_PLAN_MATRIX.csv
├──→ phase-f-validation.json
└──→ final-readiness-validation.json

phase-f-validation.json.status/errors
└──→ final-readiness-validation.json.phase_status/errors
```

`validate_phase_g.py` reinvoca `validate_phase_f.py`; isso não substitui a
necessidade de versionar a projeção F atualizada. `final-readiness --check`
valida a projeção normativa da readiness e consome status/errors publicados
pela Fase F, mas não verifica integralmente o freshness detalhado da projeção F.
O freshness da Fase F depende também de
`regeneração canônica → inspeção do diff → commit da projeção →
git diff --exit-code` limpo.

### 9. Evidência obrigatória

Depois de `--update`, `--check` e dos demais testes, o arquivo
`10-audit/evidence/FOUND-0011/A0.1/review.json` MUST ser atualizado. Além dos
requisitos já existentes, o bundle MUST registrar explicitamente:

- findings `P32-CI-001`, `P32-CI-002`, `P32-CI-003`, `P32-CI-004` e
  `P32-CI-005`;
- workflow, run, job, comando `validate_phase_f.py` e reinvocação por
  `validate_phase_g.py`;
- diff `1880 → 1881` e nono caminho;
- PR preparatória, squash commit e nova `main`;
- hashes dos caminhos antes do checkpoint histórico;
- SHA do checkpoint histórico e staged file list correspondente;
- confirmação da worktree limpa e do staging vazio antes do merge;
- SHA da nova `main`, referência escolhida e comando de merge;
- SHA do merge commit;
- conflito detectado, arquivo conflitante e forma de resolução;
- preservação das autorizações e confirmação dos nove caminhos;
- hash da matriz antes e depois;
- hash da projeção F antes e depois;
- comando e exit code do validator F;
- confirmação de nenhuma edição manual;
- hash da final readiness antes e depois;
- comandos `--update` e `--check`, exit codes e resultado factual, inclusive se
  byte-idêntico;
- suíte final, CI verde final e falha CRLF preexistente;
- confirmação de que amend, stash, rebase e force push não foram usados;
- critérios e gates factuais e novo review separado.

### 10. Fechamento da implementação

Depois da regeneração e da atualização da evidência:

1. todos os testes e validators aplicáveis MUST ser repetidos;
2. `format-check` MUST registrar a falha CRLF factual, caso persista;
3. todo `BLOCKER` e `HIGH` MUST ser resolvido;
4. o diff MUST conter exatamente os nove caminhos autorizados;
5. o checkpoint e o merge commit podem permanecer no histórico da branch;
6. a futura PR principal será integrada a `main` por squash merge, que
   consolidará os commits intermediários;
7. o histórico local MUST NOT ser reescrito ou comprimido;
8. somente após review local a branch pode ser atualizada por push normal;
9. a PR #32 MUST permanecer draft até CI verde e nova revisão;
10. nenhum critério ou gate pode ser promovido sem a evidência factual
    aplicável.

A sequência normativa é:

```text
alteração preparatória
→ review separado
→ squash merge
→ atualização da main
→ merge da nova main na branch #32
→ conflito esperado no file plan
→ resolução consciente
→ preservação das autorizações anteriores
→ inclusão do nono caminho
→ confirmação de exatamente nove caminhos
→ validate_phase_f.py
→ inspeção do diff da projeção F
→ validate_final_readiness.py --update
→ validate_final_readiness.py --check
→ suíte e checks
→ atualização de review.json
→ commits normais
→ push normal
→ CI
→ nova revisão da PR #32
```

### 11. Proibições de serialização

Amend, rebase, stash, force push, edição manual das projeções, descarte dos
commits existentes, recriação da branch e fechamento ou substituição da PR #32
são expressamente proibidos.

### 12. Rollback

O rollback desta PR preparatória consiste em remover somente a autorização do
nono caminho e restaurar as declarações de escopo anteriores somente por revert
do squash commit. Não modifica matriz ou projeções, não modifica a PR #32, não
reescreve histórico e proíbe retomar a PR #32 enquanto a autorização estiver
revertida.

O rollback futuro da projeção F deve:

1. restaurar as fontes canônicas;
2. executar novamente `validate_phase_f.py`;
3. conferir o diff;
4. executar `validate_final_readiness.py --update`;
5. executar `validate_final_readiness.py --check`;
6. repetir os checks;
7. nunca editar manualmente a projeção.

## Registro factual da remediação da PR #32

- **PR principal:** `#32`, preservada aberta e draft na branch
  `foundation/FOUND-0011-branch-worktree-ownership`.
- **Finding original:** `P32-CI-001`, workflow `repository-governance`, run
  `30192264445`, job `89767521155`; o validator F gerou
  `file_plan_rows=1881`, mas a projeção versionada continha `1880`.
- **Autorização do nono caminho:** PR #33, squash commit
  `e633169cfc3c33bdefd0c134be82b5a045b41fc9`, modificando somente este file
  plan para autorizar `10-audit/phase-f-validation.json`.
- **Baseline integrada:** `main == origin/main == remote main` em
  `e633169cfc3c33bdefd0c134be82b5a045b41fc9`.
- **Merge:** `git merge main`; exit inicial `1` pelo conflito esperado somente
  neste file plan; merge commit
  `35831117a00171c60f3031cc6785e4302631f46d`.
- **Resolução:** reconciliação manual three-way, sem resolução integral por
  `ours` ou `theirs`, preservando as autorizações das PRs #31/#33, o histórico,
  DR-01 a DR-09, a cascata, a evidência e o rollback.
- **Projeção F:** regenerada somente por `validate_phase_f.py`, sem edição
  manual; diff exclusivo `file_plan_rows: 1880 → 1881`; exit `0`.
- **Final readiness:** `--update=0` e `--check=0`; arquivo byte-idêntico, com
  `planned_file_rows=1881`, fases A–G `PASS` e `errors=[]`.
- **Escopo:** exatamente nove caminhos; não existe exceção por subconjunto e
  nenhum décimo caminho foi produzido.
- **Estado:** issue #18 e ocorrência permanecem `IN_PROGRESS`; o CI de
  `a16e1e895ddac9eb59581f5591b2e9489e6921a3` está concluído e o novo review
  separado permanece pendente; nenhum gate foi promovido.
- **Serialização preservada:** não foram usados amend, rebase, stash ou force
  push; as projeções não foram editadas manualmente.

## Evidence cutoff de R32-EVID-001

- **Evidence cutoff commit:**
  `a16e1e895ddac9eb59581f5591b2e9489e6921a3`.
- **CI incorporado:** run `30220869971`, `status=completed`,
  `conclusion=success`, com
  `headSha=a16e1e895ddac9eb59581f5591b2e9489e6921a3`;
  job `pr-title=89842985151/SUCCESS` e
  job `validate=89842985122/SUCCESS`.
- **Atestação do novo HEAD:**
  `current_head_ci_attestation_mode=EXTERNAL_POST_COMMIT_REVIEW` e
  `current_head_ci_embedded_in_same_commit=false`.
- **Causalidade:** o resultado do CI do commit atual somente é criado após o
  commit ser publicado; portanto ele não pode integrar o próprio conteúdo
  versionado.
- **Proibição de recursão:** é proibido criar novo commit exclusivamente para
  registrar o CI do próprio HEAD. O reviewer deve consultar o GitHub Checks API
  após o push.
- **Condição do review:** o run externo deve estar concluído com `pr-title` e
  `validate` verdes, e seu `headSha` deve coincidir exatamente com o HEAD atual
  da PR. Qualquer commit posterior invalida a aprovação anterior e exige nova
  atestação externa, sem produzir commit recursivo de evidência.
- **Freshness:** a aprovação exige que nenhum commit posterior ao run exista e
  que nenhuma projeção esteja stale. Matriz F, projeção F e projeção final
  permanecem intactas nesta remediação documental.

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
| `/08-delivery/file-plans/FOUND-0011.md` | GATE-01, GATE-03, GATE-06 | inventário igual aos nove paths | `review.json#/file_plan` | restaurar plano anterior |
| `/08-delivery/test-plans/FOUND-0011.md` | GATE-03, GATE-04, GATE-06 | casos BR/WT/CC/CO/SC e validadores | `review.json#/tests` | restaurar plano anterior |
| `/00-governance/BRANCH_AND_WORKTREE_POLICY.md` | GATE-01, GATE-03 | estrutura normativa, regex e casos negativos | `review.json#/tests` | remover a política por revert |
| `/CODEOWNERS` | GATE-03 | sintaxe, fallback, precedência e handles | `review.json#/codeowners` | restaurar somente as regras centrais adicionadas |
| `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | GATE-01, GATE-03, GATE-06 | diff limitado à ocorrência, schema e validators | `review.json#/file_plan` | restaurar somente as sete linhas da ocorrência |
| `/10-audit/phase-f-validation.json` | GATE-01, GATE-04, GATE-06 | regenerar exclusivamente por `validate_phase_f.py`; inspecionar diff; provar freshness por commit e `git diff --exit-code` | `review.json#/pr_32_remediation/phase_f_projection` | restaurar as fontes canônicas e regenerar; nunca editar manualmente |
| `/10-audit/final-readiness-validation.json` | GATE-01, GATE-04, GATE-06 | regenerar exclusivamente por `validate_final_readiness.py --update`; validar por `--check` | `review.json#/commands` | restaurar as fontes canônicas autorizadas e regenerar; nunca editar manualmente |
| `/10-audit/evidence/FOUND-0011/A0.1/review.json` | GATE-04, GATE-05, GATE-06 | JSON parseável, comandos/exit codes/hashes | o próprio bundle; self-hash não registrado | remover antes da integração ou superseder após integração |

## Limites de escopo e review

- Não há ampliação além dos nove caminhos e não existe exceção por subconjunto.
- `/10-audit/phase-f-validation.json` está autorizado com owner `QA/Platform`,
  operação `MODIFY_EXISTING`, estado `EXISTS`, categoria `PHASE_F_ADMIN`,
  runtime `DOCUMENT_ONLY` e ocorrência `FOUND-0011@A0.1`.
- `/10-audit/final-readiness-validation.json` está autorizado com owner
  `QA/Platform`, operação `MODIFY_EXISTING`, estado `EXISTS`, categoria
  `PHASE_F_ADMIN`, runtime `DOCUMENT_ONLY` e ocorrência `FOUND-0011@A0.1`.
- A linha administrativa da matriz elevou `file_plan_rows` e
  `planned_file_rows` de `1880` para `1881`; a projeção F foi regenerada por
  `validate_phase_f.py`, e a projeção final foi reinvocada por `--update` e
  validada em seguida por `--check`.
- Edição manual de qualquer projeção é proibida.
- **Checkpoint local:** `c4f54592cf4d522495047b81e0a34abf51d17a3b`,
  contendo exatamente os sete caminhos preservados e sem push isolado.
- **Main integrada:** `main@e633169cfc3c33bdefd0c134be82b5a045b41fc9`
  pelo comando `git merge main`.
- **Conflito e resolução:** somente este file plan entrou em conflito; a
  resolução preservou a implementação principal, as autorizações do oitavo e
  do nono
  caminho, as decisões DR-01 a DR-09, evidência e rollback.
- **Merge commit:** `35831117a00171c60f3031cc6785e4302631f46d`.
- **Operações ausentes:** nenhum amend, stash, rebase ou force push foi usado.
- **Validação:** projeção F regenerada canonicamente, final readiness
  `--update=0` e `--check=0`, sequência A–G e registry aprovados, auditoria
  57/57. Na worktree da issue, a toolchain permaneceu bloqueada pelo guard de
  dependências; na comparação ambiental da main, lint/typecheck/doctor
  passaram.
- **Falha preexistente:** `format-check=1` somente em
  `tools/toolchain/fixtures/valid.ts`, caminho fora da issue e não alterado.
- `CURRENT_SINGLE_OWNER_MODE` permanece vigente.
- O CI de `a16e1e895ddac9eb59581f5591b2e9489e6921a3` está registrado como verde.
  O CI do novo HEAD usa `EXTERNAL_POST_COMMIT_REVIEW`; `CODEX_REVIEW`, Owner
  review e deferred Owner re-review permanecem pendentes.
- O waiver de review humano independente não é `PASS` e expira em `A0_1_EXIT`.
- Rulesets, branch protection, required approvals e required CODEOWNERS review
  permanecem follow-up futuro, sem alteração remota nesta issue.
