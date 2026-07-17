# ADR-018 — Idempotência, deduplicação e replay seguro

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** Processing
- **Classe:** Reliability
- **Issues:** GEO-0902, GEO-1001, FOUND-0021
- **Depende de:** ADR-017
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **idempotência, deduplicação e replay seguro**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para idempotência, deduplicação e replay seguro;
- preservar ownership e limites do escopo Processing;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Idempotency key + fingerprint + deduplicação
- Confiar em entrega exatamente uma vez
- Deduplicar apenas pelo nome do arquivo
- Tratar duplicidade manualmente

## Decisão

Comandos mutáveis e jobs exigem chave de idempotência, fingerprint de entrada e política de replay; efeitos externos devem ser deduplicáveis.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Retry, redelivery e reprocessamento não podem duplicar artefatos publicados, cobranças, eventos ou mudanças de estado.

## Invariantes e restrições

- Mesma chave em escopo diferente não colide.
- Replay não duplica efeitos externos nem altera Artifact já publicado.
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

- issues: `GEO-0902, GEO-1001, FOUND-0021`;
- escopo/DDD: `Processing` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-017;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
