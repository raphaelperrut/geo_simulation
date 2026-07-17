# Sprint A0.1 — Fundação modular, boundaries e governança de código

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Etapa:** A0 — Fundação arquitetural
- **Status:** `NOT_STARTED`
- **Origem:** Fase A consolidada em 2026-07-15
- **Issues:** 14
- **Entrada:** Fase B `COMPLETE / APPROVED`; este é o primeiro sprint liberado.

## Resultado esperado

Materializar o monorepo, a direção de dependências, os bounded contexts, ownership e controles anti-monólito.

## Issues

| Issue | Título |
|---|---|
| [FOUND-0001](../issues/FOUND-0001.md) | Materializar o layout normativo do monorepo |
| [FOUND-0002](../issues/FOUND-0002.md) | Configurar regras automáticas de dependência |
| [FOUND-0003](../issues/FOUND-0003.md) | Materializar bounded contexts e owners |
| [FOUND-0004](../issues/FOUND-0004.md) | Definir convenções de módulos e limite de tamanho |
| [FOUND-0005](../issues/FOUND-0005.md) | Gerar skeleton de domain e application |
| [FOUND-0006](../issues/FOUND-0006.md) | Centralizar contratos compartilhados |
| [FOUND-0007](../issues/FOUND-0007.md) | Definir ownership de migrations |
| [FOUND-0008](../issues/FOUND-0008.md) | Configurar lint, typecheck e formatting unificados |
| [FOUND-0009](../issues/FOUND-0009.md) | Configurar testes por camada e package |
| [FOUND-0010](../issues/FOUND-0010.md) | Criar harness mínimo de arquitetura |
| [FOUND-0011](../issues/FOUND-0011.md) | Definir política de branches, worktrees e ownership |
| [FOUND-0012](../issues/FOUND-0012.md) | Criar templates de handoff e rollback fundacional |
| [FOUND-0013](../issues/FOUND-0013.md) | Atualizar AGENTS e context packs para A0 |
| [FOUND-0014](../issues/FOUND-0014.md) | Executar review independente da fundação modular |


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `PLATFORM` — não é Bounded Context
- **Bounded Contexts envolvidos:** Nenhum; sprint transversal de plataforma
- **Escopo:** `PLATFORM`
- **Issues cross-context:** FOUND-0001;FOUND-0002;FOUND-0003;FOUND-0004;FOUND-0005;FOUND-0006;FOUND-0007;FOUND-0008;FOUND-0009;FOUND-0010;FOUND-0011;FOUND-0012;FOUND-0013;FOUND-0014

| Partição | Issues |
|---|---:|
| PLATFORM | 14 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] todas as issues possuem evidência e revisão independente;
- [ ] nenhuma decisão de requisito foi presumida;
- [ ] contratos/ADRs/matriz estão coerentes;
- [ ] checks automáticos aplicáveis passam;
- [ ] rollback e pendências estão documentados;
- [ ] gate de saída foi emitido explicitamente.

## Regra de saída

Sem `PASS`, A0.2 e A0.3 permanecem bloqueados. Mesmo com A0.4 `PASS`, o Sprint 0.1 só inicia após autorização explícita do Owner.

## Entregáveis e destinos normativos — Fase C

`/platform`, `/apps`, `/infra`.

> O sprint deve materializar apenas skeletons, contracts, migrations e gates pertencentes aos owners indicados; nenhum pacote global de domínio/aplicação é permitido.

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-a0-1-fundacao-modular-boundaries-e-governanca-de-codigo.md`](../../10-audit/phase-f-reviews/sprint-a0-1-fundacao-modular-boundaries-e-governanca-de-codigo.md)
- **Ocorrências revisadas:** `14`.
- **Critérios canônicos do sprint:** `6`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
