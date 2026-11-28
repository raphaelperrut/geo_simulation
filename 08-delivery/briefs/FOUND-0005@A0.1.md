<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0005@A0.1

Criar apenas abstrações mínimas, sem inventar regra de produto.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0001@A0.1` (`ISSUE_CLOSURE`), `FOUND-0003@A0.1` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.1<-ENTRY`

## Paths autorizados

- `CREATE` · PLATFORM · `/contexts/__init__.py`, `/tools/scaffolding/generate_context_skeleton.py`
- `CREATE` · Identity · `/contexts/identity/__init__.py`, `/contexts/identity/domain/__init__.py`, `/contexts/identity/application/__init__.py`
- `CREATE` · Projects · `/contexts/projects/__init__.py`, `/contexts/projects/domain/__init__.py`, `/contexts/projects/application/__init__.py`
- `CREATE` · Catalog · `/contexts/catalog/__init__.py`, `/contexts/catalog/domain/__init__.py`, `/contexts/catalog/application/__init__.py`
- `CREATE` · Raster · `/contexts/raster/__init__.py`, `/contexts/raster/domain/__init__.py`, `/contexts/raster/application/__init__.py`
- `CREATE` · Editing · `/contexts/editing/__init__.py`, `/contexts/editing/domain/__init__.py`, `/contexts/editing/application/__init__.py`
- `CREATE` · Segmentation · `/contexts/segmentation/__init__.py`, `/contexts/segmentation/domain/__init__.py`, `/contexts/segmentation/application/__init__.py`
- `CREATE` · AI · `/contexts/ai/__init__.py`, `/contexts/ai/domain/__init__.py`, `/contexts/ai/application/__init__.py`
- `CREATE` · Storage · `/contexts/storage/__init__.py`, `/contexts/storage/domain/__init__.py`, `/contexts/storage/application/__init__.py`
- `CREATE` · Processing · `/contexts/processing/__init__.py`, `/contexts/processing/domain/__init__.py`, `/contexts/processing/application/__init__.py`
- `CREATE` · Analysis · `/contexts/analysis/__init__.py`, `/contexts/analysis/domain/__init__.py`, `/contexts/analysis/application/__init__.py`
- `CREATE` · QA · `/tools/scaffolding/tests/test_generate_context_skeleton.py`, `/10-audit/evidence/FOUND-0005/A0.1/review.json`
- `MODIFY_EXISTING` · Architect · `/contexts/README.md`
- `MODIFY_EXISTING` · PLATFORM · `/08-delivery/issues/FOUND-0005.md`, `/08-delivery/file-plans/FOUND-0005.md`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0005.md`, `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`

## Verificação

- `AC-FOUND-0005-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0005-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0005-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0005-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0005-GATE-05` · revisão independente concluída;
- `AC-FOUND-0005-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `.venv/Scripts/python.exe -B -m unittest tools.scaffolding.tests.test_generate_context_skeleton`, `.venv/Scripts/python.exe -B -m unittest tools.architecture.tests.test_check_dependencies`, `.venv/Scripts/python.exe -B tools/architecture/check_dependencies.py`, `.venv/Scripts/python.exe -B tools/scaffolding/generate_context_skeleton.py --check`, `corepack pnpm@11.15.0 run lint`, `corepack pnpm@11.15.0 run format-check`, `corepack pnpm@11.15.0 run typecheck`, `corepack pnpm@11.15.0 run modularity`, `corepack pnpm@11.15.0 run doctor`, `.venv/Scripts/python.exe -B 10-audit/validate_phase_f.py`, `.venv/Scripts/python.exe -B 10-audit/validate_final_readiness.py --update`, `.venv/Scripts/python.exe -B -m unittest discover -s 10-audit/tests -p "test_*.py"`, `git diff --check`, `make test`

[Spec](../issues/FOUND-0005.md) · [File plan](../file-plans/FOUND-0005.md) · [Test plan](../test-plans/FOUND-0005.md)
