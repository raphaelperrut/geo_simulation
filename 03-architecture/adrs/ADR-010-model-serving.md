# ADR-010 — Workers PyTorch/CUDA com adapters por modelo

- **Status:** Accepted
- **Data:** 2026-07-11
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review (ratificado em 2026-07-15)
- **Escopo:** AI
- **Classe:** AI serving
- **Issues:** GEO-1007, GEO-1202, GEO-1301, GEO-1501, GEO-2903, FOUND-0041
- **Depende de:** ADR-028, ADR-033, ADR-060
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **workers pytorch/cuda com adapters por modelo**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para workers pytorch/cuda com adapters por modelo;
- preservar ownership e limites do escopo AI;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Workers PyTorch/CUDA separados com adapters por modelo
- Carregar pesos no processo da API
- Servidor universal sem contrato por capacidade
- Converter todos os modelos para ONNX antes do MVP

## Decisão

**PyTorch em workers GPU separados, lazy loading e manifestos fixos.**

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Não usar servidor universal nem ONNX como base inicial. Fallback nunca é silencioso e mock é proibido em produção.

## Invariantes e restrições

- API não carrega pesos GPU.
- Fallback de modelo/backend é sempre explícito e auditado.
- qualquer substituição exige ADR sucessor aceito;
- integração deve permanecer atrás de port/adapter quando aplicável;
- testes, migração e rollback são obrigatórios;
- validação de licença e política continua obrigatória quando houver fonte ou modelo externo.

## Migração e rollback

Reverter o adapter e configuração sem alterar contratos de domínio. Mudanças incompatíveis exigem migração explícita e versão de contrato.

Mudança incompatível deve preservar IDs, contratos publicados, lineage, auditoria e dados existentes. Rollback técnico não pode reintroduzir comportamento proibido por policy ou boundary.

## Evidências e validação

- worker isolation e lazy load
- same-manifest replay
- OOM/timeout/fallback explícito

## Rastreabilidade

[GEO-0003@0.3](../../08-delivery/issues/GEO-0003.md) ratifica esta decisão no critério `AC-GEO-0003-FR-06`. O model serving segue os contratos e decisões associados:

- [ADR-028](ADR-028-ai-backend-contract.md) — contrato de backend de IA.
- [ADR-029](ADR-029-capability-registry.md) — registro de capacidades.
- [ADR-030](ADR-030-politica-de-roteamento-de-ia.md) — política de roteamento.
- [ADR-031](ADR-031-execution-plan-imutavel.md) — plano de execução imutável.
- [ADR-032](ADR-032-quality-gate-contract.md) — quality gates.
- [ADR-033](ADR-033-model-manifest-e-imutabilidade-de-checkpoints.md) — manifesto e imutabilidade de checkpoints.

- issues: `GEO-1007, GEO-1202, GEO-1301, GEO-1501, GEO-2903, FOUND-0041`;
- escopo/DDD: `AI` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-028, ADR-033, ADR-060;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
