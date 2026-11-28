<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0041@A0.3

Definir hash, licença, runtime, hardware, limites e aprovação.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0037@A0.3` (`ISSUE_CLOSURE`), `FOUND-0038@A0.3` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.3<-A0.1`

## Paths autorizados

- `MODIFY_EXISTING` · AI · `/08-delivery/issues/FOUND-0041.md`, `/08-delivery/file-plans/FOUND-0041.md`, `/platform/contracts-kernel/contracts-manifest.json`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`, `/10-audit/occurrence_dependencies.py`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0041.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0041/A0.3/review.json`
- `CREATE_OR_MODIFY` · AI Contract Owner · `/contexts/ai/contracts-public/found_0041_materializar_model_manifest_contract.json`, `/contexts/ai/contracts-public/examples/valid/found-0041.json`, `/contexts/ai/contracts-public/examples/invalid/found-0041.json`
- `MODIFY_EXISTING` · AI Contract Owner · `/contexts/ai/contracts-public/MODEL_MANIFEST.md`, `/contexts/ai/contracts-public/schemas/model-manifest.schema.json`, `/contexts/ai/contracts-public/examples/valid/model-manifest.json`
- `CREATE_OR_MODIFY` · AI · `/contexts/ai/domain/model_manifest.py`, `/contexts/ai/adapters/model_manifest.py`, `/contexts/ai/tests/test_model_manifest.py`, `/05-contracts/found_0041_materializar_model_manifest_contract.json`

## Verificação

- `AC-FOUND-0041-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0041-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0041-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0041-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0041-GATE-05` · revisão independente concluída;
- `AC-FOUND-0041-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`, `pytest -m integration_database`, `pytest -m ai_conformance`

[Spec](../issues/FOUND-0041.md) · [File plan](../file-plans/FOUND-0041.md) · [Test plan](../test-plans/FOUND-0041.md)
