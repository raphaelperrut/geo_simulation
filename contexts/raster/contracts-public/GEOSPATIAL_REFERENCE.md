# Geospatial Reference Contract v1

- **Status:** `APPROVED`
- **Versão normativa:** `1.0.0`
- **JSON Schema:** [`schemas/geospatial-reference.schema.json`](schemas/geospatial-reference.schema.json)
- **ADRs:** ADR-022 e ADR-023

## Regras normativas

- API geográfica usa GeoJSON/WGS 84 com ordem `longitude, latitude`, salvo contrato explícito;
- armazenamento preserva CRS de origem e registra WKT/EPSG; processamento escolhe CRS adequado à operação;
- reprojeção registra grade-alvo, método e erro conhecido;
- dado categórico usa nearest; máscara usa nearest/coverage conforme contrato; contínuo usa bilinear/cubic conforme perfil;
- antimeridiano usa split ou wrap explícito; latitude polar requer CRS projetado local ou rejeição;
- raster rotacionado nunca é tratado como north-up sem retificação registrada;
- área e distância informam unidade e CRS; cálculos geodésicos e projetados não são intercambiáveis.

## Nodata, máscara e alpha

A política é única para extractor, compositor, COG writer, tile service, export e frontend: nodata por banda, máscara de validade, alpha straight/premultiplied, pixels parcialmente cobertos e área fora do recorte têm semântica explícita. Ausência de regra é blocker de publicação.

As unidades de área e as unidades de distância devem ser declaradas no resultado e nos metadados de processamento.
