# Sprint 2.10 — Observabilidade, diagnóstico, harness e governança operacional

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 2
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-2602, GEO-2603, GEO-2604, GEO-2605, GEO-2704, GEO-2706, GEO-2802, GEO-3105
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Resultado do sprint

Operação madura o suficiente para Release Candidate.

## Contexto de produto

### Persona

Operador da plataforma / equipe de suporte

### História de usuário

Como operador, quero métricas, tracing, dashboard, pacote diagnóstico e release gates para operar o SaaS com segurança.

### Contexto

Sem observabilidade e gates, a qualidade dos modelos e do pipeline degrada silenciosamente.

### Caso de uso

Job falha; suporte baixa diagnostic bundle e dashboard mostra falha por engine/VRAM/ROI. Release é bloqueado por regressão.

## Escopo de execução

Implementar métricas, tracing, dashboard, diagnostic bundle, release gate, harness de vetorização por cor, bloqueios de exportação e bloqueio de mocks em produção.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-2602](../issues/GEO-2602.md) | INTEGRAL | Métricas | jobs por engine, falhas, tempo médio, GPU, storage e tiles. |
| [GEO-2603](../issues/GEO-2603.md) | INTEGRAL | Tracing | API → job → worker → storage rastreável. |
| [GEO-2604](../issues/GEO-2604.md) | INTEGRAL | Dashboard operacional | filas, GPUs, jobs falhos, tempo médio e storage. |
| [GEO-2605](../issues/GEO-2605.md) | INTEGRAL | Pacote de diagnóstico por job | gera bundle sanitizado com contexto, artefatos, logs, parâmetros, versões e erros. |
| [GEO-2704](../issues/GEO-2704.md) | INTEGRAL | Release gate | bloqueia release com regressão severa ou mock em fluxo principal. |
| [GEO-2706](../issues/GEO-2706.md) | INTEGRAL | Harness de vetorização por cor | testa eyedropper, tolerância, limpeza morfológica, polygonize, cálculo de área e export CRS. |
| [GEO-2802](../issues/GEO-2802.md) | INTEGRAL | Bloqueios de exportação | export bloqueado quando fonte não permite, segundo aceite quando necessário e audit log. |
| [GEO-3105](../issues/GEO-3105.md) | INTEGRAL | Bloqueio de mocks em produção | CI/CD e startup de produção falham se qualquer adapter mock estiver habilitado no fluxo principal. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Processing`
- **Bounded Contexts envolvidos:** `Processing`, `Catalog`, `Segmentation`
- **Escopo:** `MIXED`
- **Issues cross-context:** GEO-2602;GEO-2603;GEO-2604;GEO-2605;GEO-2704;GEO-2706;GEO-2802

| Partição | Issues |
|---|---:|
| Catalog | 1 |
| PLATFORM | 2 |
| Processing | 4 |
| Segmentation | 1 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/processing`, `/contexts/catalog`, `/contexts/segmentation`, `/platform`, `/infra`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

OpenTelemetry, Prometheus, Grafana, structured logging, pytest/harness, CI/CD.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Observabilidade, SRE, qualidade de IA, segurança operacional, diagnóstico.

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

- GEO-3105 é revalidação de release do controle anti-mock de GEO-3103, sem implementação paralela.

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

## Sprint 2.10 — Observabilidade, diagnóstico, harness e governança operacional

*Feito:* Não feito  

*Issues relacionadas:* GEO-2602, GEO-2603, GEO-2604, GEO-2605, GEO-2704, GEO-2706, GEO-2802, GEO-3105  

*Persona:* Operador da plataforma / equipe de suporte  

*História de usuário:* Como operador, quero métricas, tracing, dashboard, pacote diagnóstico e release gates para operar o SaaS com segurança.  

*Contexto:* Sem observabilidade e gates, a qualidade dos modelos e do pipeline degrada silenciosamente.  

*Caso de uso:* Job falha; suporte baixa diagnostic bundle e dashboard mostra falha por engine/VRAM/ROI. Release é bloqueado por regressão.  

*Tarefa:* Implementar métricas, tracing, dashboard, diagnostic bundle, release gate, harness de vetorização por cor, bloqueios de exportação e bloqueio de mocks em produção.  


*Issues detalhadas:*


- **GEO-2602 — Métricas:** jobs por engine, falhas, tempo médio, GPU, storage e tiles.

- **GEO-2603 — Tracing:** API → job → worker → storage rastreável.

- **GEO-2604 — Dashboard operacional:** filas, GPUs, jobs falhos, tempo médio e storage.

- **GEO-2605 — Pacote de diagnóstico por job:** gera bundle sanitizado com contexto, artefatos, logs, parâmetros, versões e erros.

- **GEO-2704 — Release gate:** bloqueia release com regressão severa ou mock em fluxo principal.

- **GEO-2706 — Harness de vetorização por cor:** testa eyedropper, tolerância, limpeza morfológica, polygonize, cálculo de área e export CRS.

- **GEO-2802 — Bloqueios de exportação:** export bloqueado quando fonte não permite, segundo aceite quando necessário e audit log.

- **GEO-3105 — Bloqueio de mocks em produção:** CI/CD e startup de produção falham se qualquer adapter mock estiver habilitado no fluxo principal.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Operação madura o suficiente para Release Candidate.  

*Skills:* Observabilidade, SRE, qualidade de IA, segurança operacional, diagnóstico.  

*Tecnologias:* OpenTelemetry, Prometheus, Grafana, structured logging, pytest/harness, CI/CD.  

*Arquivos/destinos:* `/infra/observability`, `/services/diagnostics`, `/packages/test-harness`, `/docs/operations`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-2-10-observabilidade-diagnostico-harness-e-governanca-operacional.md`](../../10-audit/phase-f-reviews/sprint-2-10-observabilidade-diagnostico-harness-e-governanca-operacional.md)
- **Ocorrências revisadas:** `8`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
