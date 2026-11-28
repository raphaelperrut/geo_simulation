# FOUND-0061 — Estado factual, de-para de sprints e arquivamento de material superado

- **Issue GitHub:** [#385](https://github.com/raphaelperrut/geo_simulation/issues/385)
- **Escopo:** PLATFORM, corretiva excepcional com uma ocorrência e `closure_authority=YES`.
- **Sprint, milestone e Project:** N/A, conforme autorização do Owner de 2026-11-27. A ocorrência fica fora das contagens canônicas das Fases B e F.
- **Status de implementação:** `IMPLEMENTED_PENDING_CI` · tarefa vmpipe baab837cc6dd · `HUMAN_INDEPENDENT_REVIEW=WAIVED_BY_OWNER_SOLO_DEV` · `OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`.

## Dependência

[#384 (FOUND-0060)](https://github.com/raphaelperrut/geo_simulation/issues/384) foi encerrada pela [PR #389](https://github.com/raphaelperrut/geo_simulation/pull/389), com CI verde em main segundo o Owner. A integração está na baseline local em `c1b4167`.

## Critérios de aceite

- O audit-sync deriva o status da matriz de ocorrências das specs. Uma divergência faz `--check` retornar código diferente de zero em teste negativo.
- O audit-sync gera o estado factual por sprint e ocorrência. O índice apresenta o de-para entre sprint do repo, milestone legado e macro-sprint do Project.
- O material superado está arquivado com links válidos. Os arquivos exigidos por validadores podem permanecer no local de origem, com a justificativa registrada.
- `make test` e CI verdes. A publicação registra os checks pendentes.

Contratos, schemas e migrations são N/A para o escopo documental da issue.

Consulte o [file plan](../../file-plans/exceptional/FOUND-0061.md), o [test plan](../../test-plans/exceptional/FOUND-0061.md) e a [evidência](../../../10-audit/evidence/FOUND-0061/sem-sprint/review.json).
