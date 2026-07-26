# Plano de testes e critérios — FOUND-0011

- **Issue:** Definir política de branches, worktrees e ownership
- **Status de execução:** `IN_PROGRESS` — suíte específica 40/40 (75/75
  asserções), suíte de auditoria 57/57 e validators aprovados; review separado
  pendente e `format-check` vermelho por falha preexistente
- **Fonte canônica:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Evidência agregada:** `/10-audit/evidence/FOUND-0011/A0.1/review.json`
- **Regra:** nenhum resultado é `PASS` antes da execução factual. O
  `format-check` vermelho deve permanecer vermelho e ser classificado apenas
  após comparação reproduzível com a baseline.

## Perfis de execução

- suíte de política inline, read-only exceto temporários fora do repositório;
- suíte Python de `10-audit/tests`;
- `sync_contract_registry.py --check`;
- `validate_phase_a.py` a `validate_phase_g.py`, sabendo que escrevem projeções;
- `validate_phase_f.py` como único gerador canônico da projeção F, sem modo
  read-only;
- `validate_final_readiness.py --update`;
- `validate_final_readiness.py --check`;
- `corepack pnpm@11.15.0 run format-check`;
- `corepack pnpm@11.15.0 run lint`;
- `corepack pnpm@11.15.0 run typecheck`;
- `corepack pnpm@11.15.0 run doctor`;
- controles Git de escopo, whitespace e matriz.

## Convenções da tabela

- **Comando P:** suíte inline que lê a política, `CODEOWNERS`, matrizes e estado
  Git sem criar fixture versionada.
- **Comando G:** comandos Git read-only da worktree da issue e da principal.
- **Factual:** preenchido após a execução no evidence bundle.
- **Estado inicial:** `NOT_EXECUTED`; o resultado final deve usar apenas estado
  factual já existente no repositório, como `PASS`, `FAIL`, `NOT_EXECUTED` ou
  `NOT_APPLICABLE`.

## Branch naming

| Test ID | Cenário | Entrada | Comando | Oráculo | Esperado | Factual | Critério | Evidência | Plataforma | Estado |
|---|---|---|---|---|---|---|---|---|---|---|
| `BR-01` | nomes válidos | sete exemplos aprovados | P | regex e len ≤100 | todos aceitos | PASS | GATE-03 | `review.json#/tests/BR-01` | all | `PASS` |
| `BR-02` | prefixo inválido | `feature/GEO-0701-aoi` | P | regex | rejeitado | PASS | GATE-03 | `review.json#/tests/BR-02` | all | `PASS` |
| `BR-03` | ID ausente | `docs/policy-without-id` | P | regex | rejeitado | PASS | GATE-03 | `review.json#/tests/BR-03` | all | `PASS` |
| `BR-04` | ID lowercase | `foundation/found-0011-policy` | P | regex | rejeitado | PASS | GATE-03 | `review.json#/tests/BR-04` | all | `PASS` |
| `BR-05` | espaço | `fix/GEO-0903 idempotency` | P | regex | rejeitado | PASS | GATE-03 | `review.json#/tests/BR-05` | all | `PASS` |
| `BR-06` | slug vazio | `foundation/FOUND-0011-` | P | regex | rejeitado | PASS | GATE-03 | `review.json#/tests/BR-06` | all | `PASS` |
| `BR-07` | comprimento 100 | nome sintético de 100 chars | P | regex e len | aceito | PASS | GATE-03 | `review.json#/tests/BR-07` | all | `PASS` |
| `BR-08` | comprimento 101 | nome sintético de 101 chars | P | limite 100 | rejeitado | PASS | GATE-03 | `review.json#/tests/BR-08` | all | `PASS` |
| `BR-09` | exceção Dependabot | `dependabot/npm_and_yarn/x` | P | exceção exata `dependabot/**` | aceito como automação | PASS | GATE-03 | `review.json#/tests/BR-09` | all | `PASS` |
| `BR-10` | outro bot | `renovate/npm` sem autorização | P | somente Dependabot automático | rejeitado | PASS | GATE-03 | `review.json#/tests/BR-10` | all | `PASS` |
| `BR-11` | base divergente | SHA base ≠ main/remote | P | preflight fail-closed | início bloqueado | PASS | GATE-01 | `review.json#/tests/BR-11` | all | `PASS` |

## Worktrees

