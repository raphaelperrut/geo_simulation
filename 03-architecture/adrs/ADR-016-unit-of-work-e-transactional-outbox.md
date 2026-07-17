# ADR-016 — Unit of Work e Transactional Outbox

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** Processing
- **Classe:** Consistency
- **Issues:** FOUND-0017, FOUND-0018, FOUND-0026, FOUND-0027
- **Depende de:** ADR-012, ADR-014, ADR-038
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **unit of work e transactional outbox**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para unit of work e transactional outbox;
- preservar ownership e limites do escopo Processing;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Unit of Work + Transactional Outbox
- Publicar evento depois do commit sem outbox
- Transação distribuída entre banco/fila/storage
- Polling periódico de tabelas sem unidade transacional

## Decisão

Casos de uso mutáveis usam `UnitOfWork`; eventos de integração são gravados no mesmo commit por `TransactionalOutbox` e publicados por dispatcher idempotente.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- É proibido persistir estado de negócio e publicar evento em transações independentes sem reconciliação.

## Invariantes e restrições

- Evento de integração só é publicável após commit autoritativo.
- Dispatcher e consumer são idempotentes e reconciliáveis.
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

- issues: `FOUND-0017, FOUND-0018, FOUND-0026, FOUND-0027`;
- escopo/DDD: `Processing` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-012, ADR-014, ADR-038;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
