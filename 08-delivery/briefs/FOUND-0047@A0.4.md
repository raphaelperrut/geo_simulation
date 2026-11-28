<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0047@A0.4

Propagar IDs de workflow/operação/job/tentativa e tenant.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0046@A0.4` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.4<-A0.2,A0.3`

## Paths autorizados

- `MODIFY_EXISTING` · Processing · `/08-delivery/issues/FOUND-0047.md`, `/08-delivery/file-plans/FOUND-0047.md`, `/10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv`, `/10-audit/PHASE_F_DEPENDENCY_MATRIX.csv`, `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv`, `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/PHASE_F_FILE_COLLISION_REGISTER.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`, `/10-audit/occurrence_dependencies.py`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`, `/10-audit/tests/test_phase_f_shared_path_validation.py`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0047.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0047/A0.4/review.json`
- `CREATE_OR_MODIFY` · Processing · `/contexts/processing/domain/tracing.py`, `/contexts/processing/domain/metrics.py`, `/contexts/processing/tests/test_tracing_metrics.py`

## Verificação

- `AC-FOUND-0047-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0047-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0047-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0047-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0047-GATE-05` · revisão independente concluída;
- `AC-FOUND-0047-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make doctor`, `make test`, `pytest -m contract_api`, `pytest -m integration_database`, `pytest -m geo`, `pytest -m ai_conformance`, `pnpm test`, `pnpm e2e`

[Spec](../issues/FOUND-0047.md) · [File plan](../file-plans/FOUND-0047.md) · [Test plan](../test-plans/FOUND-0047.md)
