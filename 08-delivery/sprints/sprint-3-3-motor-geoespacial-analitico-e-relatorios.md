# Sprint 3.3 — Motor geoespacial analítico e relatórios

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 3
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-2101, GEO-2102, GEO-2103
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Resultado do sprint

Plataforma passa de editor visual para ambiente de análise geoespacial.

## Contexto de produto

### Persona

Analista GIS / gestor técnico

### História de usuário

Como analista, quero calcular medidas, operações espaciais e relatórios para transformar edições e vetores em decisão.

### Contexto

Depois de editar/segmentar/vetorizar, o usuário precisa medir, comparar e documentar resultados.

### Caso de uso

Usuário calcula área adicionada, distância até via, interseção com zona de interesse e gera relatório PDF/HTML.

## Escopo de execução

Implementar medidas geométricas, buffers/interseções/uniões/diferenças/distâncias, consulta por bbox e relatórios analíticos.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-2101](../issues/GEO-2101.md) | INTEGRAL | Medidas geométricas | área, perímetro, comprimento e centroides. |
| [GEO-2102](../issues/GEO-2102.md) | INTEGRAL | Operações espaciais | buffer, interseção, união, diferença, distância e consulta por bbox. |
| [GEO-2103](../issues/GEO-2103.md) | INTEGRAL | Relatórios analíticos | tabelas, gráficos, export HTML/PDF e pacote de resultados. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Analysis`
- **Bounded Contexts envolvidos:** `Analysis`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-2101;GEO-2102;GEO-2103

| Partição | Issues |
|---|---:|
| Analysis | 3 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/analysis`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

PostGIS, Shapely, GeoPandas, Fiona, Jinja2, matplotlib opcional.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

GIS vetorial, PostGIS, relatórios, análise espacial.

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

## Sprint 3.3 — Motor geoespacial analítico e relatórios

*Feito:* Não feito  

*Issues relacionadas:* GEO-2101, GEO-2102, GEO-2103  

*Persona:* Analista GIS / gestor técnico  

*História de usuário:* Como analista, quero calcular medidas, operações espaciais e relatórios para transformar edições e vetores em decisão.  

*Contexto:* Depois de editar/segmentar/vetorizar, o usuário precisa medir, comparar e documentar resultados.  

*Caso de uso:* Usuário calcula área adicionada, distância até via, interseção com zona de interesse e gera relatório PDF/HTML.  

*Tarefa:* Implementar medidas geométricas, buffers/interseções/uniões/diferenças/distâncias, consulta por bbox e relatórios analíticos.  


*Issues detalhadas:*


- **GEO-2101 — Medidas geométricas:** área, perímetro, comprimento e centroides.

- **GEO-2102 — Operações espaciais:** buffer, interseção, união, diferença, distância e consulta por bbox.

- **GEO-2103 — Relatórios analíticos:** tabelas, gráficos, export HTML/PDF e pacote de resultados.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Plataforma passa de editor visual para ambiente de análise geoespacial.  

*Skills:* GIS vetorial, PostGIS, relatórios, análise espacial.  

*Tecnologias:* PostGIS, Shapely, GeoPandas, Fiona, Jinja2, matplotlib opcional.  

*Arquivos/destinos:* `/packages/analysis-core/vector_ops`, `/services/analysis-service`, `/apps/api/routes/analysis.py`, `/docs/reports`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-3-3-motor-geoespacial-analitico-e-relatorios.md`](../../10-audit/phase-f-reviews/sprint-3-3-motor-geoespacial-analitico-e-relatorios.md)
- **Ocorrências revisadas:** `3`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
