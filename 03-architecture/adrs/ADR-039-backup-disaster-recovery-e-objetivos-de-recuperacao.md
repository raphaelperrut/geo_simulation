# ADR-039 — Backup, disaster recovery e objetivos de recuperação

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** Storage
- **Classe:** Resilience
- **Issues:** GEO-3302, GEO-3303, FOUND-0050
- **Depende de:** ADR-003, ADR-020, ADR-021, ADR-043, ADR-061
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **backup, disaster recovery e objetivos de recuperação**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para backup, disaster recovery e objetivos de recuperação;
- preservar ownership e limites do escopo Storage;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Backup e restore integrado e testado
- Backup apenas do banco
- Backup apenas do object storage
- Snapshots sem exercício de restauração

## Decisão

Backup e restore devem cobrir PostgreSQL/PostGIS, objetos, configurações, manifests, chaves e metadados; RPO/RTO serão definidos na Fase B e testados antes de produção.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Backup sem teste de restauração não conta como controle; objetos e banco precisam de consistência recuperável.

## Invariantes e restrições

- Backup sem restore testado não conta como controle.
- RPO/RTO cobrem banco, objetos, configurações, manifests e chaves.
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

- issues: `GEO-3302, GEO-3303, FOUND-0050`;
- escopo/DDD: `Storage` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-003, ADR-020, ADR-021, ADR-043, ADR-061;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
