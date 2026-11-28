<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0021@A0.2

Normalizar keys, dedup window, replay e efeitos externos.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0019@A0.2` (`ISSUE_CLOSURE`), `FOUND-0020@A0.2` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.2<-A0.1`

## Paths autorizados

- `MODIFY_EXISTING` · Processing · `/08-delivery/issues/FOUND-0021.md`, `/08-delivery/file-plans/FOUND-0021.md`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`, `/10-audit/occurrence_dependencies.py`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0021.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0021/A0.2/review.json`
- `CREATE_OR_MODIFY` · Processing · `/contexts/processing/contracts-public/found_0021_definir_idempotencia_e_fingerprints_persistence.json`, `/contexts/processing/domain/idempotency.py`, `/contexts/processing/tests/test_idempotency.py`, `/contexts/processing/contracts-public/examples/valid/found-0021.json`, `/contexts/processing/contracts-public/examples/invalid/found-0021.json`, `/platform/contracts-kernel/contracts-manifest.json`, `/05-contracts/found_0021_definir_idempotencia_e_fingerprints_persistence.json`

## Verificação

- `AC-FOUND-0021-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0021-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0021-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0021-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0021-GATE-05` · revisão independente concluída;
- `AC-FOUND-0021-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`, `pytest -m contract_api`, `pytest -m integration_database`

[Spec](../issues/FOUND-0021.md) · [File plan](../file-plans/FOUND-0021.md) · [Test plan](../test-plans/FOUND-0021.md)
