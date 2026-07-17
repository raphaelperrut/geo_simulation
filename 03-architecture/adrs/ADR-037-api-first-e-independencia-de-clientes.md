# ADR-037 — API-first e independência de clientes

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** PLATFORM
- **Classe:** API architecture
- **Issues:** GEO-0005, GEO-0207, GEO-3305, FOUND-0006, FOUND-0051
- **Depende de:** ADR-012
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **api-first e independência de clientes**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para api-first e independência de clientes;
- preservar ownership e limites do escopo PLATFORM;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- API-first com OpenAPI e clientes independentes
- Frontend acessando banco/storage diretamente
- Cliente GIS com acesso privilegiado
- Regra de negócio duplicada em cada cliente

## Decisão

FastAPI/OpenAPI é a interface central; web é cliente principal e cliente GIS é consumidor opcional. Regras de negócio não residem exclusivamente na UI.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Contratos públicos são versionados e compatíveis; cliente externo não acessa banco, fila ou storage diretamente.

## Invariantes e restrições

- Nenhum cliente acessa banco, fila ou bucket diretamente como contrato de negócio.
- Regra de negócio permanece em use cases do owner.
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

- issues: `GEO-0005, GEO-0207, GEO-3305, FOUND-0006, FOUND-0051`;
- escopo/DDD: `PLATFORM` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-012;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
