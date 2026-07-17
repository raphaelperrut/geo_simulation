# ADR-022 — COG como formato raster canônico de publicação

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** Raster
- **Classe:** Raster format
- **Issues:** GEO-0502, GEO-1606, GEO-2303, FOUND-0031
- **Depende de:** ADR-020, ADR-023
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **cog como formato raster canônico de publicação**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para cog como formato raster canônico de publicação;
- preservar ownership e limites do escopo Raster;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- COG validado como formato raster publicável
- GeoTIFF comum sem validação de layout
- Tiles XYZ pré-gerados como formato canônico
- Raster armazenado no banco

## Decisão

GeoTIFF interno é permitido durante processamento, mas raster publicável e interoperável deve ser Cloud Optimized GeoTIFF validado.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Tiles serão servidos sob demanda por rio-tiler/TiTiler; pirâmides pré-geradas só com evidência de desempenho.

## Invariantes e restrições

- COG publicável passa validação estrutural e leitura por janela.
- Conversão para COG cria Artifact derivado, sem sobrescrever a fonte.
- qualquer substituição exige ADR sucessor aceito;
- contratos afetados devem permanecer versionados e testáveis;
- implementação deve respeitar ownership, tenancy, proveniência, segurança e rollback;
- requisitos seguem a baseline aprovada da Fase B; nova lacuna deve ser registrada e não pode ser preenchida por suposição.

## Migração e rollback

Revogar por ADR sucessor, mantendo compatibilidade de contratos e plano explícito de migração/retorno. Nenhuma reversão pode apagar lineage, auditoria ou artefatos-fonte.

Mudança incompatível deve preservar IDs, contratos publicados, lineage, auditoria e dados existentes. Rollback técnico não pode reintroduzir comportamento proibido por policy ou boundary.

## Evidências e validação

- architecture/contract tests aplicáveis ao boundary
- fixtures válidas e inválidas quando houver contrato
- revisão independente e rastreabilidade nas matrizes das Fases A–D
- revisão independente do Integrador/Reviewer;
- rastreabilidade em `10-audit/PHASE_A_TRACEABILITY_MATRIX.md`;
- issues fundacionais relacionadas em `08-delivery/issues/FOUND-*.md`.

## Rastreabilidade

- issues: `GEO-0502, GEO-1606, GEO-2303, FOUND-0031`;
- escopo/DDD: `Raster` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-020, ADR-023;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
