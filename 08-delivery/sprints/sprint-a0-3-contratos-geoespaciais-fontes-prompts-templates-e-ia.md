# Sprint A0.3 — Contratos geoespaciais, fontes, prompts, templates e IA

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Etapa:** A0 — Fundação arquitetural
- **Status:** `NOT_STARTED`
- **Origem:** Fase A consolidada em 2026-07-15
- **Issues:** 14
- **Entrada:** A0.2 com gate PASS.

## Resultado esperado

Converter a arquitetura aprovada em contratos executáveis e testáveis para o núcleo geo/IA.

## Issues

| Issue | Título |
|---|---|
| [FOUND-0029](../issues/FOUND-0029.md) | Materializar Geospatial Reference Contract |
| [FOUND-0030](../issues/FOUND-0030.md) | Definir primitives tela–mapa–raster–pixel |
| [FOUND-0031](../issues/FOUND-0031.md) | Definir pipeline de validação COG |
| [FOUND-0032](../issues/FOUND-0032.md) | Materializar Provider Policy Contract |
| [FOUND-0033](../issues/FOUND-0033.md) | Materializar Remote Source Gateway Contract |
| [FOUND-0034](../issues/FOUND-0034.md) | Materializar Prompt Bundle Contract |
| [FOUND-0035](../issues/FOUND-0035.md) | Materializar Edit Case Registry Contract |
| [FOUND-0036](../issues/FOUND-0036.md) | Materializar Template Lifecycle Contract |
| [FOUND-0037](../issues/FOUND-0037.md) | Materializar AI Backend Contract |
| [FOUND-0038](../issues/FOUND-0038.md) | Materializar Capability Registry |
| [FOUND-0039](../issues/FOUND-0039.md) | Materializar Routing Contract |
| [FOUND-0040](../issues/FOUND-0040.md) | Materializar Execution Plan Contract |
| [FOUND-0041](../issues/FOUND-0041.md) | Materializar Model Manifest Contract |
| [FOUND-0042](../issues/FOUND-0042.md) | Executar review independente dos contratos geo/IA |


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `AI`
- **Bounded Contexts envolvidos:** `AI`, `Catalog`, `Raster`
- **Escopo:** `MIXED`
- **Issues cross-context:** FOUND-0029;FOUND-0030;FOUND-0031;FOUND-0032;FOUND-0033;FOUND-0034;FOUND-0035;FOUND-0036;FOUND-0037;FOUND-0038;FOUND-0039;FOUND-0040;FOUND-0041;FOUND-0042

| Partição | Issues |
|---|---:|
| AI | 6 |
| Catalog | 4 |
| PLATFORM | 1 |
| Raster | 3 |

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

`/contexts/ai`, `/contexts/catalog`, `/contexts/raster`, `/platform`, `/apps`, `/infra`.

> O sprint deve materializar apenas skeletons, contracts, migrations e gates pertencentes aos owners indicados; nenhum pacote global de domínio/aplicação é permitido.

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-a0-3-contratos-geoespaciais-fontes-prompts-templates-e-ia.md`](../../10-audit/phase-f-reviews/sprint-a0-3-contratos-geoespaciais-fontes-prompts-templates-e-ia.md)
- **Ocorrências revisadas:** `14`.
- **Critérios canônicos do sprint:** `6`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
