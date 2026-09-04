# Sprint 3.2 — Índices espectrais e estatísticas zonais

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 3
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-2001, GEO-2002, GEO-2003, GEO-2004, GEO-3205
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Resultado do sprint

Análise espectral e zonal incorporada à plataforma, com E2E de segmentação, vetorização, índice real e relatório após GEO-2002.

## Contexto de produto

### Persona

Analista ambiental/agro/geoespacial

### História de usuário

Como analista, quero calcular índices espectrais quando houver bandas adequadas e índices RGB aproximados quando só houver RGB.

### Contexto

A imagem generativa não substitui dado técnico; índices reais dependem de bandas reais. O sistema deve validar bandas e avisar limitações.

### Caso de uso

Usuário carrega COG multibanda, mapeia Red/NIR/SWIR, calcula NDVI/NDWI/NDBI e estatísticas por ROI.

## Escopo de execução

Implementar band mapping, cálculo de índices, índices RGB aproximados e estatísticas zonais por ROI/classe/vetor.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-2001](../issues/GEO-2001.md) | INTEGRAL | Band mapping | usuário mapeia Red, Green, Blue, NIR, SWIR; sistema valida bandas. |
| [GEO-2002](../issues/GEO-2002.md) | INTEGRAL | Calcular índices | NDVI, NDWI, NDMI, NDBI, SAVI, EVI e BSI quando bandas existirem. |
| [GEO-2003](../issues/GEO-2003.md) | INTEGRAL | Índices RGB aproximados | VARI, GLI, ExG, ExR e TGI com aviso de limitação. |
| [GEO-2004](../issues/GEO-2004.md) | INTEGRAL | Estatísticas zonais | estatísticas por ROI, classe, polígono ou camada vetorial. |
| [GEO-3205](../issues/GEO-3205.md) | INTEGRAL | E2E análise | segmenta, vetoriza, calcula índice quando bandas existem e gera relatório. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Analysis`
- **Bounded Contexts envolvidos:** `Analysis`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-2001;GEO-2002;GEO-2003;GEO-2004;GEO-3205

| Partição | Issues |
|---|---:|
| Analysis | 5 |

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

Rasterio, NumPy, xarray/rioxarray, GeoPandas, rasterstats opcional.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Sensoriamento remoto, análise raster, estatística zonal, validação de bandas.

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

## Emenda corrente de alocação

GEO-3205@3.2 requer ISSUE_CLOSURE de GEO-2002@3.2 e band mapping GEO-2001. É a única occurrence, movida de 2.11, com os seis critérios preservados. A validação E2E ocorre depois do cálculo real; o trecho-fonte histórico abaixo não limita a composição corrente.

## Trecho-fonte integral

<details>
<summary>Mostrar conteúdo literal do roadmap v1.7</summary>

## Sprint 3.2 — Índices espectrais e estatísticas zonais

*Feito:* Não feito  

*Issues relacionadas:* GEO-2001, GEO-2002, GEO-2003, GEO-2004  

*Persona:* Analista ambiental/agro/geoespacial  

*História de usuário:* Como analista, quero calcular índices espectrais quando houver bandas adequadas e índices RGB aproximados quando só houver RGB.  

*Contexto:* A imagem generativa não substitui dado técnico; índices reais dependem de bandas reais. O sistema deve validar bandas e avisar limitações.  

*Caso de uso:* Usuário carrega COG multibanda, mapeia Red/NIR/SWIR, calcula NDVI/NDWI/NDBI e estatísticas por ROI.  

*Tarefa:* Implementar band mapping, cálculo de índices, índices RGB aproximados e estatísticas zonais por ROI/classe/vetor.  


*Issues detalhadas:*


- **GEO-2001 — Band mapping:** usuário mapeia Red, Green, Blue, NIR, SWIR; sistema valida bandas.

- **GEO-2002 — Calcular índices:** NDVI, NDWI, NDMI, NDBI, SAVI, EVI e BSI quando bandas existirem.

- **GEO-2003 — Índices RGB aproximados:** VARI, GLI, ExG, ExR e TGI com aviso de limitação.

- **GEO-2004 — Estatísticas zonais:** estatísticas por ROI, classe, polígono ou camada vetorial.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Análise espectral e zonal incorporada à plataforma.  

*Skills:* Sensoriamento remoto, análise raster, estatística zonal, validação de bandas.  

*Tecnologias:* Rasterio, NumPy, xarray/rioxarray, GeoPandas, rasterstats opcional.  

*Arquivos/destinos:* `/services/analysis-service`, `/packages/analysis-core`, `/apps/web/src/features/analysis`, `/tests/geospatial/indices`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-3-2-indices-espectrais-e-estatisticas-zonais.md`](../../10-audit/phase-f-reviews/sprint-3-2-indices-espectrais-e-estatisticas-zonais.md)
- **Ocorrências revisadas:** `5`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
