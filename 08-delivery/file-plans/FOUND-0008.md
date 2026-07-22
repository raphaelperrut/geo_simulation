# Plano de arquivos — FOUND-0008

- **Issue:** Configurar lint, typecheck e formatting unificados
- **Owner primário:** `PLATFORM`
- **Status:** `IN_PROGRESS_DOCUMENTAL_GATE`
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
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0008/A0.1/review.json` | QA | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/package.json` | Platform | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/pyproject.toml` | Platform | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/eslint.config.mjs` | Frontend | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/prettier.config.mjs` | Frontend | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/tsconfig.base.json` | Frontend | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/Makefile` | Platform | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/.python-version` | Platform | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/.node-version` | Platform/Frontend | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/tools/toolchain/doctor.py` | Platform | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/tools/toolchain/fixtures/valid.py` | QA/Platform | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/tools/toolchain/fixtures/valid.ts` | QA/Frontend | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/uv.lock` | Platform | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/pnpm-lock.yaml` | Platform/Frontend | `PLANNED_NOT_CREATED` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.

## Decisões normativas do plano

- O inventário acima contém exatamente 21 paths: 7 administrativos/evidência e 14 de entrega técnica.
- Pins: Python `3.12.10`, uv `0.11.29`, Ruff `0.15.22`, mypy `2.3.0`, Node `24.18.0`, pnpm `11.15.0`, ESLint `10.7.0`, `@eslint/js` `10.0.1`, `typescript-eslint` `8.64.0`, `globals` `17.7.0`, Prettier `3.9.5` e TypeScript `6.0.3`.
- Setup Python é locked e fail-closed contra downloads/managed Python; setup Node usa Corepack e frozen lock. A issue não instala Python ou Node.
- O doctor é read-only; as duas fixtures válidas impedem comandos vazios; fixtures inválidas só existem em diretório temporário durante testes negativos.
- `/10-audit/phase-f-validation.json` e `/10-audit/final-readiness-validation.json` são projeções geradas exclusivamente pelos validators canônicos.
- `/package.json`, `/pyproject.toml` e `/Makefile` preservam a materialização histórica da FOUND-0001; a FOUND-0008 não se torna segundo materializer nessas linhas compartilhadas.
- FOUND-0009 mantém ownership dos testes por camada/package; CI Linux permanece `DEFERRED_TO_GEO-0004`.

## Rollback

Reverter por unidade lógica os commits documental, técnico e de evidência; manifests e locks voltam sempre em conjunto. Restaurar somente as linhas desta ocorrência, `FCR-042` e as projeções geradas; remover somente os arquivos exclusivos introduzidos; reexecutar setup frozen, checks da toolchain, Fases A–G e readiness. Não reescrever `main` nem usar force-push.
