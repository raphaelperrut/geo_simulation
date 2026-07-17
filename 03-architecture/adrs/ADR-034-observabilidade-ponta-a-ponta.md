# ADR-034 — Observabilidade ponta a ponta

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** Processing
- **Classe:** Observability
- **Issues:** GEO-2601, GEO-2602, GEO-2603, GEO-2604, FOUND-0026, FOUND-0045, FOUND-0046, FOUND-0047
- **Depende de:** ADR-016, ADR-017, ADR-035
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **observabilidade ponta a ponta**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para observabilidade ponta a ponta;
- preservar ownership e limites do escopo Processing;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- OpenTelemetry + logs/métricas/traces correlacionados
- Somente logs textuais
- Somente métricas agregadas
- Agente proprietário sem IDs de domínio

## Decisão

Propagar `correlation_id`, `trace_id`, `workflow_run_id`, `operation_id`, `job_id`, `task_attempt_id`, tenant e projeto em logs, métricas e traces, com regras de minimização de dados.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Toda execução deve ser diagnosticável sem depender de logs locais efêmeros.

## Invariantes e restrições

- IDs de correlação são propagados em bordas assíncronas.
- Telemetria não registra segredo, token ou conteúdo sensível por padrão.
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

- issues: `GEO-2601, GEO-2602, GEO-2603, GEO-2604, FOUND-0026, FOUND-0045, FOUND-0046, FOUND-0047`;
- escopo/DDD: `Processing` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-016, ADR-017, ADR-035;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
