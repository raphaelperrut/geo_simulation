# ADR-038 — Ownership de schema e disciplina de migrations

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** PLATFORM
- **Classe:** Data governance
- **Issues:** GEO-0202, GEO-0203, FOUND-0007, FOUND-0027
- **Depende de:** ADR-011, ADR-012
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **ownership de schema e disciplina de migrations**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para ownership de schema e disciplina de migrations;
- preservar ownership e limites do escopo PLATFORM;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Migrations owned por contexto com expand/contract
- Migration global irrestrita
- Auto-create schema do ORM em produção
- SQL manual sem versão/review

## Decisão

Cada bounded context possui owner de tabelas e migrations; alterações destrutivas usam expand/contract, backfill verificável e rollback/documentação.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Migrations não podem depender de ordem implícita entre agentes nem escrever em tabelas de outro contexto sem decisão explícita.

## Invariantes e restrições

- Um contexto não executa migration destrutiva sobre schema alheio.
- Mudança incompatível usa expand/backfill/contract com verificação.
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

- issues: `GEO-0202, GEO-0203, FOUND-0007, FOUND-0027`;
- escopo/DDD: `PLATFORM` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-011, ADR-012;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