| Test ID | Cenário | Entrada | Comando | Oráculo | Esperado | Factual | Critério | Evidência | Plataforma | Estado |
|---|---|---|---|---|---|---|---|---|---|---|
| `WT-01` | branch única | inventário porcelain | G/P | um branch por worktree | verdadeiro | PASS | GATE-03 | `review.json#/tests/WT-01` | Windows | `PASS` |
| `WT-02` | principal em main | worktree principal | G | branch `main`, limpa | verdadeiro | PASS | GATE-01 | `review.json#/tests/WT-02` | Windows | `PASS` |
| `WT-03` | detached HEAD | cenário documental controlado | P | escrita proibida | bloqueado | PASS | GATE-03 | `review.json#/tests/WT-03` | all | `PASS` |
| `WT-04` | worktree suja | status sintético com modificação | P | reutilização proibida | bloqueado | PASS | GATE-03 | `review.json#/tests/WT-04` | all | `PASS` |
| `WT-05` | cleanup | merge + inventário de arquivos | P | inspeção antes da remoção | exigida | PASS | GATE-06 | `review.json#/tests/WT-05` | all | `PASS` |
| `WT-06` | path Windows | `..\geo_simulation-found-0011` | P | comando normativo presente | válido | PASS | GATE-03 | `review.json#/tests/WT-06` | Windows | `PASS` |
| `WT-07` | path Linux | `../geo_simulation-found-0011` | P | equivalente documentado | válido | PASS | GATE-03 | `review.json#/tests/WT-07` | Linux/macOS documental | `PASS` |
| `WT-08` | prune | `prunable`/prune automático | P | não autoriza cleanup | rejeitado | PASS | GATE-03 | `review.json#/tests/WT-08` | all | `PASS` |

## Concorrência

| Test ID | Cenário | Entrada | Comando | Oráculo | Esperado | Factual | Critério | Evidência | Plataforma | Estado |
|---|---|---|---|---|---|---|---|---|---|---|
| `CC-01` | PR no mesmo path | PR sintética toca `CODEOWNERS` | P | overlap bloqueia | bloqueado | PASS | GATE-03 | `review.json#/tests/CC-01` | all | `PASS` |
| `CC-02` | worktree concorrente | dois writers no mesmo path | P | overlap bloqueia | bloqueado | PASS | GATE-03 | `review.json#/tests/CC-02` | all | `PASS` |
| `CC-03` | duas issues no CODEOWNERS | FOUND-0001 e FOUND-0011 | P | ordem FCR-003 | serializado | PASS | GATE-03 | `review.json#/tests/CC-03` | all | `PASS` |
| `CC-04` | ausência de lock | nenhum lock/claim/lease | P | não é autorização | bloqueio permanece | PASS | GATE-03 | `review.json#/tests/CC-04` | all | `PASS` |
| `CC-05` | collision register | `FCR-003` | P | `RESOLVED` + dependência correta | válido | PASS | GATE-03 | `review.json#/tests/CC-05` | all | `PASS` |
| `CC-06` | central sem serialização | path central com dois writers | P | escrita proibida | bloqueado | PASS | GATE-03 | `review.json#/tests/CC-06` | all | `PASS` |

## CODEOWNERS

| Test ID | Cenário | Entrada | Comando | Oráculo | Esperado | Factual | Critério | Evidência | Plataforma | Estado |
|---|---|---|---|---|---|---|---|---|---|---|
| `CO-01` | arquivo ativo | `/CODEOWNERS` | P | arquivo raiz existe | verdadeiro | PASS | GATE-03 | `review.json#/tests/CO-01` | all | `PASS` |
| `CO-02` | sintaxe | linhas não comentário | P | pattern + owner | válido | PASS | GATE-03 | `review.json#/tests/CO-02` | all | `PASS` |
| `CO-03` | handle real | `@raphaelperrut` | P | único handle autorizado | verdadeiro | PASS | GATE-03 | `review.json#/tests/CO-03` | all | `PASS` |
| `CO-04` | Team inexistente | `@platform` | P | handle proibido | rejeitado | PASS | GATE-03 | `review.json#/tests/CO-04` | all | `PASS` |
| `CO-05` | precedência | fallback + específico posterior | P | última regra prevalece | específico aplicável | PASS | GATE-03 | `review.json#/tests/CO-05` | all | `PASS` |
| `CO-06` | fallback | caminho sem regra específica | P | `* @raphaelperrut` | coberto | PASS | GATE-03 | `review.json#/tests/CO-06` | all | `PASS` |
| `CO-07` | cobertura central | paths centrais aprovados | P | todas as regras presentes | coberto | PASS | GATE-03 | `review.json#/tests/CO-07` | all | `PASS` |
| `CO-08` | owner do arquivo | `/CODEOWNERS` | P | owner explícito real | coberto | PASS | GATE-03 | `review.json#/tests/CO-08` | all | `PASS` |
| `CO-09` | autor independente | autor = owner | P | não conta como independente | rejeitado como review independente | PASS | GATE-05 | `review.json#/tests/CO-09` | all | `PASS` |

