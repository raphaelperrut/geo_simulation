<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0003@A0.1

Mapear módulos, tabelas, eventos e responsáveis por contexto.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0001@A0.1` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.1<-ENTRY`

## Paths autorizados

- `MODIFY_EXISTING` · PLATFORM · `/08-delivery/issues/FOUND-0003.md`, `/08-delivery/file-plans/FOUND-0003.md`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0003.md`, `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv`
- `MODIFY_EXISTING` · QA/Platform · `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0003/A0.1/review.json`
- `MODIFY_EXISTING` · Architect · `/03-architecture/MONOREPO_LAYOUT.md`, `/03-architecture/ddd/CONTEXT_OWNERSHIP_MATRIX.csv`, `/03-architecture/ddd/CONTEXT_DATA_OWNERSHIP.md`

## Verificação

- `AC-FOUND-0003-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0003-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0003-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0003-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0003-GATE-05` · revisão independente concluída;
- `AC-FOUND-0003-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`

[Spec](../issues/FOUND-0003.md) · [File plan](../file-plans/FOUND-0003.md) · [Test plan](../test-plans/FOUND-0003.md)
