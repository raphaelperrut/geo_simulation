# ADR-017 — Modelo de execução WorkflowRun–Operation–Job–TaskAttempt

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** Processing
- **Classe:** Workflow model
- **Issues:** GEO-0902, FOUND-0019, FOUND-0020
- **Depende de:** ADR-012, ADR-014
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **modelo de execução workflowrun–operation–job–taskattempt**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para modelo de execução workflowrun–operation–job–taskattempt;
- preservar ownership e limites do escopo Processing;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- WorkflowRun–Operation–Job–TaskAttempt
- Entidade Job única para tudo
- Estado específico por endpoint
- Adotar workflow engine externo como domínio do produto

## Decisão

Padronizar execução em quatro níveis: `WorkflowRun` agrega a intenção; `Operation` representa etapa lógica; `Job` representa unidade assíncrona; `TaskAttempt` registra cada tentativa física.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Retries não criam nova intenção de negócio. Progresso, erros, artefatos e custos ficam vinculados ao nível correto.

## Invariantes e restrições

- Cada nível possui ID, owner, estados e timestamps próprios.
- TaskAttempt nunca substitui o estado autoritativo de Job/WorkflowRun.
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

- issues: `GEO-0902, FOUND-0019, FOUND-0020`;
- escopo/DDD: `Processing` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-012, ADR-014;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
