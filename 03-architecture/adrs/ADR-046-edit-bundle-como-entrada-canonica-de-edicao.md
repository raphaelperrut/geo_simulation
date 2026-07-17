# ADR-046 — Edit Bundle como entrada canônica de edição

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** Editing
- **Classe:** Domain contract
- **Issues:** GEO-0104, GEO-0704, GEO-0706, GEO-0707, GEO-1001, GEO-1203
- **Depende de:** ADR-020, ADR-023, ADR-025, ADR-026, ADR-031
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Clean base, AOI, máscara, guidance, referências, prompt e parâmetros apareciam em issues separadas. Sem um bundle canônico, backends poderiam receber combinações incompletas e não reproduzíveis.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- EditBundle imutável materializado antes do roteamento
- Parâmetros soltos enviados diretamente ao backend
- Estado efêmero mantido somente no frontend
- Um único arquivo composto com marcações queimadas na imagem

## Decisão

- Criar `EditBundle` versionado e imutável como entrada semântica de uma solicitação de edição.
- O bundle referencia separadamente: source RasterVersion, clean base/patch, AOI, mask, guidance markup, reference assets, PromptBundle, EditCase/Template versions, CRS/grid, parâmetros e policy snapshot.
- Cada componente material é Artifact separado com hash. Guidance nunca é queimado irreversivelmente no clean base.
- O bundle é validado e fechado antes do AI Router; alterações produzem nova versão/bundle e novo fingerprint.

## Consequências

- Reprodução e auditoria completas.
- Mais artefatos e metadados por solicitação.
- Backends recebem input normalizado.
- Permite comparar variações mantendo a mesma base.

## Invariantes e restrições

- Mask, guidance e clean base permanecem distinguíveis.
- Todas as geometrias/rasterizações compartilham referência geoespacial validada.
- Nenhum backend pode buscar estado adicional invisível no frontend.
- O bundle registra hashes, versões e classificação real/sintético aplicável.

## Migração e rollback

Enquanto o contrato público não existir, o bundle pode ser implementado como documento interno versionado. Qualquer substituição deve manter adaptador de leitura das versões já persistidas.

## Evidências e validação

- JSON Schema do EditBundle antes da implementação
- fixtures válidas/inválidas
- replay com hashes iguais
- teste outside-mask e alinhamento de grade

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
