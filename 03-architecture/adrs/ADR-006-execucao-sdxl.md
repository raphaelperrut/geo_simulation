# ADR-006 — Diffusers como runtime SDXL/ControlNet

- **Status:** Accepted
- **Data:** 2026-07-11
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review (ratificado em 2026-07-15)
- **Escopo:** AI
- **Classe:** AI runtime
- **Issues:** GEO-1301, GEO-1302, GEO-1303, GEO-1304
- **Depende de:** ADR-028, ADR-033, ADR-070
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **diffusers como runtime sdxl/controlnet**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para diffusers como runtime sdxl/controlnet;
- preservar ownership e limites do escopo AI;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Hugging Face Diffusers como runtime produtivo
- ComfyUI como runtime universal de produção
- Pipeline PyTorch proprietário por modelo
- ONNX Runtime como baseline inicial

## Decisão

**Hugging Face Diffusers.**

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- ComfyUI permanece ferramenta de prototipagem/benchmark, não dependência produtiva.

## Invariantes e restrições

- Checkpoint/runtime seguem ModelManifest aprovado.
- ComfyUI não integra o caminho produtivo sem ADR sucessor.
- qualquer substituição exige ADR sucessor aceito;
- integração deve permanecer atrás de port/adapter quando aplicável;
- testes, migração e rollback são obrigatórios;
- validação de licença e política continua obrigatória quando houver fonte ou modelo externo.

## Migração e rollback

Reverter o adapter e configuração sem alterar contratos de domínio. Mudanças incompatíveis exigem migração explícita e versão de contrato.

Mudança incompatível deve preservar IDs, contratos publicados, lineage, auditoria e dados existentes. Rollback técnico não pode reintroduzir comportamento proibido por policy ou boundary.

## Evidências e validação

- smoke Diffusers/SDXL/ControlNet
- manifest/hash/license gate
- benchmark VRAM/latência/qualidade

## Rastreabilidade

- issues: `GEO-1301, GEO-1302, GEO-1303, GEO-1304`;
- escopo/DDD: `AI` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-028, ADR-033, ADR-070;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
