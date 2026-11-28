<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0043@A0.4

Definir métricas, thresholds, evidências e overrides.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0040@A0.3` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.4<-A0.2,A0.3`

## Paths autorizados

- `MODIFY_EXISTING` · Processing · `/08-delivery/issues/FOUND-0043.md`, `/08-delivery/file-plans/FOUND-0043.md`, `/platform/contracts-kernel/contracts-manifest.json`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`, `/10-audit/occurrence_dependencies.py`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0043.md`, `/05-contracts/QUALITY_GATE.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0043/A0.4/review.json`
- `MODIFY_EXISTING` · QA/Contract Owner · `/05-contracts/schemas/quality-gate.schema.json`
- `CREATE_OR_MODIFY` · Processing · `/contexts/processing/tests/test_quality_gate.py`, `/contexts/processing/domain/quality_gate.py`, `/05-contracts/found_0043_materializar_quality_gate_contract.json`
- `CREATE_OR_MODIFY` · Processing Contract Owner · `/contexts/processing/contracts-public/found_0043_materializar_quality_gate_contract.json`, `/contexts/processing/contracts-public/examples/valid/found-0043.json`, `/contexts/processing/contracts-public/examples/invalid/found-0043.json`

## Verificação

- `AC-FOUND-0043-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0043-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0043-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0043-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0043-GATE-05` · revisão independente concluída;
- `AC-FOUND-0043-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`, `pytest -m geo`, `pytest -m ai_conformance`

[Spec](../issues/FOUND-0043.md) · [File plan](../file-plans/FOUND-0043.md) · [Test plan](../test-plans/FOUND-0043.md)
