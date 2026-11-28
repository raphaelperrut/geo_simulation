<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0045@A0.4

Especificar logs, metrics, environment e artefatos redigidos.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0020@A0.2` (`ISSUE_CLOSURE`), `FOUND-0044@A0.4` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.4<-A0.2,A0.3`

## Paths autorizados

- `MODIFY_EXISTING` · Processing · `/08-delivery/issues/FOUND-0045.md`, `/08-delivery/file-plans/FOUND-0045.md`, `/platform/contracts-kernel/contracts-manifest.json`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/PHASE_F_FILE_COLLISION_REGISTER.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`, `/10-audit/occurrence_dependencies.py`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0045.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0045/A0.4/review.json`
- `CREATE_OR_MODIFY` · API Contract Owner · `/contexts/processing/contracts-public/found_0045_definir_pacote_de_diagnostico_por_job_persistence.json`, `/contexts/processing/contracts-public/examples/valid/found-0045.json`, `/contexts/processing/contracts-public/examples/invalid/found-0045.json`
- `CREATE_OR_MODIFY` · Processing · `/contexts/processing/domain/diagnostic_bundle.py`, `/contexts/processing/tests/test_diagnostic_bundle.py`, `/05-contracts/found_0045_definir_pacote_de_diagnostico_por_job_persistence.json`

## Verificação

- `AC-FOUND-0045-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0045-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0045-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0045-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0045-GATE-05` · revisão independente concluída;
- `AC-FOUND-0045-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`, `pytest -m contract_api`, `pytest -m integration_database`, `pytest -m geo`, `pytest -m ai_conformance`

[Spec](../issues/FOUND-0045.md) · [File plan](../file-plans/FOUND-0045.md) · [Test plan](../test-plans/FOUND-0045.md)
