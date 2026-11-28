<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0051@A0.4

Fixar versionamento, OpenAPI e compatibilidade de clientes.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0006@A0.1` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.4<-A0.2,A0.3`

## Paths autorizados

- `MODIFY_EXISTING` · PLATFORM · `/08-delivery/issues/FOUND-0051.md`, `/08-delivery/file-plans/FOUND-0051.md`, `/platform/contracts-kernel/contracts-public/API.md`, `/05-contracts/API.md`, `/platform/contracts-kernel/contracts-manifest.json`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0051.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0051/A0.4/review.json`
- `CREATE_OR_MODIFY` · API Contract Owner · `/platform/contracts-kernel/contracts-public/found_0051_definir_api_first_e_geracao_de_clientes.openapi.json`
- `CREATE_OR_MODIFY` · PLATFORM · `/platform/contracts-kernel/tests/test_api_first_openapi.py`, `/05-contracts/found_0051_definir_api_first_e_geracao_de_clientes.openapi.json`, `/platform/architecture/api-first-client-generation.md`

## Verificação

- `AC-FOUND-0051-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0051-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0051-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0051-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0051-GATE-05` · revisão independente concluída;
- `AC-FOUND-0051-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`, `pytest -m contract_api`, `make doctor`, `pnpm test`, `pnpm e2e`

[Spec](../issues/FOUND-0051.md) · [File plan](../file-plans/FOUND-0051.md) · [Test plan](../test-plans/FOUND-0051.md)
