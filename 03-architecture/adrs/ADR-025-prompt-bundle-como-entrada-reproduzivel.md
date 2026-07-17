# ADR-025 — Prompt Bundle como entrada reproduzível

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** AI
- **Classe:** AI input contract
- **Issues:** GEO-0107, GEO-0706, GEO-0707, GEO-1203, GEO-2403, GEO-2406, FOUND-0034
- **Depende de:** ADR-020, ADR-023
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **prompt bundle como entrada reproduzível**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para prompt bundle como entrada reproduzível;
- preservar ownership e limites do escopo AI;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- PromptBundle versionado e imutável
- String de prompt solta
- Template mutável resolvido somente em runtime
- Payload opaco específico de cada modelo

## Decisão

A entrada textual de IA é um `PromptBundle` versionado contendo instrução original, prompt compilado, negative prompt, locale, parâmetros, referências, máscara/guidance, template e hashes.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Prompt efetivamente executado deve ser preservado; alterações de compilação geram nova versão.

## Invariantes e restrições

- Prompt compilado, template, parâmetros e referências são identificados por versão/hash.
- Prompt bruto não autoriza operação proibida por policy.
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

- issues: `GEO-0107, GEO-0706, GEO-0707, GEO-1203, GEO-2403, GEO-2406, FOUND-0034`;
- escopo/DDD: `AI` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-020, ADR-023;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
