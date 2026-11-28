<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0025@A0.2

Padronizar keys tenant-scoped, metadata e integridade.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0023@A0.2` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.2<-A0.1`

## Paths autorizados

- `MODIFY_EXISTING` · Storage · `/08-delivery/issues/FOUND-0025.md`, `/08-delivery/file-plans/FOUND-0025.md`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`, `/10-audit/occurrence_dependencies.py`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`, `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv`, `/10-audit/PHASE_F_DEPENDENCY_MATRIX.csv`, `/10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv`, `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0025.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0025/A0.2/review.json`
- `CREATE_OR_MODIFY` · Storage · `/contexts/storage/adapters/s3_adapter.py`, `/contexts/storage/application/ports.py`
- `CREATE_OR_MODIFY` · Storage/Security · `/contexts/storage/domain/object_key_policy.py`
- `CREATE_OR_MODIFY` · QA/Storage · `/contexts/storage/tests/test_s3_adapter.py`

## Verificação

- `AC-FOUND-0025-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0025-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0025-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0025-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0025-GATE-05` · revisão independente concluída;
- `AC-FOUND-0025-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`

[Spec](../issues/FOUND-0025.md) · [File plan](../file-plans/FOUND-0025.md) · [Test plan](../test-plans/FOUND-0025.md)
