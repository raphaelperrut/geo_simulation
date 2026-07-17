# ADR-041 — Context-first Domain-Driven Design

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** C — Domain-Driven Design
- **Escopo:** PLATFORM
- **Classe:** DDD strategic design
- **Issues:** GEO-0001, GEO-0002, GEO-3104, FOUND-0001, FOUND-0002, FOUND-0003, FOUND-0005, FOUND-0007
- **Depende de:** ADR-011, ADR-012, ADR-013, ADR-038
- **Supersede / Amends:** Supersedes ADR-013; amends ADR-011, ADR-012 e ADR-038
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

O roadmap e a arquitetura anterior ainda combinavam camadas técnicas e capacidades de negócio. O layout horizontal `packages/domain`/`packages/application` favorecia um modelo compartilhado, e a lista de 19 contextos incluía Publishing, Export, Quotas, Audit e Operations como se fossem linguagens de domínio autônomas.

## Drivers

- impedir implementações divergentes para context-first domain-driven design;
- preservar ownership e limites do escopo PLATFORM;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Dez bounded contexts context-first
- Manter 19 candidatos heterogêneos
- Organizar por UI/IA/backend/geo/storage/jobs
- Microserviço por capability técnica

## Decisão

Adotar dez Bounded Contexts canônicos: Identity, Projects, Catalog, Raster, Editing, Segmentation, AI, Storage, Processing e Analysis. Organizar o monorepo por contexto; cada contexto possui domínio, aplicação, adapters, contratos públicos, migrations e testes próprios.

UI, API, workers, jobs, bibliotecas, observabilidade, segurança, CI/CD e infraestrutura são adapters/capacidades de plataforma. Audit/provenance são eventos e projeções; não possuem write ownership universal.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- regras, aggregates, tabelas e eventos ganham owner único;
- cross-context workflows usam Processing como process manager;
- `EditOperation` e `Processing Operation` permanecem conceitos distintos;
- `RasterDataset` e `Storage Artifact` permanecem conceitos distintos;
- exportação/publicação são processos, não contextos;
- contratos e eventos substituem imports e transações cruzadas;
- o custo inicial de contracts/ACL aumenta, reduzindo acoplamento e ambiguidade futura.

## Invariantes e restrições

- PLATFORM não é bounded context.
- Integração cross-context usa contratos/eventos; domínio não importa domínio alheio.
- nenhum domínio/aplicação importa outro contexto;
- nenhum contexto escreve schema alheio;
- qualquer novo contexto exige linguagem, invariantes, dados e owner próprios, documentados por ADR;
- Shared Kernel é mínimo e versionado;
- matriz de issues/sprints/ADRs da Fase C é normativa.

## Migração e rollback

Somente por ADR sucessor. O rollback deve preservar contracts publicados, migrations por contexto, lineage e plano de migração de dados; não é permitido retornar a um pacote de domínio global sem análise explícita.

Mudança incompatível deve preservar IDs, contratos publicados, lineage, auditoria e dados existentes. Rollback técnico não pode reintroduzir comportamento proibido por policy ou boundary.

## Evidências e validação

- architecture/contract tests aplicáveis ao boundary
- fixtures válidas e inválidas quando houver contrato
- revisão independente e rastreabilidade nas matrizes das Fases A–D

## Rastreabilidade

- issues: `GEO-0001, GEO-0002, GEO-3104, FOUND-0001, FOUND-0002, FOUND-0003, FOUND-0005, FOUND-0007`;
- escopo/DDD: `PLATFORM` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-011, ADR-012, ADR-013, ADR-038;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
