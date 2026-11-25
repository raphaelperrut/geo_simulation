# ADR-002 — Celery e Redis para jobs assíncronos

- **Status:** Accepted
- **Data:** 2026-07-11
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review (ratificado em 2026-07-15)
- **Escopo:** Processing
- **Classe:** Jobs technology
- **Issues:** GEO-0901, GEO-0902, GEO-0904, GEO-2903, FOUND-0020, FOUND-0022
- **Depende de:** ADR-017, ADR-018, ADR-019, ADR-060
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **celery e redis para jobs assíncronos**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para celery e redis para jobs assíncronos;
- preservar ownership e limites do escopo Processing;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Celery com Redis e filas por workload
- Celery com RabbitMQ desde o MVP
- RQ/ARQ/Dramatiq
- Fila proprietária baseada apenas em tabelas

## Decisão

**Celery + Redis.**

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Filas separadas por workload; retries, timeouts, cancelamento cooperativo e workers CPU/GPU. RabbitMQ fica como opção futura somente mediante evidência.

## Invariantes e restrições

- Redis/Celery não são source of truth do workflow.
- Fila CPU, GPU, exportação, análise e manutenção permanecem isoláveis.
- qualquer substituição exige ADR sucessor aceito;
- integração deve permanecer atrás de port/adapter quando aplicável;
- testes, migração e rollback são obrigatórios;
- validação de licença e política continua obrigatória quando houver fonte ou modelo externo.

## Migração e rollback

Reverter o adapter e configuração sem alterar contratos de domínio. Mudanças incompatíveis exigem migração explícita e versão de contrato.

Mudança incompatível deve preservar IDs, contratos publicados, lineage, auditoria e dados existentes. Rollback técnico não pode reintroduzir comportamento proibido por policy ou boundary.

## Evidências e validação

- E2E enfileirar/retry/cancelar
- isolamento CPU/GPU
- falha do broker sem perda do estado autoritativo

## Rastreabilidade

[GEO-0003@0.3](../../08-delivery/issues/GEO-0003.md) ratifica esta decisão no critério `AC-GEO-0003-FR-05`.

- issues: `GEO-0901, GEO-0902, GEO-0904, GEO-2903, FOUND-0020, FOUND-0022`;
- escopo/DDD: `Processing` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-017, ADR-018, ADR-019, ADR-060;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
