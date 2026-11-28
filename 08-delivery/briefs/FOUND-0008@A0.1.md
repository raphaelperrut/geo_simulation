<!-- Gerado por make audit-sync. Edite as fontes canônicas. -->

# FOUND-0008@A0.1

Fixar ferramentas e comandos reprodutíveis para Python e TypeScript.

Papel `IMPLEMENTATION_OWNER` · closure_authority=`YES` · Status `NOT_STARTED`

Dependências diretas · `FOUND-0001@A0.1` (`ISSUE_CLOSURE`)
Gate de sprint · `A0.1<-ENTRY`

## Paths autorizados

- `MODIFY_EXISTING` · PLATFORM · `/08-delivery/issues/FOUND-0008.md`, `/08-delivery/file-plans/FOUND-0008.md`, `/10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`, `/10-audit/PHASE_F_FILE_COLLISION_REGISTER.csv`
- `MODIFY_EXISTING` · QA · `/08-delivery/test-plans/FOUND-0008.md`
- `GENERATE_EVIDENCE` · QA · `/10-audit/evidence/FOUND-0008/A0.1/review.json`
- `CREATE_OR_MODIFY` · Platform · `/package.json`, `/pnpm-workspace.yaml`, `/pyproject.toml`, `/Makefile`, `/.python-version`, `/uv.lock`, `/tools/toolchain/doctor.py`
- `CREATE_OR_MODIFY` · Frontend · `/eslint.config.mjs`, `/prettier.config.mjs`, `/tsconfig.base.json`
- `CREATE_OR_MODIFY` · Platform/Frontend · `/.node-version`, `/pnpm-lock.yaml`
- `CREATE_OR_MODIFY` · QA/Platform · `/tools/toolchain/fixtures/valid.py`
- `CREATE_OR_MODIFY` · QA/Frontend · `/tools/toolchain/fixtures/valid.ts`
- `MODIFY_EXISTING` · QA/Platform · `/10-audit/tests/test_final_readiness_cli.py`, `/10-audit/tests/test_phase_f_shared_path_validation.py`, `/10-audit/phase-f-validation.json`, `/10-audit/final-readiness-validation.json`
- `MODIFY_EXISTING` · Platform · `/.gitattributes`

## Verificação

- `AC-FOUND-0008-GATE-01` · não inventa requisito de produto ainda não aprovado na Fase B;
- `AC-FOUND-0008-GATE-02` · respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis;
- `AC-FOUND-0008-GATE-03` · não cria dependência circular, função redundante ou módulo genérico sem owner;
- `AC-FOUND-0008-GATE-04` · lint/typecheck/test/doctor aplicáveis passam;
- `AC-FOUND-0008-GATE-05` · revisão independente concluída;
- `AC-FOUND-0008-GATE-06` · evidências anexadas ao handoff.

Comandos do plano · `corepack pnpm@11.15.0 run lint`, `make lint`, `corepack pnpm@11.15.0 run format-check`, `make format-check`, `corepack pnpm@11.15.0 run typecheck`, `make typecheck`, `corepack pnpm@11.15.0 run doctor`, `make doctor`, `corepack pnpm@11.15.0 --config.verify-deps-before-run=false run setup`, `make setup`, `make test`

[Spec](../issues/FOUND-0008.md) · [File plan](../file-plans/FOUND-0008.md) · [Test plan](../test-plans/FOUND-0008.md)
