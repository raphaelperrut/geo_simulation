# ADR-048 — Versionamento de API, contratos, eventos e artefatos

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** PLATFORM
- **Classe:** Compatibility governance
- **Issues:** GEO-0201, GEO-0207, FOUND-0006, FOUND-0026, FOUND-0051
- **Depende de:** ADR-037
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Havia versões em contratos isolados, sem política transversal para API, schemas, eventos, templates, modelos, bundles e depreciação.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- SemVer + major explícito nas bordas públicas
- Versionar somente a URL HTTP
- Alterar schemas in-place enquanto o código estiver no monorepo
- Versionar cada commit como contrato incompatível

## Decisão

- Usar Semantic Versioning para contratos públicos e schemas. Breaking change incrementa major; adição compatível incrementa minor; correção sem mudança semântica incrementa patch.
- A API HTTP expõe major no path (`/api/v1`). Minor/patch são declarados no documento/registry e mantêm compatibilidade retroativa dentro do major.
- Eventos carregam `event_type`, `event_version`, `schema_version` e versão do aggregate; consumers ignoram campos adicionais desconhecidos e rejeitam major não suportado.
- Artifacts, PromptBundles, EditBundles, templates, manifests e execution plans preservam versão de schema e versões imutáveis das dependências.
- Deprecação exige aviso, inventário de consumidores, prazo, adaptador/migração e teste de compatibilidade; remoção silenciosa é proibida.

## Consequências

- Evolução controlada e replay histórico.
- Custo de adapters e suporte temporário a múltiplas versões.
- Contratos internos não devem ser publicados acidentalmente.
- Diff automatizado vira gate de release.

## Invariantes e restrições

- Nenhum payload persistido depende apenas da versão do código atual.
- Breaking change nunca reutiliza a mesma major.
- Migration de banco não substitui versionamento de contrato.
- Consumer não infere versão pelo nome do tópico/arquivo apenas.

## Migração e rollback

Rollback de aplicação mantém leitura/escrita das versões anunciadas. Se uma versão pública já foi emitida, sua retirada exige ADR sucessor e plano de compatibilidade.

## Evidências e validação

- schema diff
- consumer-driven contract tests
- fixtures por versão
- OpenAPI compatibility gate
- teste de replay de eventos antigos

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
