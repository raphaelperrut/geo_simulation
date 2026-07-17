# ADR-015 — Autorização contextual e menor privilégio

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** Identity
- **Classe:** Authorization
- **Issues:** GEO-0403, GEO-2502, GEO-2802, FOUND-0016
- **Depende de:** ADR-007, ADR-009, ADR-014, ADR-041
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **autorização contextual e menor privilégio**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para autorização contextual e menor privilégio;
- preservar ownership e limites do escopo Identity;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- RBAC combinado com atributos/contexto e policy gates
- RBAC global por papel apenas
- Autorização somente no frontend
- Regras específicas e duplicadas por endpoint

## Decisão

Combinar papéis do Keycloak com escopo de tenant, organização, projeto, propriedade do recurso, política da fonte e capacidade solicitada.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- RBAC isolado é insuficiente. Toda decisão sensível deve ser aplicada server-side e auditável.

## Invariantes e restrições

- Negação prevalece quando policy/fonte/classificação bloqueia a operação.
- UI não é boundary de segurança.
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

- issues: `GEO-0403, GEO-2502, GEO-2802, FOUND-0016`;
- escopo/DDD: `Identity` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-007, ADR-009, ADR-014, ADR-041;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
