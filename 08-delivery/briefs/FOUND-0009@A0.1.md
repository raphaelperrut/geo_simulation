<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0009@A0.1

Separar unit, contract, integration e E2E com marcadores claros.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0001@A0.1` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.1<-ENTRY`

## Paths autorizados

- `MODIFY_EXISTING` · PLATFORM · `/08-delivery/issues/FOUND-0009.md`, `/08-delivery/file-plans/FOUND-0009.md`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0009.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0009/A0.1/review.json`
- `CREATE_OR_MODIFY` · QA · `/pytest.ini`, `/tests/README.md`
- `CREATE_OR_MODIFY` · QA/Frontend · `/playwright.config.ts`

## Verificação

- `AC-FOUND-0009-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0009-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0009-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0009-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0009-GATE-05` · revisão independente concluída;
- `AC-FOUND-0009-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`, `pytest -m unit`, `pytest -m contract_api`, `pytest -m integration_database`, `pytest -m geo`, `pytest -m ai_conformance`, `pytest -m e2e`

[Spec](../issues/FOUND-0009.md) · [File plan](../file-plans/FOUND-0009.md) · [Test plan](../test-plans/FOUND-0009.md)
