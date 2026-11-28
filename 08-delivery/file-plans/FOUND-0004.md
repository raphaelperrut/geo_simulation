# Plano de arquivos — FOUND-0004

- **Issue:** Definir convenções de módulos e limite de tamanho
- **Owner primário:** `PLATFORM`
- **Ocorrência:** `FOUND-0004@A0.1`
- **Status:** `OWNER_AUTHORIZED_IMPLEMENTATION`
- **Writer:** único, em branch/worktree dedicada
- **Regra:** somente paths e operações desta lista são autorizados.

## Escopo

Bloquear arquivos gigantes, módulos genéricos e sinais estruturais de
responsabilidades múltiplas, sem reimplementar FOUND-0002, FOUND-0009 ou
FOUND-0010 e sem alterar workflows de CI.

## Arquivos autorizados

### FOUND-0004@A0.1

| Categoria | Operação | Caminho | Owner | Estado | Declara runtime? |
|---|---|---|---|---|---|
| `DELIVERY` | `MODIFY_EXISTING` | `/03-architecture/MODULARITY_AND_CI_GATES.md` | PLATFORM | `EXISTS` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0004.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0004.md` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0004.md` | QA | `EXISTS` | DOCUMENT_ONLY |
| `DELIVERY` | `MODIFY_EXISTING` | `/package.json` | PLATFORM | `EXISTS` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/eslint.config.mjs` | PLATFORM | `EXISTS` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/pnpm-lock.yaml` | PLATFORM | `EXISTS` | NO |
| `DELIVERY` | `MODIFY_EXISTING` | `/Makefile` | PLATFORM | `EXISTS` | NO |
| `DELIVERY` | `CREATE_NEW` | `/06-quality/MODULARITY_THRESHOLDS.yaml` | Tech Lead | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_NEW` | `/tools/architecture/check_modularity.py` | PLATFORM | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE_NEW` | `/tools/architecture/tests/test_check_modularity.py` | QA | `PLANNED_NOT_CREATED` | NO |
| `EVIDENCE` | `CREATE_NEW` | `/10-audit/evidence/FOUND-0004/A0.1/review.json` | QA | `PLANNED_NOT_CREATED` | NO |
| `PHASE_F_ADMIN` | `GENERATED_UPDATE` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `GENERATED_UPDATE` | `/10-audit/PHASE_F_DEPENDENCY_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `GENERATED_UPDATE` | `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv` | QA | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `GENERATED_UPDATE` | `/10-audit/PHASE_F_FILE_COLLISION_REGISTER.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `GENERATED_UPDATE` | `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `GENERATED_UPDATE` | `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv` | PLATFORM | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | QA/Platform | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | QA/Platform | `EXISTS` | DOCUMENT_ONLY |

## Condicional

Somente se tecnicamente indispensável, com justificativa no diff:

| Operação | Caminho | Decisão nesta implementação |
|---|---|---|
| `CONDITIONAL_MODIFY` | `/tsconfig.base.json` | `NO_CHANGE` — compiler atual cobre o alvo TypeScript materializado |
| `CONDITIONAL_MODIFY` | `/tools/toolchain/doctor.py` | `NO_CHANGE` — o entrypoint valida presença/versão/config e o doctor não deve executar full scan |

## Semântica de dependência e serialização

A dependência normativa permanece exclusivamente `FOUND-0004 → FOUND-0001`.
A projeção da Phase F registra também `FOUND-0004 → FOUND-0008` com tipo
`PHASE_F_DERIVED_EXECUTION`, somente para ordem de execução, proveniência,
reutilização da toolchain e serialização dos arquivos centrais compartilhados.
Essa aresta não é dependência normativa, requisito novo, `blockedBy`/`blocking`
ou dependência nativa do GitHub. Matrizes não listadas acima não são afetadas.
As duas projeções JSON são regeneradas exclusivamente pelos validators
canônicos; edição manual é proibida.

## No change

- `/pyproject.toml`;
- `/uv.lock`;
- `/.github/workflows/*`.

## Fora do plano

- refatoração de `check_dependencies.py` e testes FOUND-0002;
- refatoração ampla de `doctor.py`;
- `MODULARITY_STANDARD.md`;
- código de produto, API, frontend, banco, Geo, IA, Docker, deploy ou
  observabilidade.

## Colisão e serialização

`Makefile`, `package.json`, `eslint.config.mjs` e `pnpm-lock.yaml` são
serializados após FOUND-0008 pela aresta derivada. As matrizes são
administrativas. O preflight confirmou ausência de writer/PR concorrente
nesses paths; o PR Dependabot aberto altera somente workflow fora do file plan.

## Rollback

Antes do merge, reverter somente commits da branch
`foundation/FOUND-0004-module-conventions`. Depois do merge, criar branch
dedicada e PR revisada com `git revert` do squash SHA; regenerar apenas linhas
FOUND-0004 das projeções e preservar a evidência histórica.
