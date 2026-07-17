# ADR-050 — Pipeline raster de ingestão, validação e normalização

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** Raster
- **Classe:** Geospatial pipeline
- **Issues:** GEO-0501, GEO-0502, GEO-0506, GEO-0507, GEO-1606, FOUND-0031
- **Depende de:** ADR-020, ADR-022, ADR-023, ADR-043, ADR-059
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

COG e referência geoespacial estavam decididos, mas não o pipeline completo que transforma upload/URI/fonte remota em RasterDataset/RasterVersion validado e publicável.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Pipeline explícito por estágios e artefatos imutáveis
- Abrir qualquer arquivo diretamente nos jobs
- Converter todo input imediatamente para um único CRS
- Guardar somente metadados fornecidos pelo cliente

## Decisão

- O pipeline normativo é: quarantine/register → identificação real de formato → checksum → leitura segura por janela → extração/validação de metadados → validação CRS/grid/nodata/dtype → smoke geoespacial → registro de RasterVersion → derivação COG opcional/obrigatória para publicação → quality gate.
- O input original permanece imutável. Normalização, reprojeção, resampling, band selection ou correção geram RasterVersion/Artifact derivados com parâmetros e lineage.
- Arquivos inválidos, truncados, excessivos ou sem referência necessária falham com erro tipado; não recebem defaults silenciosos.
- Operações usam leitura por janela e budgets. Estatísticas/overviews podem ser derivados, nunca requisito para aceitar o original como fonte não publicável.

## Consequências

- Entrada previsível e segura.
- Custo de armazenamento do original e derivados.
- Falhas aparecem cedo antes de IA/edição.
- Permite reprocessar com versão nova do pipeline.

## Invariantes e restrições

- Original não é sobrescrito.
- Metadado do cliente é apenas declaração até validação.
- Reprojeção e resampling são explícitos e versionados.
- Publicação raster exige COG e validação aplicável.

## Migração e rollback

Versões antigas do pipeline permanecem registradas. Uma nova normalização cria derivado; rollback reponta referências sem apagar originais.

## Evidências e validação

- fixtures GeoTIFF/COG válidas e corrompidas
- teste por janela
- validador CRS/grid/nodata
- hash/lineage
- benchmark de arquivos grandes

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
