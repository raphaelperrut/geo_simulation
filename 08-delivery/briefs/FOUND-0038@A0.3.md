<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0038@A0.3

Definir capacidades estáveis, limites e maturidade.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0037@A0.3` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.3<-A0.1`

## Paths autorizados

- `MODIFY_EXISTING` · AI · `/08-delivery/issues/FOUND-0038.md`, `/08-delivery/file-plans/FOUND-0038.md`, `/05-contracts/CAPABILITY_REGISTRY.md`, `/platform/contracts-kernel/contracts-manifest.json`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`, `/10-audit/occurrence_dependencies.py`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`, `/10-audit/phase-e-validation.json`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0038.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0038/A0.3/review.json`
- `CREATE_OR_MODIFY` · AI · `/contexts/ai/contracts-public/found_0038_materializar_capability_registry_persistence.json`, `/contexts/ai/domain/capability_registry.py`, `/contexts/ai/adapters/capability_registry.py`, `/contexts/ai/tests/test_capability_registry.py`, `/05-contracts/found_0038_materializar_capability_registry.json`, `/05-contracts/found_0038_materializar_capability_registry_persistence.json`
- `CREATE_OR_MODIFY` · AI Contract Owner · `/contexts/ai/contracts-public/found_0038_materializar_capability_registry.json`, `/contexts/ai/contracts-public/examples/valid/found-0038.json`, `/contexts/ai/contracts-public/examples/invalid/found-0038.json`
- `MODIFY_EXISTING` · AI Contract Owner · `/contexts/ai/contracts-public/CAPABILITY_REGISTRY.md`, `/contexts/ai/contracts-public/schemas/capability-registry.schema.json`, `/contexts/ai/contracts-public/examples/valid/capability-registry.json`

## Verificação

- `AC-FOUND-0038-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0038-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0038-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0038-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0038-GATE-05` · revisão independente concluída;
- `AC-FOUND-0038-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`, `pytest -m integration_database`, `pytest -m ai_conformance`

[Spec](../issues/FOUND-0038.md) · [File plan](../file-plans/FOUND-0038.md) · [Test plan](../test-plans/FOUND-0038.md)
