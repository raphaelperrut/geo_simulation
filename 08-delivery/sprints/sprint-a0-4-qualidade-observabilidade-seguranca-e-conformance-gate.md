# Sprint A0.4 — Qualidade, observabilidade, segurança e conformance gate

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Etapa:** A0 — Fundação arquitetural
- **Status:** `NOT_STARTED`
- **Origem:** Fase A consolidada em 2026-07-15
- **Issues:** 14
- **Entrada:** A0.3 com gate PASS.

## Resultado esperado

Completar quality gates, diagnósticos, segurança, DR, rastreabilidade e liberar ou bloquear o Sprint 0.1.

## Issues

| Issue | Título |
|---|---|
| [FOUND-0043](../issues/FOUND-0043.md) | Materializar Quality Gate Contract |
| [FOUND-0044](../issues/FOUND-0044.md) | Definir taxonomia de erros |
| [FOUND-0045](../issues/FOUND-0045.md) | Definir pacote de diagnóstico por job |
| [FOUND-0046](../issues/FOUND-0046.md) | Definir convenções de logs estruturados |
| [FOUND-0047](../issues/FOUND-0047.md) | Definir métricas e traces ponta a ponta |
| [FOUND-0048](../issues/FOUND-0048.md) | Definir baseline de segurança e segredos |
| [FOUND-0049](../issues/FOUND-0049.md) | Definir supply-chain gates e SBOM |
| [FOUND-0050](../issues/FOUND-0050.md) | Definir backup, restore e consistência |
| [FOUND-0051](../issues/FOUND-0051.md) | Definir API-first e geração de clientes |
| [FOUND-0052](../issues/FOUND-0052.md) | Definir fronteira do cliente GIS opcional |
| [FOUND-0053](../issues/FOUND-0053.md) | Criar matriz ADR–contrato–sprint–issue |
| [FOUND-0054](../issues/FOUND-0054.md) | Criar doctor documental da arquitetura |
| [FOUND-0055](../issues/FOUND-0055.md) | Executar Architecture Conformance Review |
| [FOUND-0056](../issues/FOUND-0056.md) | Emitir gate A0 Ready for Implementation Planning |


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Processing`
- **Bounded Contexts envolvidos:** `Processing`, `Storage`
- **Escopo:** `MIXED`
- **Issues cross-context:** FOUND-0043;FOUND-0044;FOUND-0045;FOUND-0046;FOUND-0047;FOUND-0050;FOUND-0051;FOUND-0052;FOUND-0053;FOUND-0054;FOUND-0055;FOUND-0056

| Partição | Issues |
|---|---:|
| PLATFORM | 8 |
| Processing | 5 |
| Storage | 1 |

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

Sem `PASS`, o sprint seguinte permanece bloqueado. Mesmo com A0.4 `PASS`, o Sprint 0.1 só inicia após `REQUIREMENTS_REVIEW: COMPLETE` e autorização do Owner.

## Entregáveis e destinos normativos — Fase C

`/contexts/processing`, `/contexts/storage`, `/platform`, `/apps`, `/infra`.

> O sprint deve materializar apenas skeletons, contracts, migrations e gates pertencentes aos owners indicados; nenhum pacote global de domínio/aplicação é permitido.

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-a0-4-qualidade-observabilidade-seguranca-e-conformance-gate.md`](../../10-audit/phase-f-reviews/sprint-a0-4-qualidade-observabilidade-seguranca-e-conformance-gate.md)
- **Ocorrências revisadas:** `14`.
- **Critérios canônicos do sprint:** `6`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->

<!-- PHASE_G_V2_GATE_START -->
## Emenda normativa — Fase G CTO Review revalidada v2

- A conclusão desta issue/sprint não autoriza automaticamente piloto ou produção.
- O `A0_EXIT` apenas permite ao Owner decidir o início do Sprint 0.1.
- `PILOT_LAUNCH` exige Sprint 1.12 e work packages mínimos em `PHASE_G_WORK_PACKAGES.csv` com evidência válida.
- `PRODUCTION` exige Sprint 3.5, todos os gates aplicáveis `PASS` e aprovação executiva.
- Evidência `NOT_EXECUTED`, `FAIL` ou `EXPIRED` mantém o gate bloqueado.
<!-- PHASE_G_V2_GATE_END -->
