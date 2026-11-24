# ADR-009 — Adapter e gate de política por fonte

- **Status:** Accepted
- **Data:** 2026-07-11
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review (ratificado em 2026-07-15)
- **Escopo:** Catalog
- **Classe:** Provider policy
- **Issues:** GEO-0303, GEO-0401, GEO-0402, GEO-0403, GEO-0404, GEO-2801, GEO-2802, FOUND-0032
- **Depende de:** Nenhum ADR predecessor
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **adapter e gate de política por fonte**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para adapter e gate de política por fonte;
- preservar ownership e limites do escopo Catalog;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Adapter e ProviderPolicy por fonte/operação
- Assumir que visualização autoriza captura e edição
- Bloquear toda fonte externa
- Persistir qualquer tile recebido sem attestation

## Decisão

**Google Satellite não é tratado como ativo livre para captura/processamento/exportação.**

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- A disponibilidade visual no mapa não autoriza retenção ou edição. Cada operação exige política versionada e validação jurídica/técnica.

## Invariantes e restrições

- View, capture, process, retain, export, publish e train são permissões independentes.
- Ausência de attestation válida falha fechada.
- qualquer substituição exige ADR sucessor aceito;
- integração deve permanecer atrás de port/adapter quando aplicável;
- testes, migração e rollback são obrigatórios;
- validação de licença e política continua obrigatória quando houver fonte ou modelo externo.

## Migração e rollback

Reverter o adapter e configuração sem alterar contratos de domínio. Mudanças incompatíveis exigem migração explícita e versão de contrato.

Mudança incompatível deve preservar IDs, contratos publicados, lineage, auditoria e dados existentes. Rollback técnico não pode reintroduzir comportamento proibido por policy ou boundary.

## Evidências e validação

- matriz ProviderPolicy por operação
- testes fail-closed
- evidência jurídica/técnica versionada

## Rastreabilidade

[GEO-0003@0.3](../../08-delivery/issues/GEO-0003.md) ratifica esta decisão no critério `AC-GEO-0003-FR-03`.

- issues: `GEO-0303, GEO-0401, GEO-0402, GEO-0403, GEO-0404, GEO-2801, GEO-2802, FOUND-0032`;
- escopo/DDD: `Catalog` e `03-architecture/ddd/`;
- decisões relacionadas: nenhum predecessor obrigatório;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
