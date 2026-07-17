# Sprint A0.2 — Tenancy, persistência, execução e artefatos

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Etapa:** A0 — Fundação arquitetural
- **Status:** `NOT_STARTED`
- **Origem:** Fase A consolidada em 2026-07-15
- **Issues:** 14
- **Entrada:** A0.1 com gate PASS.

## Resultado esperado

Estabelecer isolamento multi-tenant, UoW/outbox, modelo de execução e Artifact Contract antes de endpoints e workers.

## Issues

| Issue | Título |
|---|---|
| [FOUND-0015](../issues/FOUND-0015.md) | Definir schema base multi-tenant |
| [FOUND-0016](../issues/FOUND-0016.md) | Definir autorização contextual server-side |
| [FOUND-0017](../issues/FOUND-0017.md) | Criar abstração de Unit of Work |
| [FOUND-0018](../issues/FOUND-0018.md) | Definir Transactional Outbox |
| [FOUND-0019](../issues/FOUND-0019.md) | Modelar WorkflowRun e Operation |
| [FOUND-0020](../issues/FOUND-0020.md) | Modelar Job e TaskAttempt |
| [FOUND-0021](../issues/FOUND-0021.md) | Definir idempotência e fingerprints |
| [FOUND-0022](../issues/FOUND-0022.md) | Definir máquina de estados e cancelamento |
| [FOUND-0023](../issues/FOUND-0023.md) | Modelar Artifact e lineage |
| [FOUND-0024](../issues/FOUND-0024.md) | Definir política de retenção e garbage collection |
| [FOUND-0025](../issues/FOUND-0025.md) | Definir adapter S3/MinIO e naming seguro |
| [FOUND-0026](../issues/FOUND-0026.md) | Definir envelope de eventos e correlação |
| [FOUND-0027](../issues/FOUND-0027.md) | Criar testes de contrato de persistência e outbox |
| [FOUND-0028](../issues/FOUND-0028.md) | Executar review independente de tenancy e execução |


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Processing`
- **Bounded Contexts envolvidos:** `Processing`, `Storage`, `Identity`
- **Escopo:** `MIXED`
- **Issues cross-context:** FOUND-0015;FOUND-0016;FOUND-0017;FOUND-0018;FOUND-0019;FOUND-0020;FOUND-0021;FOUND-0022;FOUND-0023;FOUND-0024;FOUND-0025;FOUND-0026;FOUND-0027;FOUND-0028

| Partição | Issues |
|---|---:|
| PLATFORM | 1 |
| Identity | 2 |
| Processing | 8 |
| Storage | 3 |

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

`/contexts/processing`, `/contexts/storage`, `/contexts/identity`, `/platform`, `/apps`, `/infra`.

> O sprint deve materializar apenas skeletons, contracts, migrations e gates pertencentes aos owners indicados; nenhum pacote global de domínio/aplicação é permitido.

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-a0-2-tenancy-persistencia-execucao-e-artefatos.md`](../../10-audit/phase-f-reviews/sprint-a0-2-tenancy-persistencia-execucao-e-artefatos.md)
- **Ocorrências revisadas:** `14`.
- **Critérios canônicos do sprint:** `6`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
