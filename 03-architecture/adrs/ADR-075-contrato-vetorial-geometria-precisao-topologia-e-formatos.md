# ADR-075 — Contrato vetorial: geometria, precisão, topologia e formatos

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo / revalidação v2
- **Escopo:** Segmentation
- **Classe:** Geospatial vector contract
- **Issues:** GEO-1803, GEO-1901, GEO-1902, GEO-1903, GEO-1904, GEO-2101, GEO-2102, FOUND-0029
- **Depende de:** ADR-020, ADR-023, ADR-048, ADR-053
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline indicava GeoJSON, GeoPackage, FlatGeobuf e Shapefile, enquanto ADR-053 tratava o lifecycle de vetorização. Permaneciam implícitos o modelo geométrico canônico, a política de precisão, validação/reparo, eixo, CRS e tratamento de topologia para vetores produzidos ou editados.

## Drivers

- explicitar decisão material que permanecia apenas na baseline/issues;
- preservar boundaries, contratos, segurança e referência geoespacial;
- permitir testes de conformidade, evolução e rollback;
- evitar implementações ad hoc por cliente, formato ou equipe.

## Opções avaliadas

- Modelo vetorial interno com CRS explícito, precisão declarada e validação OGC
- GeoJSON como representação interna universal
- Shapefile como menor denominador comum
- Geometrias livres sem política de validade/precisão

## Decisão

- O modelo vetorial autoritativo é lógico e independente de formato de arquivo: feature ID opaco, geometry type permitido, CRS explícito, atributos validados por schema, bbox e provenance. GeoJSON é linguagem de API; GeoPackage e FlatGeobuf são formatos preferenciais de intercâmbio/exportação; Shapefile é compatibilidade degradada.
- GeoJSON segue longitude/latitude WGS 84 quando usado conforme RFC 7946. Dados em outro CRS usam contrato explícito/formatos adequados; reprojeção nunca é silenciosa.
- Precisão/grade de snapping é definida por operação e registrada. Arredondamento, simplificação, densificação, reparo e mudança de topologia criam evidência e, quando material, nova versão/Artifact.
- Geometrias passam por validação OGC aplicável. Reparos automáticos são allowlisted, não alteram classe/semântica silenciosamente e registram algoritmo/versão. Invariantes topológicas específicas pertencem ao use case/contexto, não a um utilitário global.

## Consequências

- vetores interoperáveis e defensáveis
- Shapefile pode perder nomes/tipos/CRS e exige relatório de degradação
- operações geométricas tornam-se reprodutíveis
- validação/reparo adicionam custo computacional

## Invariantes e restrições

- CRS e eixo nunca são inferidos apenas pela extensão.
- Geometria inválida não é publicada sem reparo explícito ou rejeição.
- Feature IDs não dependem da ordem do arquivo.
- Export degradado informa toda perda de precisão, schema ou geometria.

## Migração e rollback

Adapters legados leem formatos anteriores e materializam a representação canônica. Mudança de precision model ou algoritmo de reparo cria nova versão e preserva o Artifact original.

## Evidências e validação

- round-trip GeoJSON/GPKG/FlatGeobuf
- fixtures de geometrias inválidas e repair report
- testes de eixo/CRS/precisão
- topology/property tests por operação

## Rastreabilidade

- issues: `GEO-1803, GEO-1901, GEO-1902, GEO-1903, GEO-1904, GEO-2101, GEO-2102, FOUND-0029`;
- DDD: `03-architecture/ddd/`;
- matriz: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- mudança material exige ADR sucessor, contratos/migrations compatíveis e evidência.
