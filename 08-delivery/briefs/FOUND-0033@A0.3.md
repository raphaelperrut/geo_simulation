<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0033@A0.3

Separar view/read/cache/capture/process/export e adapters.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0032@A0.3` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.3<-A0.1`

## Paths autorizados

- `MODIFY_EXISTING` · Catalog · `/08-delivery/issues/FOUND-0033.md`, `/08-delivery/file-plans/FOUND-0033.md`, `/platform/contracts-kernel/contracts-manifest.json`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`, `/10-audit/occurrence_dependencies.py`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`, `/10-audit/phase-e-validation.json`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0033.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0033/A0.3/review.json`
- `CREATE_OR_MODIFY` · Geospatial Contract Owner · `/contexts/catalog/contracts-public/found_0033_materializar_remote_source_gateway_contract.json`, `/contexts/catalog/contracts-public/examples/valid/found-0033.json`, `/contexts/catalog/contracts-public/examples/invalid/found-0033.json`
- `CREATE_OR_MODIFY` · Catalog · `/contexts/catalog/domain/remote_source.py`, `/contexts/catalog/adapters/remote_source.py`, `/contexts/catalog/tests/test_remote_source.py`, `/05-contracts/found_0033_materializar_remote_source_gateway_contract.json`

## Verificação

- `AC-FOUND-0033-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0033-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0033-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0033-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0033-GATE-05` · revisão independente concluída;
- `AC-FOUND-0033-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`, `pytest -m contract_api`, `pytest -m geo`

[Spec](../issues/FOUND-0033.md) · [File plan](../file-plans/FOUND-0033.md) · [Test plan](../test-plans/FOUND-0033.md)
