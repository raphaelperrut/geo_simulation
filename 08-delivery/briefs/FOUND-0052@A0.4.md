<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0052@A0.4

Documentar consumo por API/OGC/artefatos sem acesso privilegiado.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0051@A0.4` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.4<-A0.2,A0.3`

## Paths autorizados

- `MODIFY_EXISTING` · PLATFORM · `/08-delivery/issues/FOUND-0052.md`, `/08-delivery/file-plans/FOUND-0052.md`, `/platform/contracts-kernel/contracts-public/API.md`, `/05-contracts/API.md`, `/platform/contracts-kernel/contracts-manifest.json`, `/Makefile`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0052.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0052/A0.4/review.json`
- `CREATE_OR_MODIFY` · API Contract Owner · `/platform/contracts-kernel/contracts-public/GIS-CLIENT-BOUNDARY.md`
- `CREATE_OR_MODIFY` · PLATFORM · `/platform/contracts-kernel/tests/test_gis_client_boundary.py`, `/05-contracts/GIS-CLIENT-BOUNDARY.md`

## Verificação

- `AC-FOUND-0052-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0052-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0052-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0052-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0052-GATE-05` · revisão independente concluída;
- `AC-FOUND-0052-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`, `make doctor`, `pytest -m contract_api`

[Spec](../issues/FOUND-0052.md) · [File plan](../file-plans/FOUND-0052.md) · [Test plan](../test-plans/FOUND-0052.md)
