<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0004@A0.1

Bloquear arquivos gigantes, módulos genéricos e responsabilidades múltiplas.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0001@A0.1` (`ISSUE_CLOSURE`), `FOUND-0008@A0.1` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.1<-ENTRY`

## Paths autorizados

- `MODIFY_EXISTING` · PLATFORM · `/03-architecture/MODULARITY_AND_CI_GATES.md`, `/08-delivery/issues/FOUND-0004.md`, `/08-delivery/file-plans/FOUND-0004.md`, `/package.json`, `/eslint.config.mjs`, `/pnpm-lock.yaml`, `/Makefile`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0004.md`
- `CREATE_NEW` · QA · `/10-audit/evidence/FOUND-0004/A0.1/review.json`, `/tools/architecture/tests/test_check_modularity.py`
- `CREATE_NEW` · Tech Lead · `/06-quality/MODULARITY_THRESHOLDS.yaml`
- `CREATE_NEW` · PLATFORM · `/tools/architecture/check_modularity.py`
- `GENERATED_UPDATE` · PLATFORM · `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/PHASE_F_FILE_COLLISION_REGISTER.csv`, `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv`, `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv`, `/10-audit/PHASE_F_DEPENDENCY_MATRIX.csv`
- `GENERATED_UPDATE` · QA · `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv`
- `MODIFY_EXISTING` · QA/Platform · `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`

## Verificação

- `AC-FOUND-0004-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0004-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0004-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0004-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0004-GATE-05` · revisão independente concluída;
- `AC-FOUND-0004-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `.venv/Scripts/python.exe -m unittest tools.architecture.tests.test_check_modularity`, `make modularity`, `corepack pnpm@11.15.0 run modularity`, `.venv/Scripts/python.exe tools/architecture/check_dependencies.py`, `make lint`, `make format-check`, `make typecheck`, `make doctor`, `.venv/Scripts/python.exe 10-audit/validate_phase_f.py`, `.venv/Scripts/python.exe 10-audit/validate_final_readiness.py`

[Spec](../issues/FOUND-0004.md) · [File plan](../file-plans/FOUND-0004.md) · [Test plan](../test-plans/FOUND-0004.md)
