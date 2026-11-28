<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0037@A0.3

Criar interface normalizada sem tipos específicos de modelo.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0006@A0.1` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.3<-A0.1`

## Paths autorizados

- `MODIFY_EXISTING` · AI · `/08-delivery/issues/FOUND-0037.md`, `/08-delivery/file-plans/FOUND-0037.md`, `/05-contracts/AI_BACKEND.md`, `/platform/contracts-kernel/contracts-manifest.json`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`, `/10-audit/occurrence_dependencies.py`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`, `/10-audit/phase-e-validation.json`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0037.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0037/A0.3/review.json`
- `CREATE_OR_MODIFY` · AI Contract Owner · `/contexts/ai/contracts-public/found_0037_materializar_ai_backend_contract.json`, `/contexts/ai/contracts-public/examples/valid/found-0037.json`, `/contexts/ai/contracts-public/examples/invalid/found-0037.json`
- `MODIFY_EXISTING` · AI Contract Owner · `/contexts/ai/contracts-public/AI_BACKEND.md`
- `CREATE_NEW` · AI Contract Owner · `/contexts/ai/contracts-public/PLANNER_RESULT.md`, `/contexts/ai/contracts-public/schemas/planner-result.schema.json`, `/contexts/ai/contracts-public/examples/valid/planner-result.json`, `/contexts/ai/contracts-public/examples/invalid/planner-result.json`
- `CREATE_OR_MODIFY` · AI · `/contexts/ai/domain/ai_backend.py`, `/contexts/ai/adapters/ai_backend.py`, `/contexts/ai/tests/test_ai_backend.py`, `/05-contracts/found_0037_materializar_ai_backend_contract.json`

## Verificação

- `AC-FOUND-0037-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0037-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0037-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0037-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0037-GATE-05` · revisão independente concluída;
- `AC-FOUND-0037-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`, `pytest -m ai_conformance`

[Spec](../issues/FOUND-0037.md) · [File plan](../file-plans/FOUND-0037.md) · [Test plan](../test-plans/FOUND-0037.md)
