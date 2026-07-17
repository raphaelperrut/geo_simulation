# ADR-054 — Motor de análise geoespacial determinístico

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** Analysis
- **Classe:** Domain computation
- **Issues:** GEO-2001, GEO-2002, GEO-2003, GEO-2004, GEO-2101, GEO-2102, GEO-2103, GEO-2202, GEO-2203
- **Depende de:** ADR-020, ADR-023, ADR-031, ADR-032
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Análises espectrais, zonais, métricas e comparações precisavam de regras comuns de bandas, unidades, CRS, algoritmo e reprodutibilidade.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- AnalysisDefinition imutável com engine determinística
- Scripts ad hoc por endpoint
- Cálculo no frontend
- Resultados numéricos sem unidade/versão de algoritmo

## Decisão

- Cada AnalysisRun materializa `AnalysisDefinition` imutável com input versions, band mapping, CRS operacional, unidade, algoritmo/versão, parâmetros, máscara/AOI e estratégia de nodata.
- Índices espectrais reais só executam com bandas compatíveis. Aproximações RGB usam identificador e rótulo explícitos, sem se apresentar como índice espectral equivalente.
- Operações geométricas escolhem CRS adequado à unidade/área e registram transformação. Resultados numéricos e relatórios referenciam evidências/Artifacts.
- Mesmos inputs e mesma definição devem produzir resultado determinístico dentro da tolerância declarada; exceções de paralelismo/numerical precision são registradas.

## Consequências

- Resultados defensáveis e comparáveis.
- Exige catálogo de algoritmos/unidades e fixtures.
- Evita métricas geográficas incorretas.
- Relatórios podem ser regenerados.

## Invariantes e restrições

- Nenhum resultado omite unidade ou CRS relevante.
- Nodata e máscara são tratados explicitamente.
- RGB approximation nunca recebe rótulo de índice real.
- Relatório não é fonte única dos valores autoritativos.

## Migração e rollback

Reexecução com versão anterior do algoritmo cria novo AnalysisRun; resultados publicados não são sobrescritos.

## Evidências e validação

- golden numerical tests
- fixtures de band mapping
- testes de CRS/unidades
- tolerâncias registradas
- E2E relatório e lineage

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
