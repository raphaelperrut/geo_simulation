# FOUND-0060 — Ficha compacta por ocorrência para leitura dos agentes

- **Issue GitHub:** [#384](https://github.com/raphaelperrut/geo_simulation/issues/384)
- **Escopo:** PLATFORM, corretiva excepcional com uma ocorrência e `closure_authority=YES`.
- **Sprint, milestone e Project:** N/A por autorização do Owner de 2026-11-27, ajustada em 2026-11-28. As matrizes de sprint cobrem 230 issues e 245 ocorrências.
- **Status de implementação:** `IMPLEMENTED_PENDING_CI` · tarefa vmpipe 9f08ed029c03 · `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV` · `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`.

## Objetivo

Reduzir a releitura repetitiva da spec, do file plan e do test plan com uma ficha derivada de até 300 palavras para cada ocorrência planejada.

## Dependência

[#383 (FOUND-0059)](https://github.com/raphaelperrut/geo_simulation/issues/383) foi encerrada via [PR #388](https://github.com/raphaelperrut/geo_simulation/pull/388), com CI verde em main segundo o registro do Owner. O baseline local contém a integração em `e1ae17584a30192733f962361725c9d0d65acbf5`.

## Aceite

- `make audit-sync` gera uma ficha por ocorrência da matriz, com objetivo literal, papel, autoridade de fechamento, status, dependências diretas, gate de sprint, paths com operação e owner, critérios, comandos e links para as fontes.
- `validate_architecture_docs.py --check` falha com fichas ausentes ou divergentes. A geração é idempotente em UTF-8/LF e a verificação é somente leitura.
- A seção MANDATORY de `AGENTS.md` direciona a leitura inicial para a ficha derivada e mantém a precedência issue > file plan > test plan.
- `make test` e CI verdes. O pipeline registra a evidência final dos checks pendentes.

Consulte o [file plan](../../file-plans/exceptional/FOUND-0060.md), o [test plan](../../test-plans/exceptional/FOUND-0060.md) e a [evidência local](../../../10-audit/evidence/FOUND-0060/sem-sprint/review.json).