## Escopo

| Test ID | Cenário | Entrada | Comando | Oráculo | Esperado | Factual | Critério | Evidência | Plataforma | Estado |
|---|---|---|---|---|---|---|---|---|---|---|
| `SC-01` | exatamente nove paths | diff commitado + não commitado + untracked | G/P | conjunto = nove autorizados | verdadeiro | PASS | GATE-01 | `review.json#/tests/SC-01` | Windows | `PASS` |
| `SC-02` | nenhum funcional | paths/diff | P | sem Python/TS/produto | verdadeiro | PASS | GATE-02 | `review.json#/tests/SC-02` | all | `PASS` |
| `SC-03` | nenhum gate | diff | P | A0/piloto/produção não promovidos | verdadeiro | PASS | GATE-01 | `review.json#/tests/SC-03` | all | `PASS` |
| `SC-04` | nenhuma config remota | inventário de ações | P | somente consultas + push/PR ao final | verdadeiro | PASS | GATE-01 | `review.json#/tests/SC-04` | all | `PASS` |
| `SC-05` | matriz restrita | baseline × branch | P | somente FOUND-0011 muda; uma linha própria adicionada | verdadeiro | PASS | GATE-03 | `review.json#/tests/SC-05` | all | `PASS` |
| `SC-06` | projeção F canônica | `phase-f-validation.json` | `validate_phase_f.py` | sem edição manual; diff exclusivo `file_plan_rows: 1880 → 1881`; `errors=[]` | verdadeiro | PASS | GATE-04 | `review.json#/tests/SC-06` | Windows | `PASS` |
| `SC-07` | final readiness reconciliada | `final-readiness-validation.json` | `--update` + `--check` | exit `0/0`, byte-idêntica, `planned_file_rows=1881`, fases A–G `PASS`, `errors=[]` | verdadeiro | PASS | GATE-04 | `review.json#/tests/SC-07` | Windows | `PASS` |
| `SC-08` | ausência de décimo caminho | união commitado + não commitado + untracked | G | contagem `9`, lista exata, inesperados `[]` | verdadeiro | PASS | GATE-01 | `review.json#/tests/SC-08` | Windows | `PASS` |
| `SC-09` | reinvocação pelo validator G | sequência A–G | `validate_phase_g.py` | F reinvocada, `file_plan_rows=1881`, nenhuma projeção adicional em diff semântico | verdadeiro | PASS | GATE-04 | `review.json#/tests/SC-09` | Windows | `PASS` |
| `SC-10` | CI do evidence cutoff | `repository-governance` | GitHub Actions | `run=30220869971`, `headSha=a16e1e895ddac9eb59581f5591b2e9489e6921a3`, `pr-title=SUCCESS`, `validate=SUCCESS` | verdadeiro | PASS | GATE-05 | `review.json#/tests/SC-10` | GitHub | `PASS` |
| `SC-EVIDENCE-CUTOFF` | CI do novo HEAD sem recursão | commit-pai verde + novo commit documental | GitHub Checks API após push | bundle contém CI verde do commit-pai; run externo aponta para o HEAD atual; nenhum commit posterior; nenhum commit criado só para registrar o próprio CI | pendente de review externo pós-commit | PENDING_EXTERNAL_POST_COMMIT_REVIEW | GATE-05/GATE-06 | `review.json#/tests/SC-EVIDENCE-CUTOFF` | GitHub | `PENDING_EXTERNAL_POST_COMMIT_REVIEW` |

## Critérios canônicos e resultados

