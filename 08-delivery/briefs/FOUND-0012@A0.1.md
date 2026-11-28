<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0012@A0.1

Exigir evidências, comandos, riscos e retorno em toda entrega.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · Nenhuma
Gate de sprint · `A0.1<-ENTRY`

## Paths autorizados

- `MODIFY_EXISTING` · PLATFORM · `/08-delivery/issues/FOUND-0012.md`, `/08-delivery/file-plans/FOUND-0012.md`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0012.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0012/A0.1/review.json`
- `MODIFY_EXISTING` · Tech Lead · `/07-templates/HANDOFF.md`
- `CREATE_OR_MODIFY` · SRE/QA · `/07-templates/ROLLBACK.md`

## Verificação

- `AC-FOUND-0012-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0012-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0012-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0012-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0012-GATE-05` · revisão independente concluída;
- `AC-FOUND-0012-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make doctor`, `make test`

[Spec](../issues/FOUND-0012.md) · [File plan](../file-plans/FOUND-0012.md) · [Test plan](../test-plans/FOUND-0012.md)
