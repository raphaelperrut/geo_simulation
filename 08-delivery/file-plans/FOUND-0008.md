# Plano de arquivos — FOUND-0008

- **Issue:** Configurar lint, typecheck e formatting unificados
- **Owner primário:** `PLATFORM`
- **Status:** `PLANNED_NOT_IMPLEMENTED`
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
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0008/A0.1/review.json` | QA | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/pyproject.toml` | Platform | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/eslint.config.mjs` | Frontend | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/prettier.config.mjs` | Frontend | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/Makefile` | Platform | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/.python-version` | Platform | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/.node-version` | Platform/Frontend | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/uv.lock` | Platform | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/pnpm-lock.yaml` | Platform/Frontend | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/tsconfig.base.json` | Frontend | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_OR_MODIFY` | `/.npmrc` | Platform/Frontend | `PLANNED_NOT_CREATED` | NO |

Mudança fora desta lista exige atualização do plano, justificativa de ownership e novo review antes do merge.
