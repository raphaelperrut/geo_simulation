# ADR-043 — PostgreSQL e PostGIS como sistema relacional de registro

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** PLATFORM
- **Classe:** Data platform
- **Issues:** GEO-0202, GEO-0203, FOUND-0015, FOUND-0007
- **Depende de:** ADR-014, ADR-038
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

PostgreSQL/PostGIS constava da baseline, porém sem ADR dedicado que separasse metadados relacionais, geometrias consultáveis e objetos binários, nem que definisse ownership por contexto.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- PostgreSQL + PostGIS como system of record relacional
- Bancos separados por tecnologia para cada tipo de dado desde o MVP
- Document database como persistência principal
- Arquivos e object storage sem registro transacional central

## Decisão

- Adotar PostgreSQL 17 com PostGIS como system of record de entidades, estados, políticas, geometrias consultáveis, índices espaciais, outbox e metadados de artefatos.
- Bytes raster, checkpoints, pacotes de diagnóstico e arquivos grandes permanecem em object storage; o banco guarda referências, hashes, ownership e lineage.
- Cada bounded context possui ownership explícito de tabelas e migrations. Separação lógica por schemas/prefixos é permitida; escrita cross-context é proibida.
- PostGIS é usado para geometria, topologia/consulta espacial aplicável e envelopes; não para armazenar blobs raster como padrão.

## Consequências

- Transações e consultas espaciais maduras.
- Backup exige consistência coordenada entre banco e objetos.
- Escala horizontal de escrita não é prioridade do MVP.
- Disciplina de migrations e índices torna-se obrigatória.

## Invariantes e restrições

- Toda linha de negócio tenant-scoped carrega os escopos exigidos.
- Nenhum contexto executa UPDATE/DELETE em tabela de outro contexto.
- Nenhum raster publicável é armazenado como blob relacional por conveniência.

## Migração e rollback

Troca de banco exige migração dupla, reconciliação por hash/contagem e janela de rollback. Não se permite migração que perca outbox, lineage ou geometria.

## Evidências e validação

- migrations por contexto
- testes negativos cross-tenant
- smoke PostGIS
- restore integrado banco + objetos
- checagem de ownership de schema

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
