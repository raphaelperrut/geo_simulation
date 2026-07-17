# ADR-067 — Convenções HTTP/REST, erros, paginação e idempotência

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** PLATFORM
- **Classe:** API contract
- **Issues:** GEO-0204, GEO-0205, GEO-0207, GEO-2405, FOUND-0044, FOUND-0051
- **Depende de:** ADR-018, ADR-035, ADR-037, ADR-048
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

API-first não definia completamente status codes, assíncrono, paginação, filtros, concorrência e erros de forma uniforme.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- REST control plane com convenções normativas
- RPC ad hoc por endpoint
- GraphQL como interface única do MVP
- HTTP 200 para todos os resultados/erros

## Decisão

- API do control plane é REST/JSON sob `/api/v1`, com recursos nomeados, métodos HTTP semânticos e OpenAPI como contrato.
- Criação assíncrona retorna `202 Accepted` com IDs/links para Workflow/Job; criação síncrona usa `201`. Erros usam `application/problem+json` compatível com o contrato ERRORS, correlation ID e código estável.
- Listagens potencialmente grandes usam cursor pagination; offset só para conjuntos pequenos/estáveis. Filtros/sort permitidos são allowlisted.
- Comandos mutáveis suportam `Idempotency-Key` quando aplicável. Concorrência usa ETag/versão esperada. Datas são UTC/RFC3339; IDs são strings opacas.
- Operações bulk têm limites, resultado por item e semântica transacional explícita.

## Consequências

- Clientes previsíveis e geráveis.
- Mais disciplina de design/review.
- Cursor exige estado/ordenação estável.
- API não expõe estrutura interna do banco.

## Invariantes e restrições

- Nenhum erro usa sucesso HTTP enganoso.
- Stack trace/segredo não sai.
- Idempotency key é scoped e expira conforme policy.
- Filtro não permite SQL/campo arbitrário.

## Migração e rollback

Endpoints antigos permanecem durante depreciação. Correção de comportamento incompatível exige nova major ou adapter.

## Evidências e validação

- OpenAPI lint
- contract tests por status/error
- pagination stability
- idempotency replay
- ETag conflict

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
