# ADR-023 — Contrato de referência geoespacial e semântica de grade

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** Raster
- **Classe:** Geospatial contract
- **Issues:** GEO-0503, GEO-0506, GEO-0507, GEO-1304, GEO-2004, GEO-2101, FOUND-0029, FOUND-0030
- **Depende de:** ADR-012
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **contrato de referência geoespacial e semântica de grade**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para contrato de referência geoespacial e semântica de grade;
- preservar ownership e limites do escopo Raster;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Contrato geoespacial explícito e completo
- Apenas código EPSG
- Confiar nos metadados implícitos do arquivo
- Converter silenciosamente tudo para EPSG:3857

## Decisão

CRS, eixo, transform afim, shape, bounds, resolução, nodata, dtype, orientação, pixel-is-area/pixel-is-point e alinhamento de grade são dados obrigatórios e validados.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Conversões tela↔mapa↔CRS↔raster↔pixel devem ser centralizadas e testadas com fixtures conhecidas.

## Invariantes e restrições

- Eixo, unidade, pixel semantics e grade nunca são inferidos silenciosamente.
- EPSG:3857 é CRS de visualização, não CRS universal de análise/armazenamento.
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

- issues: `GEO-0503, GEO-0506, GEO-0507, GEO-1304, GEO-2004, GEO-2101, FOUND-0029, FOUND-0030`;
- escopo/DDD: `Raster` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-012;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
