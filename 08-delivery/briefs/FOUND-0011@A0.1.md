<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0011@A0.1

Evitar sobreposição de arquivos centrais entre agentes.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `DONE`

Dependências diretas · `FOUND-0001@A0.1` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.1<-ENTRY`

## Paths autorizados

- `MODIFY_EXISTING` · PLATFORM · `/08-delivery/issues/FOUND-0011.md`, `/08-delivery/file-plans/FOUND-0011.md`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0011.md`
- `CREATE` · QA · `/10-audit/evidence/FOUND-0011/A0.1/review.json`
- `MODIFY_EXISTING` · Platform · `/CODEOWNERS`
- `CREATE` · Tech Lead · `/00-governance/BRANCH_AND_WORKTREE_POLICY.md`

## Verificação

- `AC-FOUND-0011-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0011-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0011-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0011-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0011-GATE-05` · revisão independente concluída;
- `AC-FOUND-0011-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `corepack pnpm@11.15.0 run format-check`, `corepack pnpm@11.15.0 run lint`, `corepack pnpm@11.15.0 run typecheck`, `corepack pnpm@11.15.0 run doctor`

[Spec](../issues/FOUND-0011.md) · [File plan](../file-plans/FOUND-0011.md) · [Test plan](../test-plans/FOUND-0011.md)
