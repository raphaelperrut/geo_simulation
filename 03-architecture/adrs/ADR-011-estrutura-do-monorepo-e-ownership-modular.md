# ADR-011 — Estrutura do monorepo e ownership modular

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** PLATFORM
- **Classe:** Repository structure
- **Issues:** GEO-0001, GEO-3104, FOUND-0001, FOUND-0004, FOUND-0008
- **Depende de:** Nenhum ADR predecessor
- **Supersede / Amends:** Amended by ADR-041
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **estrutura do monorepo e ownership modular**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para estrutura do monorepo e ownership modular;
- preservar ownership e limites do escopo PLATFORM;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Monorepo context-first com composition roots em apps
- Polyrepo por bounded context desde o início
- Monorepo horizontal por camadas compartilhadas
- Aplicação única sem ownership modular

## Decisão

A decisão original adotou apps e pacotes horizontais. A forma efetiva, após ADR-041, mantém os apps como composition roots e organiza o núcleo em `contexts/<context>/{domain,application,adapters,contracts-public,tests}`, com plataforma compartilhada mínima.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- O layout físico passa a expressar fronteiras arquiteturais. Pacotes compartilhados genéricos e diretórios `utils` sem owner são proibidos.

## Invariantes e restrições

- Nenhum diretório genérico compartilhado pode acumular regra sem owner.
- Apps são composition roots; domínio/aplicação residem no contexto owner.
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

- issues: `GEO-0001, GEO-3104, FOUND-0001, FOUND-0004, FOUND-0008`;
- escopo/DDD: `PLATFORM` e `03-architecture/ddd/`;
- decisões relacionadas: nenhum predecessor obrigatório;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
