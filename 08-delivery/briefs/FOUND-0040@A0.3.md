<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0040@A0.3

Definir DAG, recursos, políticas, backends e outputs.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0019@A0.2` (`ISSUE_CLOSURE`), `FOUND-0034@A0.3` (`ISSUE_CLOSURE`), `FOUND-0039@A0.3` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.3<-A0.1`

## Paths autorizados

- `MODIFY_EXISTING` · AI · `/08-delivery/issues/FOUND-0040.md`, `/08-delivery/file-plans/FOUND-0040.md`, `/platform/contracts-kernel/contracts-manifest.json`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`, `/10-audit/occurrence_dependencies.py`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0040.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0040/A0.3/review.json`
- `CREATE_OR_MODIFY` · AI Contract Owner · `/contexts/ai/contracts-public/found_0040_materializar_execution_plan_contract.json`, `/contexts/ai/contracts-public/examples/valid/found-0040.json`, `/contexts/ai/contracts-public/examples/invalid/found-0040.json`
- `MODIFY_EXISTING` · Processing Contract Owner · `/contexts/processing/contracts-public/EXECUTION_PLAN.md`
- `CREATE_OR_MODIFY` · AI · `/contexts/ai/domain/execution_plan.py`, `/contexts/ai/adapters/execution_plan.py`, `/contexts/ai/tests/test_execution_plan.py`, `/05-contracts/found_0040_materializar_execution_plan_contract.json`

## Verificação

- `AC-FOUND-0040-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0040-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0040-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0040-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0040-GATE-05` · revisão independente concluída;
- `AC-FOUND-0040-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`, `pytest -m integration_database`, `pytest -m ai_conformance`

[Spec](../issues/FOUND-0040.md) · [File plan](../file-plans/FOUND-0040.md) · [Test plan](../test-plans/FOUND-0040.md)
