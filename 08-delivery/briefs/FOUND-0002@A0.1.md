<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0002@A0.1

Adicionar checks de ciclos, imports proibidos e boundaries no CI.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0001@A0.1` (`ISSUE_CLOSURE`), `FOUND-0008@A0.1` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.1<-ENTRY`

## Paths autorizados

- `MODIFY_EXISTING` · PLATFORM · `/08-delivery/issues/FOUND-0002.md`, `/08-delivery/file-plans/FOUND-0002.md`, `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv`, `/10-audit/PHASE_F_DEPENDENCY_MATRIX.csv`, `/10-audit/PHASE_F_FILE_COLLISION_REGISTER.csv`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0002.md`, `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0002/A0.1/review.json`
- `CREATE_OR_MODIFY` · Platform · `/tools/architecture/check_dependencies.py`
- `CREATE_OR_MODIFY` · QA/Platform · `/tools/architecture/tests/test_check_dependencies.py`
- `CREATE_OR_MODIFY` · DevOps/QA · `/.github/workflows/architecture-boundaries.yml`
- `MODIFY_EXISTING` · Platform · `/pyproject.toml`, `/uv.lock`, `/tools/toolchain/doctor.py`
- `MODIFY_EXISTING` · QA/Platform · `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`

## Verificação

- `AC-FOUND-0002-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0002-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0002-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0002-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0002-GATE-05` · revisão independente concluída;
- `AC-FOUND-0002-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `.venv/Scripts/python.exe -m unittest discover -s tools/architecture/tests -p "test_*.py"`, `.venv/Scripts/python.exe tools/architecture/check_dependencies.py --root .`, `corepack pnpm@11.15.0 run lint`, `corepack pnpm@11.15.0 run format-check`, `corepack pnpm@11.15.0 run typecheck`, `.venv/Scripts/python.exe tools/toolchain/doctor.py`, `.venv/Scripts/python.exe 10-audit/validate_phase_f.py`, `.venv/Scripts/python.exe 10-audit/final_readiness.py --update/--check`, `make test`

[Spec](../issues/FOUND-0002.md) · [File plan](../file-plans/FOUND-0002.md) · [Test plan](../test-plans/FOUND-0002.md)
