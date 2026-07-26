# Plano de arquivos — FOUND-0011

- **Issue:** Definir política de branches, worktrees e ownership
- **Owner primário:** `PLATFORM`
- **Status:** `PLANNED_NOT_IMPLEMENTED`
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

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
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0011/A0.1/review.json` | QA | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/CODEOWNERS` | Platform | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/00-governance/BRANCH_AND_WORKTREE_POLICY.md` | Tech Lead | `PLANNED_NOT_CREATED` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Autorização preparatória para reconciliação da matriz

Esta alteração preparatória autoriza a futura modificação da matriz.
Ela não modifica a matriz nesta PR.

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

1. a worktree principal MUST atualizar `main` por fast-forward;
2. a worktree pausada MUST ser inspecionada antes de qualquer operação mutante;
3. os sete caminhos já materializados MUST ser preservados;
4. a nova `main` MUST ser integrada à branch
   `foundation/FOUND-0011-branch-worktree-ownership` por merge;
5. rebase MUST NOT ser usado nessa retomada, apesar de a branch ainda não ter
   sido publicada, porque já existe trabalho local materializado e auditado;
6. force push MUST NOT ser usado;
7. o conflito esperado em
   `08-delivery/file-plans/FOUND-0011.md` MUST ser resolvido conscientemente;
8. a resolução MUST preservar simultaneamente:
   a. as atualizações da implementação principal;
   b. a autorização integrada de
      `10-audit/final-readiness-validation.json`;
   c. as decisões `DR-01` a `DR-09`;
   d. o escopo final de oito caminhos;
9. nenhum dos sete caminhos existentes pode ser descartado, substituído ou
   regenerado silenciosamente durante a resolução;
10. após o merge e a resolução, o diff MUST ser conferido antes da regeneração;
11. `10-audit/validate_final_readiness.py --update` MUST ser executado somente
    depois de a matriz F reconciliada estar presente na branch;
12. `10-audit/validate_final_readiness.py --check` MUST ser executado
    imediatamente após a regeneração;
13. a projeção MUST NOT ser editada manualmente;
14. `10-audit/evidence/FOUND-0011/A0.1/review.json` MUST ser atualizado depois
    da regeneração, do `--check` e dos demais testes finais;
15. o evidence bundle MUST registrar:
    a. o merge de `main`;
    b. a resolução do conflito;
    c. a preservação dos sete caminhos;
    d. a inclusão do oitavo caminho;
    e. os hashes antes e depois;
    f. os comandos e exit codes;
16. antes do commit principal, o diff MUST conter exatamente os oito caminhos
    autorizados, ou um subconjunto expressamente justificado pelo file plan;
17. todos os testes e validators aplicáveis MUST ser repetidos após a resolução;
18. o commit, push e PR principal somente podem ocorrer depois da confirmação de
    zero `BLOCKER` e zero `HIGH`.

A sequência normativa é:

```text
review e squash merge desta PR
→ fast-forward da main
→ inspeção da worktree pausada
→ merge da main na branch principal
→ resolução consciente do file plan
→ preservação dos sete caminhos e da nova autorização
→ confirmação dos oito caminhos
→ regeneração canônica da projeção
→ readiness --check
→ repetição dos testes e validators
→ atualização de review.json
→ review
→ commit, push e PR principal
```

## Decisões do Owner para a implementação futura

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
