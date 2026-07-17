# ADR-005 — Terra Draw e canvas raster próprio

- **Status:** Accepted
- **Data:** 2026-07-11
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review (ratificado em 2026-07-15)
- **Escopo:** Editing
- **Classe:** Editing UI
- **Issues:** GEO-0701, GEO-0702, GEO-0703, GEO-0705, GEO-0708, FOUND-0030
- **Depende de:** ADR-001, ADR-023, ADR-046, ADR-047
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **terra draw e canvas raster próprio**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para terra draw e canvas raster próprio;
- preservar ownership e limites do escopo Editing;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Terra Draw para geometria e canvas raster próprio para máscara
- Uma única biblioteca vetorial para todos os tipos de edição
- Canvas proprietário também para vetores
- Edição somente server-side

## Decisão

**Terra Draw + canvas raster próprio.**

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Geometrias vetoriais e máscara raster usam ferramentas distintas, ligadas por transformação tela→mapa→CRS→raster→pixel.

## Invariantes e restrições

- Geometria e máscara compartilham transformação tela→mapa→CRS→raster→pixel testada.
- Edição local nunca sobrescreve o raster-fonte.
- qualquer substituição exige ADR sucessor aceito;
- integração deve permanecer atrás de port/adapter quando aplicável;
- testes, migração e rollback são obrigatórios;
- validação de licença e política continua obrigatória quando houver fonte ou modelo externo.

## Migração e rollback

Reverter o adapter e configuração sem alterar contratos de domínio. Mudanças incompatíveis exigem migração explícita e versão de contrato.

Mudança incompatível deve preservar IDs, contratos publicados, lineage, auditoria e dados existentes. Rollback técnico não pode reintroduzir comportamento proibido por policy ou boundary.

## Evidências e validação

- golden tests de transformação e rasterização
- p95/FPS conforme NFR
- outside-mask invariant

## Rastreabilidade

- issues: `GEO-0701, GEO-0702, GEO-0703, GEO-0705, GEO-0708, FOUND-0030`;
- escopo/DDD: `Editing` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-001, ADR-023, ADR-046, ADR-047;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
