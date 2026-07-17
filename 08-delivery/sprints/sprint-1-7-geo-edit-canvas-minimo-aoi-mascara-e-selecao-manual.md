# Sprint 1.7 — Geo Edit Canvas mínimo: AOI, máscara e seleção manual

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 1
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-0701, GEO-0703, GEO-0704
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Resultado do sprint

Usuário controla exatamente a área editável no MVP.

## Contexto de produto

### Persona

Usuário editor

### História de usuário

Como usuário, quero desenhar uma área de interesse e ajustar a máscara para controlar onde a IA pode editar.

### Contexto

Antes de seleção inteligente, a seleção manual precisa funcionar bem. Ela é o contrato de segurança visual do produto.

### Caso de uso

Usuário desenha um polígono ou usa brush para selecionar edificações/área, visualiza máscara e inicia Quick Edit.

## Escopo de execução

Implementar brush, polígono, retângulo, editor de máscara, export temporário de máscara/scribble e alinhamento com patch.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-0701](../issues/GEO-0701.md) | INTEGRAL | Brush, polígono e retângulo | seleção em coordenadas de tela e mapa, máscara alinhada ao patch. |
| [GEO-0703](../issues/GEO-0703.md) | INTEGRAL | Editor de máscara | adicionar, remover, suavizar, inverter e limpar máscara. |
| [GEO-0704](../issues/GEO-0704.md) | INTEGRAL | Export temporário de máscara/scribble | PNG, raster georreferenciado e preview. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Editing`
- **Bounded Contexts envolvidos:** `Editing`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-0701;GEO-0703;GEO-0704

| Partição | Issues |
|---|---:|
| Editing | 3 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/editing`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

React, TypeScript, Canvas/WebGL, Konva.js/Fabric.js opcional, Shapely, Rasterio.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Canvas, geometria, rasterização de máscara, UX de seleção, integração mapa/API.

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

## Sprint 1.7 — Geo Edit Canvas mínimo: AOI, máscara e seleção manual

*Feito:* Não feito  

*Issues relacionadas:* GEO-0701, GEO-0703, GEO-0704  

*Persona:* Usuário editor  

*História de usuário:* Como usuário, quero desenhar uma área de interesse e ajustar a máscara para controlar onde a IA pode editar.  

*Contexto:* Antes de seleção inteligente, a seleção manual precisa funcionar bem. Ela é o contrato de segurança visual do produto.  

*Caso de uso:* Usuário desenha um polígono ou usa brush para selecionar edificações/área, visualiza máscara e inicia Quick Edit.  

*Tarefa:* Implementar brush, polígono, retângulo, editor de máscara, export temporário de máscara/scribble e alinhamento com patch.  


*Issues detalhadas:*


- **GEO-0701 — Brush, polígono e retângulo:** seleção em coordenadas de tela e mapa, máscara alinhada ao patch.

- **GEO-0703 — Editor de máscara:** adicionar, remover, suavizar, inverter e limpar máscara.

- **GEO-0704 — Export temporário de máscara/scribble:** PNG, raster georreferenciado e preview.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Usuário controla exatamente a área editável no MVP.  

*Skills:* Canvas, geometria, rasterização de máscara, UX de seleção, integração mapa/API.  

*Tecnologias:* React, TypeScript, Canvas/WebGL, Konva.js/Fabric.js opcional, Shapely, Rasterio.  

*Arquivos/destinos:* `/apps/web/src/features/edit-canvas`, `/packages/geo-core/masks`, `/apps/api/routes/masks.py`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-1-7-geo-edit-canvas-minimo-aoi-mascara-e-selecao-manual.md`](../../10-audit/phase-f-reviews/sprint-1-7-geo-edit-canvas-minimo-aoi-mascara-e-selecao-manual.md)
- **Ocorrências revisadas:** `3`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
