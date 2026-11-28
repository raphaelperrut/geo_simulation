<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0015@A0.2

Projetar tenant, organization, membership e project scopes desde a primeira migration.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0007@A0.1` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.2<-A0.1`

## Paths autorizados

- `MODIFY_EXISTING` · Identity · `/08-delivery/issues/FOUND-0015.md`, `/08-delivery/file-plans/FOUND-0015.md`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`, `/10-audit/occurrence_dependencies.py`, `/10-audit/phase-b-validation.json`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0015.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0015/A0.2/review.json`
- `CREATE_OR_MODIFY` · Identity · `/contexts/identity/contracts-public/found_0015_definir_schema_base_multi_tenant_persistence.json`, `/contexts/identity/domain/tenancy.py`, `/contexts/identity/tests/test_tenancy.py`, `/migrations/identity/202611160039_identity_tenancy.sql`, `/contexts/identity/contracts-public/examples/valid/found-0015.json`, `/contexts/identity/contracts-public/examples/invalid/found-0015.json`, `/platform/contracts-kernel/contracts-manifest.json`, `/05-contracts/found_0015_definir_schema_base_multi_tenant_persistence.json`

## Verificação

- `AC-FOUND-0015-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0015-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0015-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0015-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0015-GATE-05` · revisão independente concluída;
- `AC-FOUND-0015-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`, `pytest -m integration_database`

[Spec](../issues/FOUND-0015.md) · [File plan](../file-plans/FOUND-0015.md) · [Test plan](../test-plans/FOUND-0015.md)
