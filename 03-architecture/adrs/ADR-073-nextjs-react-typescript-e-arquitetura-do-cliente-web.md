# ADR-073 — Next.js, React, TypeScript e arquitetura do cliente web

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo / revalidação v2
- **Escopo:** PLATFORM
- **Classe:** Frontend architecture
- **Issues:** GEO-0301, GEO-0305, GEO-0605, GEO-2401, GEO-2402, FOUND-0051
- **Depende de:** ADR-012, ADR-037, ADR-048, ADR-067
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline escolhia Next.js, React e TypeScript estrito, porém essa combinação ainda não possuía ADR próprio. Também faltava fixar o boundary entre execução no browser e no servidor, o uso do cliente OpenAPI gerado e a regra de que a UI não é source of truth de negócio ou segurança.

## Drivers

- explicitar decisão material que permanecia apenas na baseline/issues;
- preservar boundaries, contratos, segurança e referência geoespacial;
- permitir testes de conformidade, evolução e rollback;
- evitar implementações ad hoc por cliente, formato ou equipe.

## Opções avaliadas

- Next.js/React/TypeScript estrito com cliente OpenAPI gerado
- SPA React/Vite sem camada server-side
- Aplicação server-rendered tradicional sem WebGL cliente
- Frontend acessando adapters internos por SDKs específicos

## Decisão

- Adotar Next.js com React e TypeScript em modo estrito para o cliente web. A experiência cartográfica e de edição executa como componentes client-side; rendering server-side é usado apenas quando não depende de WebGL, browser APIs ou estado interativo.
- Toda comunicação de negócio usa cliente gerado a partir do OpenAPI aprovado. A UI não importa schemas de banco, SDKs de fila/storage nem módulos internos dos bounded contexts.
- Regras de apresentação, acessibilidade e validação imediata podem residir no cliente; autorização, policy gates, invariantes e transições autoritativas permanecem no servidor.
- Estado remoto segue ADR-004; mapa e edição seguem ADR-001/005; erros, paginação, versionamento e idempotência seguem ADR-048/067.

## Consequências

- stack homogênea e contratos tipados entre API e web
- dependência de hidratação/boundaries client-server exige disciplina
- WebGL continua restrito ao browser
- mudança futura de framework preserva OpenAPI e use cases

## Invariantes e restrições

- Nenhuma regra de negócio existe somente na UI.
- Nenhum token é persistido em localStorage.
- Componente server-side não acessa banco/fila como atalho de domínio.
- Build falha em erro de tipo e em drift do cliente OpenAPI.

## Migração e rollback

Uma migração de framework substitui o adapter web por etapas, mantendo rotas públicas, OpenAPI, IDs e contratos de autenticação. O rollback reponta o artifact web anterior sem alterar dados autoritativos.

## Evidências e validação

- typecheck/lint/build em modo estrito
- contract diff e regeneração do cliente
- E2E login→mapa→job→resultado
- accessibility e performance tests dos fluxos críticos

## Rastreabilidade

- issues: `GEO-0301, GEO-0305, GEO-0605, GEO-2401, GEO-2402, FOUND-0051`;
- DDD: `03-architecture/ddd/`;
- matriz: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- mudança material exige ADR sucessor, contratos/migrations compatíveis e evidência.
