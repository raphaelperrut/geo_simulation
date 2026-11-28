<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0048@A0.4

Especificar secret management, mínimos privilégios e hardening.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0001@A0.1` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.4<-A0.2,A0.3`

## Paths autorizados

- `MODIFY_EXISTING` · PLATFORM · `/08-delivery/issues/FOUND-0048.md`, `/08-delivery/file-plans/FOUND-0048.md`, `/Makefile`, `/10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv`, `/10-audit/PHASE_F_DEPENDENCY_MATRIX.csv`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/PHASE_F_ISSUE_REVIEW_MATRIX.csv`, `/10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`, `/10-audit/occurrence_dependencies.py`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0048.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0048/A0.4/review.json`
- `CREATE_OR_MODIFY` · Security · `/platform/security/baseline.yaml`, `/platform/security/check_secrets.py`
- `MODIFY_EXISTING` · Security · `/platform/security/README.md`
- `CREATE_OR_MODIFY` · QA · `/platform/security/tests/test_check_secrets.py`

## Verificação

- `AC-FOUND-0048-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0048-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0048-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0048-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0048-GATE-05` · revisão independente concluída;
- `AC-FOUND-0048-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make doctor`, `make test`, `unittest discover`, `.venv/bin/python -m pytest -q platform/security/tests`, `make security-baseline`

[Spec](../issues/FOUND-0048.md) · [File plan](../file-plans/FOUND-0048.md) · [Test plan](../test-plans/FOUND-0048.md)
