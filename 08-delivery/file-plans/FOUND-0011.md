# Plano de arquivos — FOUND-0011

- **Issue:** Definir política de branches, worktrees e ownership
- **Owner primário:** `PLATFORM`
- **Status:** `BLOCKED` — sete caminhos materializados/reconciliados; a
  validação final requer um oitavo caminho não autorizado
- **Regra:** somente os sete caminhos abaixo estão autorizados. Nenhum deles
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
- **Rollback:** restaurar somente as sete linhas/caminhos desta ocorrência por
  revert seletivo antes da integração ou `git revert` em PR após integração;
  preservar as linhas da FOUND-0001 e o `FCR-003`.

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
| `/08-delivery/file-plans/FOUND-0011.md` | GATE-01, GATE-03, GATE-06 | inventário igual aos sete paths | `review.json#/file_plan` | restaurar plano anterior |
| `/08-delivery/test-plans/FOUND-0011.md` | GATE-03, GATE-04, GATE-06 | casos BR/WT/CC/CO/SC e validadores | `review.json#/tests` | restaurar plano anterior |
| `/00-governance/BRANCH_AND_WORKTREE_POLICY.md` | GATE-01, GATE-03 | estrutura normativa, regex e casos negativos | `review.json#/tests` | remover a política por revert |
| `/CODEOWNERS` | GATE-03 | sintaxe, fallback, precedência e handles | `review.json#/codeowners` | restaurar somente as regras centrais adicionadas |
| `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | GATE-01, GATE-03, GATE-06 | diff limitado à ocorrência, schema e validators | `review.json#/file_plan` | restaurar somente as sete linhas da ocorrência |
| `/10-audit/evidence/FOUND-0011/A0.1/review.json` | GATE-04, GATE-05, GATE-06 | JSON parseável, comandos/exit codes/hashes | o próprio bundle; self-hash não registrado | remover antes da integração ou superseder após integração |

## Limites de escopo e review

- Não há ampliação além dos sete caminhos.
- O validator de readiness exige atualizar
  `/10-audit/final-readiness-validation.json` após a linha administrativa da
  matriz elevar `planned_file_rows` para `1881`. Esse oitavo caminho não está
  autorizado e não foi alterado; o veredito é
  `FOUND_0011_IMPLEMENTATION_BLOCKED_FILE_PLAN`.
- `CURRENT_SINGLE_OWNER_MODE` permanece vigente.
- `CODEX_REVIEW`, Owner review e deferred Owner re-review permanecem pendentes
  nesta sessão escritora.
- O waiver de review humano independente não é `PASS` e expira em `A0_1_EXIT`.
- Rulesets, branch protection, required approvals e required CODEOWNERS review
  permanecem follow-up futuro, sem alteração remota nesta issue.
