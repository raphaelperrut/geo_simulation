<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0007@A0.1

Materializar uma política machine-readable e executável de ownership de migrations por Bounded Context, com um DAG global, single-writer, expand/backfill/contract e gates de segurança/PostGIS. Esta ocorrência não materializa o runtime Alembic, migrations funcionais ou qualquer objeto de banco.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0003@A0.1` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.1<-ENTRY`

## Paths autorizados

- `MODIFY_EXISTING` · PLATFORM · `/08-delivery/issues/FOUND-0007.md`, `/08-delivery/file-plans/FOUND-0007.md`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0007.md`, `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`
- `CREATE` · PLATFORM · `/platform/architecture/policies/migration-ownership.json`, `/platform/architecture/policies/migration-ownership.schema.json`, `/tools/architecture/check_migration_ownership.py`
- `CREATE` · QA · `/tools/architecture/tests/test_check_migration_ownership.py`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0007/A0.1/review.json`

## Verificação

- `AC-FOUND-0007-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0007-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0007-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0007-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0007-GATE-05` · revisão independente concluída;
- `AC-FOUND-0007-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `python tools/architecture/check_migration_ownership.py --root .`, `python -m unittest discover -s tools/architecture/tests -p "test_check_migration_ownership.py" -v`, `python -m unittest discover -s tools/architecture/tests -p "test_*.py" -v`, `corepack pnpm@11.15.0 run modularity`, `python 10-audit/validate_phase_f.py`, `python 10-audit/validate_final_readiness.py --update`, `python 10-audit/validate_final_readiness.py --check`, `git diff --check`

[Spec](../issues/FOUND-0007.md) · [File plan](../file-plans/FOUND-0007.md) · [Test plan](../test-plans/FOUND-0007.md)