| ID | Oráculo resumido | Evidência | Estado factual atual |
|---|---|---|---|
| `AC-FOUND-0011-GATE-01` | diff limitado, requisito e configuração remota inalterados | `review.json#/criteria/AC-FOUND-0011-GATE-01` | `PASS` |
| `AC-FOUND-0011-GATE-02` | invariantes e superfícies de produto inalterados | `review.json#/criteria/AC-FOUND-0011-GATE-02` | `PASS` |
| `AC-FOUND-0011-GATE-03` | ownership, serialização, regex e CODEOWNERS válidos | `review.json#/criteria/AC-FOUND-0011-GATE-03` | `PASS` |
| `AC-FOUND-0011-GATE-04` | suíte, lint, typecheck, doctor e format-check factuais | `review.json#/criteria/AC-FOUND-0011-GATE-04` | `IN_PROGRESS` — `format-check` classificado como `PREEXISTING_TOOLCHAIN_FAILURE` |
| `AC-FOUND-0011-GATE-05` | review separado; waiver não é PASS | `review.json#/criteria/AC-FOUND-0011-GATE-05` | `WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` |
| `AC-FOUND-0011-GATE-06` | evidence bundle, hashes, lineage, rollback e handoff | `review.json#/criteria/AC-FOUND-0011-GATE-06` | evidência versionada `PASS` até o cutoff; CI do HEAD atual `PENDING_EXTERNAL_POST_COMMIT_REVIEW` |

## Execução factual agregada

| Comando/check | Exit code | Resultado factual |
|---|---:|---|
| suíte inline BR/WT/CC/CO/SC + estrutura da política | 0 | `PASS`, 40/40 casos e 75/75 asserções |
| `unittest discover` após regeneração canônica | 0 | `PASS`, 57/57 |
| `sync_contract_registry.py --check` | 0 | `PASS` |
| `validate_phase_f.py` | 0 | `PASS`; única mudança `file_plan_rows: 1880 → 1881`, sem edição manual |
| sequência `validate_phase_a.py` … `validate_phase_g.py` | 0 cada | `PASS`; A–E e G sem diff semântico adicional; G reinvocou F |
| `validate_final_readiness.py --update` | 0 | `PASS`; bytes permaneceram idênticos, `planned_file_rows=1881`, fases A–G `PASS`, `errors=[]` |
| `validate_final_readiness.py --check` | 0 | `PASS`; `planned_file_rows=1881`, projeção versionada atual |
| toolchain na worktree da issue | 1 cada | `BLOCKED_ENVIRONMENT`; `ERR_PNPM_VERIFY_DEPS_BEFORE_RUN`, sem instalação |
| `pnpm format-check` na main, antes/depois | 1 | `PREEXISTING_TOOLCHAIN_FAILURE`, somente `valid.ts` |
| `pnpm lint` na main com ambiente existente | 0 | `PASS` |
| `pnpm typecheck` na main com ambiente existente | 0 | `PASS` |
| `pnpm doctor` na main com ambiente existente | 0 | `PASS`, 81/81 |
| quatro comandos pnpm na worktree da issue | 1 cada | `BLOCKED_ENVIRONMENT`; guard `ERR_PNPM_VERIFY_DEPS_BEFORE_RUN`, sem instalação |
| diff/hash de `valid.ts` entre main e issue | 0 | idêntico, SHA-256 `84f9fedf...d05aad` |
| CI do evidence cutoff `a16e1e8…` | 0 | `PASS`; run `30220869971`, `headSha=a16e1e895ddac9eb59581f5591b2e9489e6921a3`, `pr-title=89842985151/SUCCESS`, `validate=89842985122/SUCCESS` |
| CI do novo HEAD | N/A antes do push | `PENDING_EXTERNAL_POST_COMMIT_REVIEW`; deve ser comprovado externamente, apontar para o HEAD atual e não gerar commit recursivo |

O blocker de projeção foi resolvido pela autorização integrada da PR #31 e pela
regeneração canônica do oitavo caminho. O problema CRLF de `valid.ts` permanece
fora do escopo, é classificado como `PREEXISTING_TOOLCHAIN_FAILURE` e não foi
mascarado nem marcado como `PASS`. Não há finding local `BLOCKER` ou `HIGH`.

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0011@A0.1` | `IMPLEMENTATION_OWNER` | Evitar sobreposição de arquivos centrais entre agentes. | YES |

## Limitações obrigatórias

- Testes negativos de worktree são simulações/inspeções controladas; nenhuma
  worktree destrutiva adicional é criada.
- Linux/macOS é validado documentalmente nesta sessão Windows e permanece
  sujeito à execução futura em CI/host compatível.
- `CODEX_REVIEW`, Owner review e deferred Owner re-review permanecem
  posteriores à sessão escritora. O CI do novo HEAD é verificado externamente
  após o push; não é incorporado no próprio commit e não autoriza outro commit
  exclusivamente para registrar esse CI.
- O waiver humano independente permanece
  `WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`, nunca `PASS`.
- Nenhum resultado promove `A0_1_EXIT`, `A0_EXIT`, piloto ou produção.
