# ADR-013 — Bounded contexts e ownership de dados

- **Status:** Superseded by ADR-041
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** PLATFORM
- **Classe:** Superseded DDD
- **Issues:** GEO-0002, FOUND-0003
- **Depende de:** Nenhum ADR predecessor
- **Supersede / Amends:** Superseded by ADR-041
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A Fase A identificou a necessidade de ownership explícito e propôs 19 contextos candidatos. A Fase C demonstrou que parte da lista representava capabilities técnicas, submódulos ou etapas de processo, não linguagens autônomas. Este registro é mantido apenas para preservar a trilha histórica e indicar formalmente sua substituição pelo ADR-041.

## Drivers

- impedir implementações divergentes para bounded contexts e ownership de dados;
- preservar ownership e limites do escopo PLATFORM;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Manter os 19 contextos candidatos da Fase A
- Consolidar em dez bounded contexts canônicos
- Organizar apenas por camadas técnicas
- Criar um contexto para cada etapa de pipeline

## Decisão

A decisão histórica de owner único permanece válida, porém a lista de contextos e o desenho detalhado são integralmente substituídos pelo ADR-041. Nenhuma implementação nova pode se declarar conforme a este ADR sem também cumprir o sucessor.

## Consequências

- A regra histórica de owner único e proibição de escrita cruzada é preservada.
- A lista de 19 candidatos não pode orientar novos packages, schemas, APIs ou sprints.
- Referências antigas são aliases documentais de migração e devem apontar para o contexto canônico do ADR-041.

## Invariantes e restrições

- Nenhuma nova implementação usa a lista histórica de 19 contextos.
- Owner único e proibição de escrita cross-context permanecem válidos.

## Migração e rollback

Consumers devem adotar os dez contextos canônicos e a matriz `10-audit/PHASE_C_ISSUE_CONTEXT_MATRIX.csv`. Nomes antigos só permanecem como aliases de migração documental e não podem criar novos schemas ou packages.

Mudança incompatível deve preservar IDs, contratos publicados, lineage, auditoria e dados existentes. Rollback técnico não pode reintroduzir comportamento proibido por policy ou boundary.

## Evidências e validação

- architecture/contract tests aplicáveis ao boundary
- fixtures válidas e inválidas quando houver contrato
- revisão independente e rastreabilidade nas matrizes das Fases A–D

## Rastreabilidade

- issues: `GEO-0002, FOUND-0003`;
- escopo/DDD: `PLATFORM` e `03-architecture/ddd/`;
- decisões relacionadas: nenhum predecessor obrigatório;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
