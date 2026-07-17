# ADR-004 — TanStack Query e Zustand

- **Status:** Accepted
- **Data:** 2026-07-11
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review (ratificado em 2026-07-15)
- **Escopo:** PLATFORM
- **Classe:** Frontend state
- **Issues:** GEO-0301, GEO-0305, GEO-0605, GEO-2402, GEO-2407
- **Depende de:** ADR-073
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **tanstack query e zustand**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para tanstack query e zustand;
- preservar ownership e limites do escopo PLATFORM;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- TanStack Query para estado remoto e Zustand para estado local
- Redux Toolkit para todo o estado
- React Context/hooks sem store dedicada
- Estado remoto duplicado em stores locais

## Decisão

**TanStack Query para estado remoto; Zustand para estado local.**

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Redux Toolkit foi descartado no MVP por complexidade não justificada.

## Invariantes e restrições

- Estado remoto autoritativo não é duplicado como verdade local.
- Stores locais não contêm segredo nem persistem dados tenant-scoped sem política.
- qualquer substituição exige ADR sucessor aceito;
- integração deve permanecer atrás de port/adapter quando aplicável;
- testes, migração e rollback são obrigatórios;
- validação de licença e política continua obrigatória quando houver fonte ou modelo externo.

## Migração e rollback

Reverter o adapter e configuração sem alterar contratos de domínio. Mudanças incompatíveis exigem migração explícita e versão de contrato.

Mudança incompatível deve preservar IDs, contratos publicados, lineage, auditoria e dados existentes. Rollback técnico não pode reintroduzir comportamento proibido por policy ou boundary.

## Evidências e validação

- tests de cache/invalidation TanStack Query
- tests de stores Zustand
- E2E refresh/reconnect

## Rastreabilidade

- issues: `GEO-0301, GEO-0305, GEO-0605, GEO-2402, GEO-2407`;
- escopo/DDD: `PLATFORM` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-073;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
