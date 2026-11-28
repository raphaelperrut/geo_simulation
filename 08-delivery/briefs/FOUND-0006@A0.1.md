<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0006@A0.1

Definir boundaries contratuais executáveis, manifesto central, registro de
source/owner/versão/projeção e sincronização determinística entre fontes
producer-owned e a projeção documental, sem implementar OpenAPI, clientes,
geradores, SDKs, endpoints ou publicação de package.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0001@A0.1` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.1<-ENTRY`

## Paths autorizados

- `MODIFY_EXISTING` · PLATFORM · `/08-delivery/issues/FOUND-0006.md`, `/08-delivery/file-plans/FOUND-0006.md`, `/platform/contracts-kernel/README.md`, `/10-audit/sync_contract_registry.py`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0006.md`, `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0006/A0.1/review.json`
- `CREATE` · PLATFORM · `/platform/contracts-kernel/contracts-manifest.json`
- `CREATE` · QA · `/10-audit/tests/test_sync_contract_registry.py`
- `MODIFY_EXISTING` · QA/Platform · `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`

## Verificação

- `AC-FOUND-0006-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0006-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0006-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0006-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0006-GATE-05` · revisão independente concluída;
- `AC-FOUND-0006-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `python 10-audit/sync_contract_registry.py --check`, `python -m unittest discover -s 10-audit/tests -p "test_*.py" -v`, `python -m unittest discover -s tools/architecture/tests -p "test_*.py" -v`, `python tools/architecture/check_dependencies.py --root .`, `corepack pnpm@11.15.0 run lint`, `corepack pnpm@11.15.0 run format-check`, `corepack pnpm@11.15.0 run typecheck`, `corepack pnpm@11.15.0 run modularity`, `corepack pnpm@11.15.0 run doctor`, `python 10-audit/validate_phase_f.py`, `python 10-audit/validate_final_readiness.py --check`, `git diff --check`, `git diff --name-only <BASE_SHA>...HEAD`, `git status --short --branch --untracked-files=all`, `uv run --no-sync`, `uv run --no-sync --python 3.12.10 --no-python-downloads --no-managed-python ruff check 10-audit/sync_contract_registry.py 10-audit/tests/test_sync_contract_registry.py`, `uv run --no-sync --python 3.12.10 --no-python-downloads --no-managed-python ruff format --check 10-audit/sync_contract_registry.py 10-audit/tests/test_sync_contract_registry.py`, `uv run --no-sync --python 3.12.10 --no-python-downloads --no-managed-python mypy --strict 10-audit/sync_contract_registry.py 10-audit/tests/test_sync_contract_registry.py`, `pnpm lint`, `pnpm format-check`, `pnpm typecheck`

[Spec](../issues/FOUND-0006.md) · [File plan](../file-plans/FOUND-0006.md) · [Test plan](../test-plans/FOUND-0006.md)
