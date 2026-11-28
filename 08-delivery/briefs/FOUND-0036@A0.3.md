<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0036@A0.3

Definir estados, aprovação, compilação e depreciação.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0035@A0.3` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.3<-A0.1`

## Paths autorizados

- `MODIFY_EXISTING` · Catalog · `/08-delivery/issues/FOUND-0036.md`, `/08-delivery/file-plans/FOUND-0036.md`, `/platform/contracts-kernel/contracts-manifest.json`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`, `/10-audit/occurrence_dependencies.py`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`, `/10-audit/phase-e-validation.json`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0036.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0036/A0.3/review.json`
- `CREATE_OR_MODIFY` · Catalog · `/contexts/catalog/contracts-public/found_0036_materializar_template_lifecycle_contract_persistence.json`, `/contexts/catalog/domain/template_lifecycle.py`, `/contexts/catalog/adapters/template_lifecycle.py`, `/contexts/catalog/tests/test_template_lifecycle.py`, `/contexts/catalog/contracts-public/examples/valid/found-0036.json`, `/contexts/catalog/contracts-public/examples/invalid/found-0036.json`, `/05-contracts/found_0036_materializar_template_lifecycle_contract_persistence.json`

## Verificação

- `AC-FOUND-0036-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0036-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0036-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0036-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0036-GATE-05` · revisão independente concluída;
- `AC-FOUND-0036-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`, `pytest -m ai_conformance`

[Spec](../issues/FOUND-0036.md) · [File plan](../file-plans/FOUND-0036.md) · [Test plan](../test-plans/FOUND-0036.md)
