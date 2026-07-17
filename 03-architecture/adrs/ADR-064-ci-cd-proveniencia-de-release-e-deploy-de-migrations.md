# ADR-064 — CI/CD, proveniência de release e deploy de migrations

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** PLATFORM
- **Classe:** Delivery governance
- **Issues:** GEO-0004, GEO-2704, GEO-3001, GEO-3301, FOUND-0008, FOUND-0009, FOUND-0049, FOUND-0055
- **Depende de:** ADR-008, ADR-036, ADR-038, ADR-048, ADR-063
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

GitHub Actions e Docker Compose estavam escolhidos, mas faltava a decisão sobre gates, artefatos imutáveis, SBOM, migrations e rollback de release.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Pipeline único com gates e imagens por digest
- Build manual no host
- Tag mutável `latest` como release
- Migration destrutiva no startup sem etapa controlada

## Decisão

- Cada mudança entra por revisão e pipeline reproduzível: format/lint/typecheck → unit/contract/integration → geo/AI gates aplicáveis → security/SBOM → build → migration check → smoke/E2E → promotion.
- Imagens e pacotes são imutáveis, identificados por digest e vinculados a commit, lockfiles, SBOM, scans e resultados de teste. `latest` não é referência de produção.
- Migrations usam expand/contract, dry-run/check, backup quando aplicável e etapa controlada antes/entre versões. Rollback de app não assume rollback destrutivo de schema.
- Promoção usa o mesmo artifact de build entre ambientes; diferenças ficam em configuração aprovada. Release gera provenance manifest e changelog.

## Consequências

- Releases auditáveis e repetíveis.
- Pipeline mais longo.
- Migrations exigem planejamento.
- Hotfix ainda passa por conjunto mínimo de gates definido.

## Invariantes e restrições

- Produção executa digest aprovado.
- Build não baixa dependência não fixada sem gate.
- Migration destrutiva não ocorre em uma única etapa incompatível.
- Falha de gate impede promoção.

## Migração e rollback

Repontar aplicação para digest anterior compatível e executar plano de forward-fix/compatibilidade de banco. Release já emitido permanece no registry.

## Evidências e validação

- pipeline self-test
- SBOM/provenance verification
- migration expand-contract rehearsal
- rollback smoke
- environment promotion test

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
