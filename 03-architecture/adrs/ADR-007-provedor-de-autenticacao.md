# ADR-007 — Keycloak como provedor de identidade

- **Status:** Accepted
- **Data:** 2026-07-11
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review (ratificado em 2026-07-15)
- **Escopo:** Identity
- **Classe:** Identity provider
- **Issues:** GEO-2401, GEO-2502, FOUND-0016
- **Depende de:** Nenhum ADR predecessor
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **keycloak como provedor de identidade**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para keycloak como provedor de identidade;
- preservar ownership e limites do escopo Identity;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Keycloak por OIDC/OAuth 2.0
- Autenticação/JWT proprietária
- IdP SaaS gerenciado como dependência obrigatória
- Credenciais locais sem federação

## Decisão

**Keycloak via OIDC/OAuth 2.0.**

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- FastAPI valida tokens e aplica autorização fina; não emite autenticação proprietária.

## Invariantes e restrições

- Browser usa Authorization Code + PKCE; tokens não são persistidos em localStorage.
- API valida issuer, audience, assinatura, expiração e escopos; autorização fina permanece server-side.
- qualquer substituição exige ADR sucessor aceito;
- integração deve permanecer atrás de port/adapter quando aplicável;
- testes, migração e rollback são obrigatórios;
- validação de licença e política continua obrigatória quando houver fonte ou modelo externo.

## Migração e rollback

Reverter o adapter e configuração sem alterar contratos de domínio. Mudanças incompatíveis exigem migração explícita e versão de contrato.

Mudança incompatível deve preservar IDs, contratos publicados, lineage, auditoria e dados existentes. Rollback técnico não pode reintroduzir comportamento proibido por policy ou boundary.

## Evidências e validação

- OIDC Authorization Code + PKCE E2E
- validação de token/refresh/logout
- negative tests de audience/issuer/expiração

## Rastreabilidade

- issues: `GEO-2401, GEO-2502, FOUND-0016`;
- escopo/DDD: `Identity` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-036, ADR-061;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
