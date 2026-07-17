# ADR-027 — Ciclo de vida e compilação de templates

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** Catalog
- **Classe:** Template lifecycle
- **Issues:** GEO-0209, GEO-1005, GEO-1006, GEO-1303, GEO-1607, GEO-2805, FOUND-0036
- **Depende de:** ADR-025, ADR-026, ADR-032
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **ciclo de vida e compilação de templates**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para ciclo de vida e compilação de templates;
- preservar ownership e limites do escopo Catalog;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Lifecycle e compilação imutável de templates
- Templates mutáveis editados em produção
- Somente arquivos estáticos sem revisão
- Interpolação direta em runtime sem artifact compilado

## Decisão

Templates passam por `DRAFT → REVIEW → APPROVED → DEPRECATED → RETIRED`; compilação produz artefato imutável e validado contra contratos.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Template não executa código arbitrário, não bypassa políticas e não altera silenciosamente roteamento ou quality gates.

## Invariantes e restrições

- Somente template APPROVED pode integrar release produtivo.
- Compilação é determinística para mesmos inputs/versões.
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

- issues: `GEO-0209, GEO-1005, GEO-1006, GEO-1303, GEO-1607, GEO-2805, FOUND-0036`;
- escopo/DDD: `Catalog` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-025, ADR-026, ADR-032;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
