# ADR-065 — Estratégia de testes, benchmarks e conformance gates

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** PLATFORM
- **Classe:** Quality architecture
- **Issues:** GEO-2701, GEO-2702, GEO-2703, GEO-2704, GEO-2705, GEO-2706, GEO-2707, GEO-3201, GEO-3202, GEO-3203, GEO-3204, GEO-3205, GEO-3206, FOUND-0009, FOUND-0010, FOUND-0043, FOUND-0055
- **Depende de:** ADR-012, ADR-032, ADR-033, ADR-048
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Havia TEST_STRATEGY e gates, mas não uma decisão única que ligasse testes por camada, contratos, fixtures geoespaciais, benchmarks de IA e release.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Pirâmide por camada + contract/geo/AI harness
- E2E manual como validação principal
- Apenas unit tests
- Benchmarks ad hoc sem dataset/versionamento

## Decisão

- Domain tem unit/property tests; application tem use-case tests com ports; adapters têm integration/contract tests; composition roots têm smoke/E2E.
- Contratos públicos possuem schema, fixtures válidas/inválidas, compatibility diff e consumer tests. Boundaries têm architecture/import tests.
- Geoespacial usa golden fixtures com CRS/grid/nodata e tolerâncias. IA usa dataset versionado, scorecard, avaliação cega quando aplicável e zero falha crítica de policy/lineage.
- Performance, segurança, restore, cancelamento, idempotência e cross-tenant negativos são gates de release conforme estágio. Teste flaky não é aceito como verde por retry ilimitado.
- Dados de teste não contêm material sensível não autorizado.

## Consequências

- Falhas detectadas antes da integração.
- Custo de manter fixtures/benchmarks.
- Resultados quantitativos suportam promoção de modelo.
- E2E não substitui testes de domínio.

## Invariantes e restrições

- Todo critério tem oráculo.
- Golden/benchmark registra versão e hash.
- Falha crítica de policy bloqueia.
- Mock não valida integração real de produção.

## Migração e rollback

Gates podem ser endurecidos sem invalidar evidência histórica. Redução material de cobertura exige ADR sucessor e risco aceito.

## Evidências e validação

- o próprio validate_phase_d.py
- contract harness
- geo golden tests
- AI scorecards
- E2E release candidate
- flake report

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
