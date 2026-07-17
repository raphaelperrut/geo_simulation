# Sprint 3.1 — Text2Earth-inpainting experimental

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 3
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-1501, GEO-1502, GEO-1503
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Resultado do sprint

Backend experimental avaliado com evidência técnica.

## Contexto de produto

### Persona

Pesquisador aplicado / equipe de IA geoespacial

### História de usuário

Como pesquisador aplicado, quero testar backend especializado geoespacial para mudanças semânticas de uso do solo sem comprometer o fluxo principal.

### Contexto

Text2Earth deve ser experimental/desligável. Só vira backend operacional se superar alternativas no harness.

### Caso de uso

Equipe compara mudança vegetação→urbano em Text2Earth, Qwen e PowerPaint usando fixtures licenciadas.

## Escopo de execução

Executar modelo local real, criar adapter isolado e harness de land-use change.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-1501](../issues/GEO-1501.md) | INTEGRAL | Execução local real | modelo baixa, ambiente reproduzível, inferência real e limitações documentadas. |
| [GEO-1502](../issues/GEO-1502.md) | INTEGRAL | Adapter Text2Earth | interface igual aos outros backends, input/output padronizados e isolamento. |
| [GEO-1503](../issues/GEO-1503.md) | INTEGRAL | Harness de land-use change | cenários vegetação→urbano, solo→estacionamento, água→solo e comparação. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `AI`
- **Bounded Contexts envolvidos:** `AI`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-1501;GEO-1502;GEO-1503

| Partição | Issues |
|---|---:|
| AI | 3 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/ai`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

Text2Earth-inpainting, PyTorch, CUDA, harness interno, Docker.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Pesquisa aplicada, integração de modelo, benchmark, feature flags.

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

## Sprint 3.1 — Text2Earth-inpainting experimental

*Feito:* Não feito  

*Issues relacionadas:* GEO-1501, GEO-1502, GEO-1503  

*Persona:* Pesquisador aplicado / equipe de IA geoespacial  

*História de usuário:* Como pesquisador aplicado, quero testar backend especializado geoespacial para mudanças semânticas de uso do solo sem comprometer o fluxo principal.  

*Contexto:* Text2Earth deve ser experimental/desligável. Só vira backend operacional se superar alternativas no harness.  

*Caso de uso:* Equipe compara mudança vegetação→urbano em Text2Earth, Qwen e PowerPaint usando fixtures licenciadas.  

*Tarefa:* Executar modelo local real, criar adapter isolado e harness de land-use change.  


*Issues detalhadas:*


- **GEO-1501 — Execução local real:** modelo baixa, ambiente reproduzível, inferência real e limitações documentadas.

- **GEO-1502 — Adapter Text2Earth:** interface igual aos outros backends, input/output padronizados e isolamento.

- **GEO-1503 — Harness de land-use change:** cenários vegetação→urbano, solo→estacionamento, água→solo e comparação.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Backend experimental avaliado com evidência técnica.  

*Skills:* Pesquisa aplicada, integração de modelo, benchmark, feature flags.  

*Tecnologias:* Text2Earth-inpainting, PyTorch, CUDA, harness interno, Docker.  

*Arquivos/destinos:* `/packages/ai-backends/text2earth`, `/docs/experiments/text2earth.md`, `/packages/test-harness/land_use_change`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-3-1-text2earth-inpainting-experimental.md`](../../10-audit/phase-f-reviews/sprint-3-1-text2earth-inpainting-experimental.md)
- **Ocorrências revisadas:** `3`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
