# ADR-008 — Docker Compose endurecido como primeira implantação

- **Status:** Accepted
- **Data:** 2026-07-11
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review (ratificado em 2026-07-15)
- **Escopo:** PLATFORM
- **Classe:** Deployment
- **Issues:** GEO-3001, GEO-3301, GEO-3303
- **Depende de:** ADR-036, ADR-039
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **docker compose endurecido como primeira implantação**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para docker compose endurecido como primeira implantação;
- preservar ownership e limites do escopo PLATFORM;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Docker Compose endurecido com Traefik
- Kubernetes desde o primeiro deploy
- Scripts manuais em host único
- Processo monolítico sem isolamento de serviços

## Decisão

**Docker Compose + Traefik.**

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Kubernetes só será introduzido por evidência de múltiplos nós, HA, autoscaling ou isolamento operacional.

## Invariantes e restrições

- Produção usa TLS, secrets externos, healthchecks e volumes/backup definidos.
- Compose não é justificativa para acoplar serviços ou dispensar isolamento.
- qualquer substituição exige ADR sucessor aceito;
- integração deve permanecer atrás de port/adapter quando aplicável;
- testes, migração e rollback são obrigatórios;
- validação de licença e política continua obrigatória quando houver fonte ou modelo externo.

## Migração e rollback

Reverter o adapter e configuração sem alterar contratos de domínio. Mudanças incompatíveis exigem migração explícita e versão de contrato.

Mudança incompatível deve preservar IDs, contratos publicados, lineage, auditoria e dados existentes. Rollback técnico não pode reintroduzir comportamento proibido por policy ou boundary.

## Evidências e validação

- compose config validation
- TLS/healthcheck/backup smoke
- rollback de imagem por digest

## Rastreabilidade

- issues: `GEO-3001, GEO-3301, GEO-3303`;
- escopo/DDD: `PLATFORM` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-036, ADR-039, ADR-063, ADR-064;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
