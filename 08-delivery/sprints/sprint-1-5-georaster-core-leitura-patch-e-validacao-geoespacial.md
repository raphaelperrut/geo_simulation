# Sprint 1.5 — GeoRaster Core: leitura, patch e validação geoespacial

- **Requirements Review:** `APPROVED` em 2026-07-15; execução permanece sujeita ao DAG e aos gates da Fase B.

## Identificação

- **Fase:** 1
- **Status da fonte:** Não feito
- **Fonte primária:** roadmap v1.7
- **Trecho truncado na própria fonte:** SIM
- **Issues relacionadas:** GEO-0501, GEO-0502, GEO-0503, GEO-0504, GEO-0505, GEO-0506, GEO-0507, GEO-0508
- **Autoridade tecnológica:** `03-architecture/baseline/TECHNOLOGY_BASELINE.md` e ADRs aceitos prevalecem sobre alternativas históricas listadas no roadmap.
- **Revalidação dos truncamentos:** `RESOLVED_NORMATIVELY`; usar os escopos completos das issues e `10-audit/TRUNCATION_RESOLUTION.md`.

## Resultado do sprint

Core raster confiável para alimentar IA e compor resultados sem perder georreferenciamento.

## Contexto de produto

### Persona

Engenheiro geoespacial / desenvolvedor raster

### História de usuário

Como sistema, quero ler GeoTIFF/COG, calcular janelas, converter coordenadas e extrair patches com contexto para editar apenas a região necessária.

### Contexto

O produto só é valioso se preservar CRS, transform, bounds e resolução. Esse sprint é o núcleo técnico geoespacial do MVP.

### Caso de uso

Usuário desenha AOI sobre GeoTIFF/COG; sistema extrai patch RGB, máscara alinhada e metadados locais sem deslocamento.

## Escopo de execução

Implementar leitura de raster, COG window read, conversão pixel/mundo, extração de patch, escrita GeoTIFF composto, CaptureValidator, estimativa de resolução e pixel budget.

## Issues do sprint

| Issue | Cobertura | Título | Detalhamento literal do roadmap |
|---|---|---|---|
| [GEO-0501](../issues/GEO-0501.md) | INTEGRAL | Leitura de GeoTIFF | CRS, transform, bounds, nodata, bandas e preview. |
| [GEO-0502](../issues/GEO-0502.md) | INTEGRAL | Leitura de COG por janela | window read, overview, transform local e testes com COG real. |
| [GEO-0503](../issues/GEO-0503.md) | INTEGRAL | Conversão pixel ↔ coordenada | conversão testada com EPSG distintos e tolerância documentada. |
| [GEO-0504](../issues/GEO-0504.md) | INTEGRAL | Extração de patch com contexto | ROI + margem, clipping de borda, PNG temporário e metadata. |
| [GEO-0505](../issues/GEO-0505.md) | INTEGRAL | Escrita de GeoTIFF composto | preserva CRS, transform, resolução e nodata. |
| [GEO-0506](../issues/GEO-0506.md) | INTEGRAL | CaptureValidator geoespacial | bloqueia CRS inválido, EPSG ausente quando exigido, mapa rotacionado, antimeridiano, latitude polar, ROI grande demais e ROI sem área válid… |
| [GEO-0507](../issues/GEO-0507.md) | INTEGRAL | Estimativa de resolução nativa | estima ground resolution da fonte, compara com resolução solicitada e alerta quando a tarefa não é compatível com o detalhe disponível. |
| [GEO-0508](../issues/GEO-0508.md) | INTEGRAL | Pixel budget e tamanho adaptativo de patch | calcula tamanho do patch por aspect ratio, limite de pixels, alinhamento configurável e headroom de processamento. |

> `PARCIAL` significa que o roadmap atribui somente parte da issue a este sprint. O agente deve implementar apenas a responsabilidade descrita nesta ocorrência.


<!-- PHASE_C_DDD_START -->
## Enquadramento DDD — Fase C revalidada

- **Contexto dominante de entrega:** `Raster`
- **Bounded Contexts envolvidos:** `Raster`
- **Escopo:** `DOMAIN`
- **Issues cross-context:** GEO-0501;GEO-0502;GEO-0503;GEO-0504;GEO-0505;GEO-0506;GEO-0507;GEO-0508

| Partição | Issues |
|---|---:|
| Raster | 8 |

A organização temporal do sprint não autoriza aggregate compartilhado. Cada issue é implementada no módulo do owner indicado em sua ficha; apps/workers apenas compõem use cases e adapters.

<!-- PHASE_C_DDD_END -->
## Critérios de aceite do sprint

- [ ] Issues atendidas.
- [ ] Testes passam.
- [ ] Docs/contratos atualizados.
- [ ] Artefatos/logs rastreáveis.
- [ ] Commit próprio e rollback possível.

