# ADR-031 — Execution Plan imutável

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** Processing
- **Classe:** Execution planning
- **Issues:** GEO-0902, GEO-1001, GEO-1005, GEO-1006, FOUND-0040
- **Depende de:** ADR-017, ADR-018, ADR-020, ADR-025, ADR-030, ADR-032, ADR-033
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **execution plan imutável**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para execution plan imutável;
- preservar ownership e limites do escopo Processing;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- ExecutionPlan imutável antes do dispatch
- Plano montado dinamicamente e não persistido
- Encadear jobs diretamente na API
- Plano mutável durante a execução

## Decisão

Antes da execução, o sistema materializa `ExecutionPlan` com operações, dependências, recursos, backend/modelo, parâmetros, políticas, gates e artefatos esperados.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Mudança material após planejamento cria nova versão do plano e nova decisão auditável.

## Invariantes e restrições

- ExecutionPlan não muda depois do início; compensação cria eventos/estado novos.
- Toda operação prevista declara inputs, outputs, recursos e gates.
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

- issues: `GEO-0902, GEO-1001, GEO-1005, GEO-1006, FOUND-0040`;
- escopo/DDD: `Processing` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-017, ADR-018, ADR-020, ADR-025, ADR-030, ADR-032, ADR-033;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
