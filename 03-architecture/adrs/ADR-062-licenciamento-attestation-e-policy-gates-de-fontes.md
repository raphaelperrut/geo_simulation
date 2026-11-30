# ADR-062 — Licenciamento, attestation e policy gates de fontes

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** Catalog
- **Classe:** Legal / policy
- **Issues:** GEO-0102, GEO-0103, GEO-0401, GEO-0402, GEO-0403, GEO-2801, GEO-2802, GEO-2804
- **Depende de:** ADR-009, ADR-015, ADR-024, ADR-049
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

ProviderPolicy existia, mas a decisão definitiva precisava fixar default deny, matriz de ações, attestation versionada e snapshot de política em cada execução/exportação.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Policy versionada server-side + attestation
- Termos apenas na UI
- Permitir tudo salvo bloqueio específico
- Inferir direito de uso pelo tipo de URL

## Decisão

- Catalog owns ProviderPolicy e LicenseAttestation versionados. Para cada provider/source, a matriz decide `view`, `capture`, `process`, `retain`, `export`, `publish` e `train` separadamente.
- Estado desconhecido é default deny para ação material. UI informa, mas enforcement é server-side em registro, execução, exportação e publicação.
- Attestation registra usuário/organização, policy version, termos apresentados, propósito, timestamp e validade; não amplia permissões além da policy.
- ExecutionPlan, EditBundle, Artifact e audit referenciam o snapshot/version da policy aplicada. Mudança de termos cria nova versão e pode bloquear novas ações sem reescrever o passado.
- Google Satellite permanece view-only na baseline até decisão jurídica/técnica específica.

## Consequências

- Conformidade demonstrável.
- Mais gates e estados bloqueados.
- Mudança de provider é controlável.
- Exportação não herda automaticamente permissão de visualização.

## Invariantes e restrições

- View não implica capture/process/export.
- Attestation não substitui policy.
- Policy desconhecida falha fechada.
- Backend/modelo não contorna restrição da fonte.

## Migração e rollback

Policy anterior permanece para explicar decisões históricas, mas novas ações usam a versão vigente. Relaxamento/restrição exige aprovação e changelog.

## Evidências e validação

- policy matrix tests
- E2E Google view-only
- expired attestation
- policy-version replay
- export denial audit

## Changelog

- data: 2026-11-30
- motivo: exceção do dono para Google Satellite via URL mt1 não oficial
- autor: dono (@raphaelperrut)
- invariante mantido: aceite/attestation NUNCA amplia política; só satisfaz o pré-requisito de capacidades já concedidas pela política.
- exceção: nova versão v2 da ProviderPolicy do Google com `owner_exception=true` e `required_attestation` obrigatório; `owner_exception` nunca implica `default_decision=ALLOW`. A v1 permanece para decisões históricas.
- matriz v2: `can_view` ALLOW; `can_cache_temporarily` ALLOW (TTL curto, descarte forçado); `can_use_for_inference` e `can_create_derivative` ALLOW somente com aceite válido (REQUIRE_ATTESTATION sem aceite); `can_persist_source_pixels`, `can_export_composite` e `can_export_source_pixels` DENY sempre.
- a exceção é decisão de política e não relaxa a validação de URL/fonte.
- risco de termos de uso do provedor: assumido pelo dono.
- `owner_exception` é campo exclusivo do domínio Python (ADR-085); contrato público e schema permanecem inalterados.
- ajuste do dono (2026-11-30): todas as categorias do catálogo (Google, serviço de tiles custom, mosaico local, fonte pública, fonte do usuário) usam a matriz v2; `owner_exception=true` só no Google. O escopo do aceite é o campo exclusivo do domínio `attestation_gated_capabilities` (inferência e derivado); `owner_exception` não altera esse escopo.
- `license_text_hash` dos termos internos é SHA-256 sem chave (hex minúsculo, 64) do texto UTF-8; hash nulo, malformado ou divergente é inválido (fail-closed).
- ajuste do dono (2026-11-30, GEO-0403/GEO-2801): `USER_OWNED_SOURCE` e `LOCAL_MOSAIC` permitem `can_persist_source_pixels` sem aceite. O aceite continua restrito à inferência e à criação de derivados.

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
