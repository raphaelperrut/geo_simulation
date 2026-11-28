<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0032@A0.3

Codificar capacidades, decisões, attestations e snapshots.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0016@A0.2` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.3<-A0.1`

## Paths autorizados

- `MODIFY_EXISTING` · Catalog · `/08-delivery/issues/FOUND-0032.md`, `/08-delivery/file-plans/FOUND-0032.md`, `/platform/contracts-kernel/contracts-manifest.json`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`, `/10-audit/occurrence_dependencies.py`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`, `/10-audit/phase-e-validation.json`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0032.md`, `/05-contracts/examples/valid/provider-policy.json`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0032/A0.3/review.json`
- `CREATE_OR_MODIFY` · Geospatial Contract Owner · `/contexts/catalog/contracts-public/found_0032_materializar_provider_policy_contract.json`, `/contexts/catalog/contracts-public/examples/valid/found-0032.json`, `/contexts/catalog/contracts-public/examples/invalid/found-0032.json`
- `CREATE_OR_MODIFY` · Catalog · `/contexts/catalog/domain/provider_policy.py`, `/contexts/catalog/adapters/provider_policy.py`, `/contexts/catalog/tests/test_provider_policy.py`, `/05-contracts/found_0032_materializar_provider_policy_contract.json`
- `MODIFY_EXISTING` · Security/Legal · `/05-contracts/PROVIDER_POLICY.md`
- `MODIFY_EXISTING` · Contract Owner · `/05-contracts/schemas/provider-policy.schema.json`

## Verificação

- `AC-FOUND-0032-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0032-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0032-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0032-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0032-GATE-05` · revisão independente concluída;
- `AC-FOUND-0032-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`, `pytest -m geo`

[Spec](../issues/FOUND-0032.md) · [File plan](../file-plans/FOUND-0032.md) · [Test plan](../test-plans/FOUND-0032.md)
