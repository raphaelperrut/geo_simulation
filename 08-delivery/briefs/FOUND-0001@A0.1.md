<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0001@A0.1

Criar diretórios, manifests e ownership sem implementar funcionalidades de produto.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · Nenhuma
Gate de sprint · `A0.1<-ENTRY`

## Paths autorizados

- `MODIFY_EXISTING` · PLATFORM · `/08-delivery/issues/FOUND-0001.md`, `/08-delivery/file-plans/FOUND-0001.md`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0001.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0001/A0.1/review.json`
- `CREATE_OR_MODIFY` · Platform · `/pyproject.toml`, `/package.json`, `/pnpm-workspace.yaml`, `/Makefile`, `/CODEOWNERS`, `/turbo.json`, `/.gitignore`, `/.editorconfig`

## Verificação

- `AC-FOUND-0001-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0001-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0001-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0001-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0001-GATE-05` · revisão independente concluída;
- `AC-FOUND-0001-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `make lint`, `make typecheck`, `make test`

[Spec](../issues/FOUND-0001.md) · [File plan](../file-plans/FOUND-0001.md) · [Test plan](../test-plans/FOUND-0001.md)
