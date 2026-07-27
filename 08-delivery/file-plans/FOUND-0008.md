# Plano de arquivos — FOUND-0008

- **Issue:** Configurar lint, typecheck e formatting unificados
- **Owner primário:** `PLATFORM`
- **Status da entrega original:** `DONE` — issue `#15` fechada; PR `#28` integrada pelo merge commit `70813433f3897685c8e0486ebdbf976061f73eac`
- **Corrective follow-up:** `PASS_AUTHOR_VALIDATION` — issue `#36`; revisão independente, CI conclusivo e merge pendentes
- **Regra:** caminhos de runtime abaixo são planos autorizados; sua presença neste documento não declara que o arquivo ou a funcionalidade existe.

## Ocorrências

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.1 | `IMPLEMENTATION_OWNER` | YES | Fixar ferramentas e comandos reprodutíveis para Python e TypeScript. |

## Arquivos por ocorrência

### FOUND-0008@A0.1

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0008.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0008.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0008.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_COLLISION_REGISTER.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | QA/Platform | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | QA/Platform | `EXISTS` | DOCUMENT_ONLY |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0008/A0.1/review.json` | QA | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/package.json` | Platform | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/pnpm-workspace.yaml` | Platform | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/pyproject.toml` | Platform | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/eslint.config.mjs` | Frontend | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/prettier.config.mjs` | Frontend | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/tsconfig.base.json` | Frontend | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/Makefile` | Platform | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/.python-version` | Platform | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/.node-version` | Platform/Frontend | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/tools/toolchain/doctor.py` | Platform | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/tools/toolchain/fixtures/valid.py` | QA/Platform | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/tools/toolchain/fixtures/valid.ts` | QA/Frontend | `EXISTS` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/10-audit/tests/test_final_readiness_cli.py` | QA/Platform | `EXISTS` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/10-audit/tests/test_phase_f_shared_path_validation.py` | QA/Platform | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/uv.lock` | Platform | `EXISTS` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/pnpm-lock.yaml` | Platform/Frontend | `EXISTS` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/.gitattributes` | Platform | `EXISTS` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Decisões normativas do plano

- Os primeiros 24 paths preservam integralmente o inventário histórico da entrega original.
- O corrective follow-up autorizado pela issue `#36` acrescenta somente `/.gitattributes` como 25º path: `MODIFY_EXISTING`, owner canônico `Platform`, estado `EXISTS`, categoria `DELIVERY` e runtime `NO`.
- `tools/toolchain/fixtures/valid.ts` permanece no inventário histórico, mas não recebe diff no follow-up; seu blob continua `b9139d6b7628c8f98f72277846e526b5a2afda84`.
- O inventário corrente contém exatamente 25 paths: 8 administrativos/evidência e 17 de entrega técnica.
- A terceira revisão independente confirmou `RRV-FOUND-0008-001` e `RRV-FOUND-0008-002` como `REMEDIATED`, não abriu novos findings e decidiu `APPROVED_FOR_OWNER_REVIEW`; o Owner decidiu `APPROVED_WITH_DEFERRED_RISKS`.
- Os riscos aceitos e deferidos são a execução Linux/CI sob ownership de GEO-0004, Make ausente no host Windows e a proveniência Python limitada à detecção fail-closed de roots conhecidos. Nenhum deles altera o inventário ou bloqueia o merge da FOUND-0008.
- Os dois testes de auditoria adicionais foram autorizados pelo Owner para corrigir `RVW-FOUND-0008-004` e `RVW-FOUND-0008-006`. `CODEOWNERS` aplica o owner padrão, o histórico confirma finalidade de QA/Platform, não existe ocorrência anterior desses paths na matriz F, não há colisão aberta e nenhuma outra issue os bloqueia.
- A expansão cria uma única ocorrência para cada novo path; portanto não altera o collision register nem `FCR-042`.
- `/pnpm-workspace.yaml` foi materializado por FOUND-0001, pertence a Platform segundo `CODEOWNERS` e será evoluído futuramente por GEO-0001. A ocorrência FOUND-0008 adiciona apenas o guard `verifyDepsBeforeRun: error`, preserva os roots existentes e fica serializada no FCR-048 entre FOUND-0001 e GEO-0001.
- Pins: Python `3.12.10`, uv `0.11.29`, Ruff `0.15.22`, mypy `2.3.0`, Node `24.18.0`, pnpm `11.15.0`, ESLint `10.7.0`, `@eslint/js` `10.0.1`, `typescript-eslint` `8.64.0`, `globals` `17.7.0`, Prettier `3.9.5` e TypeScript `6.0.3`.
- Setup Python é locked, inclui explicitamente os grupos pinados `dev` e `audit` e é fail-closed contra downloads/managed Python; setup Node usa Corepack e frozen lock. O bootstrap canônico exclusivo é `corepack pnpm@11.15.0 --config.verify-deps-before-run=false run setup`; checks nunca recebem esse override. A issue não instala Python ou Node e não exige `pip install` separado.
- O doctor é read-only/offline, valida coerência manifest-lock por checks estruturais e oficiais, bloqueia rede do Corepack e não sincroniza; as duas fixtures válidas impedem comandos vazios e fixtures inválidas só existem em temporários.
- Checks não-setup devem falhar no pnpm antes do lifecycle quando `node_modules` estiver ausente/stale; com `node_modules` válido, usam o preflight portável de `.venv` e uv `--no-sync`.
- O doctor valida estruturalmente o YAML, o valor exato do guard, ausência de `.npmrc`/config conflitante, bootstrap exclusivo no `Makefile`, locks e lifecycles; resultado autoral final `81/81`.
- A instalação frozen com pnpm `11.15.0` confirmou que `/pnpm-lock.yaml` permanece byte a byte inalterado; o guard não muda importer, resolução ou hash do `packageManager`.
- Os dois testes de auditoria operam em cópias temporárias; a projeção real de readiness permaneceu byte a byte inalterada e a mutação de `/package.json` é independente da ordem física.
- `/10-audit/phase-f-validation.json` e `/10-audit/final-readiness-validation.json` são projeções geradas exclusivamente pelos validators canônicos.
- `/package.json`, `/pyproject.toml`, `/pnpm-workspace.yaml` e `/Makefile` preservam a materialização histórica da FOUND-0001; a FOUND-0008 apenas os evolui após a dependência normativa.
- FOUND-0009 mantém ownership dos testes por camada/package; CI Linux permanece `DEFERRED_TO_GEO-0004`.

## Rollback

Reverter por unidade lógica os commits documental, técnico, de testes e de evidência; manifests e locks voltam sempre em conjunto. Restaurar somente as linhas desta ocorrência, `FCR-042`, `FCR-048` e as projeções geradas; em `/pnpm-workspace.yaml`, remover apenas o guard da FOUND-0008 e preservar os roots materializados por FOUND-0001; reverter as alterações nos dois testes de auditoria sem removê-los; remover somente os arquivos exclusivos introduzidos; reexecutar setup frozen, checks da toolchain, Fases A–G e readiness. Não reescrever `main` nem usar force-push.

Para o corrective follow-up da issue `#36`, usar `git revert` nos commits do follow-up, removendo somente a regra `*.ts text eol=lf`, a linha `/.gitattributes` da ocorrência e o registro corretivo append-only conforme novo evento auditável; regenerar as projeções pelos writers canônicos. Não alterar `valid.ts`, não reescrever evidência histórica e não usar amend, rebase ou force push.
