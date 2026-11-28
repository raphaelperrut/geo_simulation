<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0044@A0.4

Criar códigos estáveis, retryability e safe messages.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0006@A0.1` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.4<-A0.2,A0.3`

## Paths autorizados

- `MODIFY_EXISTING` · Processing · `/08-delivery/issues/FOUND-0044.md`, `/08-delivery/file-plans/FOUND-0044.md`, `/platform/contracts-kernel/contracts-manifest.json`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`, `/10-audit/occurrence_dependencies.py`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0044.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0044/A0.4/review.json`
- `CREATE_OR_MODIFY` · API Contract Owner · `/contexts/processing/contracts-public/found_0044_definir_taxonomia_de_erros_persistence.json`, `/contexts/processing/contracts-public/examples/valid/found-0044.json`, `/contexts/processing/contracts-public/examples/invalid/found-0044.json`
- `CREATE_OR_MODIFY` · Processing · `/contexts/processing/domain/error_taxonomy.py`, `/contexts/processing/tests/test_error_taxonomy.py`, `/05-contracts/found_0044_definir_taxonomia_de_erros_persistence.json`

## Verificação

- `AC-FOUND-0044-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0044-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0044-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0044-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0044-GATE-05` · revisão independente concluída;
- `AC-FOUND-0044-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`, `pytest -m contract_api`

[Spec](../issues/FOUND-0044.md) · [File plan](../file-plans/FOUND-0044.md) · [Test plan](../test-plans/FOUND-0044.md)
