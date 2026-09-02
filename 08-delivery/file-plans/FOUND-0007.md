# Plano de arquivos — FOUND-0007

- **Issue:** Definir ownership de migrations
- **Ocorrência:** `FOUND-0007@A0.1`
- **Owner primário:** `PLATFORM` — escopo transversal, não Bounded Context
- **Modo:** `IMPLEMENTATION / SINGLE_OWNER / SINGLE_WRITER`
- **Status:** `IMPLEMENTATION_AUTHORIZED`
- **Autorização:** decisão explícita do Owner humano em 2026-08-02, após ciência de que a projeção anterior continha somente cinco paths.
- **Regra:** somente os 12 paths `WRITABLE` podem mudar. Os cinco paths `INSPECT_ONLY` são autoridades de preflight e devem permanecer fora do diff.

## Escopo da ocorrência

| Sprint | Papel | Pode encerrar a issue? | Escopo |
|---|---|---:|---|
| A0.1 | `IMPLEMENTATION_OWNER` | YES, somente após integração revisada | Política executável de ownership de migrations e seu checker, sem runtime Alembic, banco ou revisions. |

## Paths graváveis

| Categoria | Operação | Caminho | Owner | Edição | Estado inicial | Declara runtime? |
|---|---|---|---|---|---|---|
| `DELIVERY` | `CREATE` | `/platform/architecture/policies/migration-ownership.json` | PLATFORM | `HAND_EDITED` | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/platform/architecture/policies/migration-ownership.schema.json` | PLATFORM | `HAND_EDITED` | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/tools/architecture/check_migration_ownership.py` | PLATFORM | `HAND_EDITED` | `PLANNED_NOT_CREATED` | NO |
| `DELIVERY` | `CREATE` | `/tools/architecture/tests/test_check_migration_ownership.py` | QA | `HAND_EDITED` | `PLANNED_NOT_CREATED` | NO |
| `EVIDENCE` | `GENERATE_EVIDENCE` | `/10-audit/evidence/FOUND-0007/A0.1/review.json` | QA | `MIXED` | `PLANNED_NOT_CREATED` | NO |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/issues/FOUND-0007.md` | PLATFORM | `HAND_EDITED` | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/file-plans/FOUND-0007.md` | PLATFORM | `HAND_EDITED` | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/08-delivery/test-plans/FOUND-0007.md` | QA | `HAND_EDITED` | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv` | PLATFORM | `HAND_EDITED` | `EXISTS` | DOCUMENT_ONLY |
| `PHASE_F_ADMIN` | `MODIFY_EXISTING` | `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv` | QA | `HAND_EDITED` | `EXISTS` | DOCUMENT_ONLY |
| `AUDIT_PROJECTION` | `MODIFY_EXISTING` | `/10-audit/phase-f-validation.json` | QA | `VALIDATOR_GENERATED` | `EXISTS` | NO |
| `AUDIT_PROJECTION` | `MODIFY_EXISTING` | `/10-audit/final-readiness-validation.json` | QA | `VALIDATOR_GENERATED` | `EXISTS` | NO |

Os dois paths `VALIDATOR_GENERATED` só podem ser escritos pelos validadores canônicos. O evidence bundle é `MIXED`: estrutura e estados são registrados manualmente; hashes e resultados refletem apenas comandos realmente executados.

## Paths avaliados sem autorização de escrita

| Decisão | Caminho | Justificativa |
|---|---|---|
| `NO_CHANGE / INSPECT_ONLY` | `/.github/workflows/architecture-boundaries.yml` | O workflow existente já executa o discovery `test_*.py`; o novo teste entra no gate sem mudança de CI. |
| `NO_CHANGE / INSPECT_ONLY` | `/10-audit/PHASE_F_DEPENDENCY_MATRIX.csv` | A única dependência normativa permanece `FOUND-0003`; FOUND-0002 é referência informativa, não dependência. |
| `NO_CHANGE / INSPECT_ONLY` | `/10-audit/PHASE_F_FILE_COLLISION_REGISTER.csv` | Não há colisão FOUND-0007 factual; não inventar registro. |
| `NO_CHANGE / INSPECT_ONLY` | `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv` | A ocorrência, papel e escopo existentes permanecem válidos. |
| `NO_CHANGE / INSPECT_ONLY` | `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv` | A projeção agregada existente permanece válida nesta implementação. |

## Exclusões normativas

- Alembic/SQLAlchemy/psycopg, manifests e lockfiles;
- `alembic.ini`, `env.py`, revisions e migrations funcionais;
- execução de migration ou provisionamento PostgreSQL/PostGIS;
- schemas, tabelas, roles, grants, RLS e objetos reais de banco;
- workflows, dependency matrix e collision register;
- qualquer path não listado como `WRITABLE` acima.

Mudança fora do conjunto gravável exige nova decisão do Owner, reconciliação do file plan e preflight antes da escrita. Merge não está autorizado nesta sessão.
