# ADR-003 — API S3 com MinIO local

- **Status:** Accepted
- **Data:** 2026-07-11
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review (ratificado em 2026-07-15)
- **Escopo:** Storage
- **Classe:** Storage technology
- **Issues:** GEO-0903, GEO-2305, GEO-2905, FOUND-0023, FOUND-0025
- **Depende de:** ADR-020, ADR-021
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **api s3 com minio local**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para api s3 com minio local;
- preservar ownership e limites do escopo Storage;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Contrato S3 com MinIO no ambiente local
- Filesystem compartilhado como storage primário
- Blobs no PostgreSQL/PostGIS
- SDK específico de um único provedor cloud

## Decisão

**Contrato S3; MinIO no desenvolvimento/local.**

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Ativos binários ficam fora do PostgreSQL. Fonte imutável, derivados versionados e hashes SHA-256.

## Invariantes e restrições

- Nomes fornecidos pelo usuário não formam object keys.
- Objeto finalizado é verificado por hash e referenciado por Artifact.
- qualquer substituição exige ADR sucessor aceito;
- integração deve permanecer atrás de port/adapter quando aplicável;
- testes, migração e rollback são obrigatórios;
- validação de licença e política continua obrigatória quando houver fonte ou modelo externo.

## Migração e rollback

Reverter o adapter e configuração sem alterar contratos de domínio. Mudanças incompatíveis exigem migração explícita e versão de contrato.

Mudança incompatível deve preservar IDs, contratos publicados, lineage, auditoria e dados existentes. Rollback técnico não pode reintroduzir comportamento proibido por policy ou boundary.

## Evidências e validação

- contract tests S3/MinIO
- hash e multipart
- reconciliação banco↔objetos

## Rastreabilidade

[GEO-0003@0.3](../../08-delivery/issues/GEO-0003.md) ratifica esta decisão no critério `AC-GEO-0003-FR-04`.

- issues: `GEO-0903, GEO-2305, GEO-2905, FOUND-0023, FOUND-0025`;
- escopo/DDD: `Storage` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-020, ADR-021;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
