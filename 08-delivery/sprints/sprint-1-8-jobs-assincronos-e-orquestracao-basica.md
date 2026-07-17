# Sprint 1.8 — Jobs assíncronos e orquestração básica

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 1
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-0901, GEO-0902, GEO-0903, GEO-0904
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Emenda normativa — Fase A revalidada

> Implementar leasing, retries idempotentes, promoção compare-and-set e cancelamento cooperativo com estados cancel_requested, cancelling, cancelled e completed_after_cancel_request.

## Resultado do sprint

Pipeline assíncrono funcional para execução de edição por IA.

## Contexto de produto

### Persona

Usuário final / operador do SaaS

### História de usuário

Como usuário, quero iniciar uma edição pesada e acompanhar seu progresso sem travar a interface.

### Contexto

Edição com IA é operação pesada. O sistema precisa usar fila, worker, status e artefatos por run.

### Caso de uso

Usuário clica gerar; API cria job pending, worker executa, UI mostra progresso e preview quando disponível.

## Escopo de execução

Configurar Redis + worker, lifecycle de EditJob, persistência de artefatos e eventos de progresso em tempo real.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-0901](../issues/GEO-0901.md) | INTEGRAL | Configurar Redis + worker | cria job, consulta status, cancela, retry e timeout. |
| [GEO-0902](../issues/GEO-0902.md) | INTEGRAL | Lifecycle de EditJob | pending, preparing, running, compositing, publishing, completed, failed, cancelled. |
| [GEO-0903](../issues/GEO-0903.md) | INTEGRAL | Persistir artefatos de job | patch, mask, scribble, prompt, output, overlay e logs. |
| [GEO-0904](../issues/GEO-0904.md) | INTEGRAL | Progresso em tempo real | UI recebe eventos, mensagens claras e preview quando disponível. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Processing`
- **Bounded Contexts envolvidos:** `Processing`, `Storage`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-0902;GEO-0903

| Partição | Issues |
|---|---:|
| Processing | 3 |
| Storage | 1 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/processing`, `/contexts/storage`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

Redis, Celery/RQ/Arq, FastAPI, MinIO/S3, WebSocket/SSE ou polling, PostgreSQL.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Filas, workers, lifecycle de jobs, storage de artefatos, UX de progresso.

## Validação obrigatória

```bash
make lint && make test && make doctor
```

## Regra de passagem

testar, documentar, commitar e garantir rollback antes do próximo sprint.

## Instruções ao Tech Lead

Antes de abrir tarefas de implementação:

- [ ] confirmar o escopo literal de cada issue e sua cobertura integral/parcial;
- [ ] identificar dependências reais no código e nos contratos, sem inferir requisitos novos;
- [ ] atribuir ownership de arquivos para evitar conflitos entre agentes;
- [ ] definir testes e evidências para cada critério de aceite;
- [ ] registrar qualquer ambiguidade ou truncamento material como blocker de refinamento;
- [ ] planejar rollback e integração antes de iniciar execução paralela;
- [ ] não declarar o sprint concluído enquanto todas as issues e critérios aplicáveis não estiverem demonstrados.

## Emenda normativa — Fase B Requirements Review

- Usar estados canônicos de ADR-019; fases `preparing/compositing/publishing/cancelling` são progresso, não estados persistidos.

## Checklist de encerramento

- [ ] todas as issues do sprint possuem evidência verificável;
- [ ] critérios de aceite atendidos;
- [ ] lint, typecheck, testes e `doctor` aprovados;
- [ ] documentação e contratos afetados atualizados;
- [ ] artefatos, logs e metadados rastreáveis;
- [ ] revisão independente concluída;
- [ ] rollback demonstrado ou documentado;
- [ ] status do sprint atualizado somente após integração.

## Trecho-fonte integral

<details>
<summary>Mostrar conteúdo literal do roadmap v1.7</summary>

## Sprint 1.8 — Jobs assíncronos e orquestração básica

*Feito:* Não feito  

*Issues relacionadas:* GEO-0901, GEO-0902, GEO-0903, GEO-0904  

*Persona:* Usuário final / operador do SaaS  

*História de usuário:* Como usuário, quero iniciar uma edição pesada e acompanhar seu progresso sem travar a interface.  

*Contexto:* Edição com IA é operação pesada. O sistema precisa usar fila, worker, status e artefatos por run.  

*Caso de uso:* Usuário clica gerar; API cria job pending, worker executa, UI mostra progresso e preview quando disponível.  

*Tarefa:* Configurar Redis + worker, lifecycle de EditJob, persistência de artefatos e eventos de progresso em tempo real.  


*Issues detalhadas:*


- **GEO-0901 — Configurar Redis + worker:** cria job, consulta status, cancela, retry e timeout.

- **GEO-0902 — Lifecycle de EditJob:** pending, preparing, running, compositing, publishing, completed, failed, cancelled.

- **GEO-0903 — Persistir artefatos de job:** patch, mask, scribble, prompt, output, overlay e logs.

- **GEO-0904 — Progresso em tempo real:** UI recebe eventos, mensagens claras e preview quando disponível.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Pipeline assíncrono funcional para execução de edição por IA.  

*Skills:* Filas, workers, lifecycle de jobs, storage de artefatos, UX de progresso.  

*Tecnologias:* Redis, Celery/RQ/Arq, FastAPI, MinIO/S3, WebSocket/SSE ou polling, PostgreSQL.  

*Arquivos/destinos:* `/services/worker-gpu`, `/apps/api/routes/jobs.py`, `/packages/domain/jobs`, `/apps/web/src/features/jobs`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-1-8-jobs-assincronos-e-orquestracao-basica.md`](../../10-audit/phase-f-reviews/sprint-1-8-jobs-assincronos-e-orquestracao-basica.md)
- **Ocorrências revisadas:** `4`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
