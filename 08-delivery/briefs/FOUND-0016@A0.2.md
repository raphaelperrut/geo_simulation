<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0016@A0.2

Especificar policy checks e matriz papel×escopo×capacidade.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0015@A0.2` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.2<-A0.1`

## Paths autorizados

- `MODIFY_EXISTING` · Identity · `/08-delivery/issues/FOUND-0016.md`, `/08-delivery/file-plans/FOUND-0016.md`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0016.md`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/platform/contracts-kernel/contracts-manifest.json`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`, `/manifest.json`, `/10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv`, `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv`, `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv`, `/10-audit/PHASE_F_DEPENDENCY_MATRIX.csv`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`, `/10-audit/phase-a-validation.json`, `/10-audit/phase-b-validation.json`, `/10-audit/phase-c-validation.json`, `/10-audit/phase-d-validation.json`, `/10-audit/phase-e-validation.json`, `/10-audit/phase-g-validation.json`, `/10-audit/occurrence_dependencies.py`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0016/A0.2/review.json`, `/10-audit/evidence/FOUND-0016/gates/AC-FOUND-0016-GATE-01.json`, `/10-audit/evidence/FOUND-0016/gates/AC-FOUND-0016-GATE-02.json`, `/10-audit/evidence/FOUND-0016/gates/AC-FOUND-0016-GATE-03.json`, `/10-audit/evidence/FOUND-0016/gates/AC-FOUND-0016-GATE-04.json`, `/10-audit/evidence/FOUND-0016/gates/AC-FOUND-0016-GATE-05.json`, `/10-audit/evidence/FOUND-0016/gates/AC-FOUND-0016-GATE-06.json`
- `CREATE_OR_MODIFY` · API Contract Owner · `/contexts/identity/contracts-public/found_0016_definir_autorizacao_contextual_server_side.json`
- `CREATE_OR_MODIFY` · Identity · `/contexts/identity/domain/authorization.py`, `/contexts/identity/tests/test_authorization.py`, `/contexts/identity/contracts-public/schemas/authorization-public.schema.json`, `/contexts/identity/contracts-public/examples/valid/authorization-public.json`, `/contexts/identity/contracts-public/examples/invalid/authorization-public.json`, `/05-contracts/found_0016_definir_autorizacao_contextual_server_side.json`, `/05-contracts/schemas/authorization-public.schema.json`, `/05-contracts/examples/valid/authorization-public.json`, `/05-contracts/examples/invalid/authorization-public.json`

## Verificação

- `AC-FOUND-0016-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0016-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0016-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0016-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0016-GATE-05` · revisão independente concluída;
- `AC-FOUND-0016-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `.venv/bin/python -m pytest -q -rfE --continue-on-collection-errors`, `uv run --no-sync --python 3.12.10 --no-python-downloads --no-managed-python ruff check contexts/identity/domain/authorization.py contexts/identity/tests/test_authorization.py`, `ruff format --check`, `mypy --strict contexts/identity/domain/authorization.py`, `make test`

[Spec](../issues/FOUND-0016.md) · [File plan](../file-plans/FOUND-0016.md) · [Test plan](../test-plans/FOUND-0016.md)
