<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0042@A0.3

Emitir gate PASS/FAIL antes do A0.4.

Papel `VALIDATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0029@A0.3` (`ISSUE_CLOSURE`), `FOUND-0033@A0.3` (`ISSUE_CLOSURE`), `FOUND-0036@A0.3` (`ISSUE_CLOSURE`), `FOUND-0040@A0.3` (`ISSUE_CLOSURE`), `FOUND-0041@A0.3` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.3<-A0.1`

## Paths autorizados

- `MODIFY_EXISTING` · PLATFORM · `/08-delivery/issues/FOUND-0042.md`, `/08-delivery/file-plans/FOUND-0042.md`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`, `/10-audit/occurrence_dependencies.py`, `/10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0042.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0042/A0.3/review.json`
- `CREATE_OR_MODIFY` · QA · `/10-audit/reviews/A0.3_GEO_AI_CONTRACTS_REVIEW.md`

## Verificação

- `AC-FOUND-0042-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0042-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0042-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0042-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0042-GATE-05` · revisão independente concluída;
- `AC-FOUND-0042-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`, `pytest -m geo`, `pytest -m ai_conformance`

[Spec](../issues/FOUND-0042.md) · [File plan](../file-plans/FOUND-0042.md) · [Test plan](../test-plans/FOUND-0042.md)