## Entregáveis e destinos normativos — Fase C

`/contexts/raster`.

> Os destinos históricos do roadmap permanecem apenas no trecho-fonte integral e não autorizam pacotes horizontais de domínio/aplicação.
## Tecnologias mencionadas na fonte

Rasterio, GDAL, PyProj, NumPy, rioxarray/xarray opcional, pytest.

> Esta lista é histórica. Em caso de conflito, utilizar a baseline tecnológica e os ADRs aceitos; não reabrir alternativas já decididas dentro de uma issue de implementação.

## Competências necessárias

Raster GIS, affine transform, CRS, COG, testes geoespaciais, processamento de imagem.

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

## Sprint 1.5 — GeoRaster Core: leitura, patch e validação geoespacial

*Feito:* Não feito  

*Issues relacionadas:* GEO-0501, GEO-0502, GEO-0503, GEO-0504, GEO-0505, GEO-0506, GEO-0507, GEO-0508  

*Persona:* Engenheiro geoespacial / desenvolvedor raster  

*História de usuário:* Como sistema, quero ler GeoTIFF/COG, calcular janelas, converter coordenadas e extrair patches com contexto para editar apenas a região necessária.  

*Contexto:* O produto só é valioso se preservar CRS, transform, bounds e resolução. Esse sprint é o núcleo técnico geoespacial do MVP.  

*Caso de uso:* Usuário desenha AOI sobre GeoTIFF/COG; sistema extrai patch RGB, máscara alinhada e metadados locais sem deslocamento.  

*Tarefa:* Implementar leitura de raster, COG window read, conversão pixel/mundo, extração de patch, escrita GeoTIFF composto, CaptureValidator, estimativa de resolução e pixel budget.  


*Issues detalhadas:*


- **GEO-0501 — Leitura de GeoTIFF:** CRS, transform, bounds, nodata, bandas e preview.

- **GEO-0502 — Leitura de COG por janela:** window read, overview, transform local e testes com COG real.

- **GEO-0503 — Conversão pixel ↔ coordenada:** conversão testada com EPSG distintos e tolerância documentada.

- **GEO-0504 — Extração de patch com contexto:** ROI + margem, clipping de borda, PNG temporário e metadata.

- **GEO-0505 — Escrita de GeoTIFF composto:** preserva CRS, transform, resolução e nodata.

- **GEO-0506 — CaptureValidator geoespacial:** bloqueia CRS inválido, EPSG ausente quando exigido, mapa rotacionado, antimeridiano, latitude polar, ROI grande demais e ROI sem área válid…

- **GEO-0507 — Estimativa de resolução nativa:** estima ground resolution da fonte, compara com resolução solicitada e alerta quando a tarefa não é compatível com o detalhe disponível.

- **GEO-0508 — Pixel budget e tamanho adaptativo de patch:** calcula tamanho do patch por aspect ratio, limite de pixels, alinhamento configurável e headroom de processamento.


*Critérios de aceite:*


- Issues atendidas.

- Testes passam.

- Docs/contratos atualizados.

- Artefatos/logs rastreáveis.

- Commit próprio e rollback possível.


*Resultado esperado:* Core raster confiável para alimentar IA e compor resultados sem perder georreferenciamento.  

*Skills:* Raster GIS, affine transform, CRS, COG, testes geoespaciais, processamento de imagem.  

*Tecnologias:* Rasterio, GDAL, PyProj, NumPy, rioxarray/xarray opcional, pytest.  

*Arquivos/destinos:* `/packages/geo-core`, `/packages/raster-core`, `/tests/geospatial`, `/tests/fixtures/*.tif`  

*Validação:* `make lint && make test && make doctor`  

*Regra:* testar, documentar, commitar e garantir rollback antes do próximo sprint.

</details>

<!-- PHASE_F_REVIEW_START -->
## Revisão Sprint por Sprint — Fase F revalidada

- **Dossiê completo:** [`10-audit/phase-f-reviews/sprint-1-5-georaster-core-leitura-patch-e-validacao-geoespacial.md`](../../10-audit/phase-f-reviews/sprint-1-5-georaster-core-leitura-patch-e-validacao-geoespacial.md)
- **Ocorrências revisadas:** `8`.
- **Critérios canônicos do sprint:** `5`.
- **Status documental:** `PASS_DOCUMENTAL_REVALIDATED_WITH_AMENDMENTS`.
- **Implementação:** não inferida; prevalece o status de cada ocorrência.
- **Regra multi-sprint:** somente a ocorrência com `closure_authority=YES` pode encerrar a issue após validar evidências anteriores.

<!-- PHASE_F_REVIEW_END -->
