# Sprint 2.7 — Segmentação semântica, raster classificado e vetorização

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 2
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** NÃO
- **Issues relacionadas:** GEO-1801, GEO-1802, GEO-1803, GEO-1901, GEO-1902, GEO-1903, GEO-1904
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.

## Resultado do sprint

Capacidade GIS operacional de extrair dados vetoriais dos resultados.

## Contexto de produto

### Persona

Analista GIS / usuário de dados vetoriais

### História de usuário

Como analista GIS, quero transformar máscaras e classificações em vetores com atributos para usar em fluxos GIS externos.

### Contexto

O SaaS não deve produzir só imagem. Máscaras e rasters editados precisam virar vetores e estatísticas.

### Caso de uso

Usuário segmenta edificações, corrige classe, vetoriza polígonos e exporta GeoPackage/GeoJSON com área calculada.

## Escopo de execução

Implementar classes semânticas iniciais, raster classificado, correção manual, polygonize, skeletonize, export vetorial e vetorização por cor com eyedropper.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-1801](../issues/GEO-1801.md) | INTEGRAL | Modelo semântico inicial | classes água, vegetação, solo exposto, área construída, vias e edificações. |
| [GEO-1802](../issues/GEO-1802.md) | INTEGRAL | Raster classificado | legenda, estatística de área e export. |
| [GEO-1803](../issues/GEO-1803.md) | INTEGRAL | Correção manual da classificação | usuário corrige classe, salva nova máscara/raster e audita alteração. |
| [GEO-1901](../issues/GEO-1901.md) | INTEGRAL | Polygonize | máscara vira polígono, limpeza morfológica, simplificação e área. |
| [GEO-1902](../issues/GEO-1902.md) | INTEGRAL | Skeletonize/vetorização linear | via/drenagem vira linha, poda de ramos e comprimento. |
| [GEO-1903](../issues/GEO-1903.md) | INTEGRAL | Export vetorial | GeoJSON, GeoPackage, FlatGeobuf e CRS preservado. |
| [GEO-1904](../issues/GEO-1904.md) | INTEGRAL | Vetorização por cor com eyedropper | usuário amostra uma cor no raster, define tolerância, executa limpeza morfológica, polygonize, simplificação e cálculo de área. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Segmentation`
- **Bounded Contexts envolvidos:** `Segmentation`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-1801;GEO-1802;GEO-1803;GEO-1901;GEO-1902;GEO-1903;GEO-1904

| Partição | Issues |
|---|---:|
| Segmentation | 7 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/segmentation`, `/apps/web`, `/apps/api`, `/apps/worker-cpu`, `/apps/worker-gpu`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

GDAL/OGR, Rasterio, GeoPandas, Shapely, scikit-image, OpenCV, Fiona.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Segmentação semântica, morfologia raster, polygonize, skeletonize, export GIS.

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

## Sprint 2.7 — Segmentação semântica, raster classificado e vetorização

*Feito:* Não feito  

*Issues relacionadas:* GEO-1801, GEO-1802, GEO-1803, GEO-1901, GEO-1902, GEO-1903, GEO-1904  

*Persona:* Analista GIS / usuário de dados vetoriais  

*História de usuário:* Como analista GIS, quero transformar máscaras e classificações em vetores com atributos para usar em fluxos GIS externos.  

*Contexto:* O SaaS não deve produzir só imagem. Máscaras e rasters editados precisam virar vetores e estatísticas.  

*Caso de uso:* Usuário segmenta edificações, corrige classe, vetoriza polígonos e exporta GeoPackage/GeoJSON com área calculada.  

*Tarefa:* Implementar classes semânticas iniciais, raster classificado, correção manual, polygonize, skeletonize, export vetorial e vetorização por cor com eyedropper.  


*Issues detalhadas:*


- **GEO-1801 — Modelo semântico inicial:** classes água, vegetação, solo exposto, área construída, vias e edificações.

- **GEO-1802 — Raster classificado:** legenda, estatística de área e export.

- **GEO-1803 — Correção manual da classificação:** usuário corrige classe, salva nova máscara/raster e audita alteração.

- **GEO-1901 — Polygonize:** máscara vira polígono, limpeza morfológica, simplificação e área.

- **GEO-1902 — Skeletonize/vetorização linear:** via/drenagem vira linha, poda de ramos e comprimento.

- **GEO-1903 — Export vetorial:** GeoJSON, GeoPackage, FlatGeobuf e CRS preservado.

- **GEO-1904 — Vetorização por cor com eyedropper:** usuário amostra uma cor no raster, define tolerância, executa limpeza morfológica, polygonize, simplificação e cálculo de área.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Capacidade GIS operacional de extrair dados vetoriais dos resultados.  

*Skills:* Segmentação semântica, morfologia raster, polygonize, skeletonize, export GIS.  

*Tecnologias:* GDAL/OGR, Rasterio, GeoPandas, Shapely, scikit-image, OpenCV, Fiona.  

*Arquivos/destinos:* `/services/vectorization-service`, `/packages/vector-core`, `/apps/web/src/features/vectorization`, `/tests/geospatial/vectorization`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-2-7-segmentacao-semantica-raster-classificado-e-vetorizacao.md`](../../10-audit/phase-f-reviews/sprint-2-7-segmentacao-semantica-raster-classificado-e-vetorizacao.md)
- **Ocorrências revisadas:** `7`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
