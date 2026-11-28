<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0013@A0.1

Garantir que agentes leiam ADRs, contratos e sprint fundacional corretos.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0001@A0.1` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.1<-ENTRY`

## Paths autorizados

- `MODIFY_EXISTING` · PLATFORM · `/08-delivery/issues/FOUND-0013.md`, `/08-delivery/file-plans/FOUND-0013.md`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0013.md`, `/10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv`
- `MODIFY_EXISTING` · QA/Platform · `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0013/A0.1/review.json`
- `MODIFY_EXISTING` · Tech Lead · `/AGENTS.md`
- `MODIFY_EXISTING` · Architect · `/01-orchestration/context-packs/domain-contexts.md`

## Verificação

- `AC-FOUND-0013-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0013-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0013-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0013-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0013-GATE-05` · revisão independente concluída;
- `AC-FOUND-0013-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `corepack pnpm@11.15.0 run format-check`, `corepack pnpm@11.15.0 run lint`, `corepack pnpm@11.15.0 run typecheck`, `corepack pnpm@11.15.0 run doctor`, `.venv/Scripts/python.exe -m unittest discover -s 10-audit/tests -p test_*.py -v`, `.venv/Scripts/python.exe 10-audit/sync_contract_registry.py --check`, `.venv/Scripts/python.exe 10-audit/validate_phase_f.py`, `.venv/Scripts/python.exe 10-audit/validate_final_readiness.py --update`, `.venv/Scripts/python.exe 10-audit/validate_final_readiness.py --check`

[Spec](../issues/FOUND-0013.md) · [File plan](../file-plans/FOUND-0013.md) · [Test plan](../test-plans/FOUND-0013.md)
