# ADR-033 — Model Manifest e imutabilidade de checkpoints

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** AI
- **Classe:** Model governance
- **Issues:** GEO-1007, GEO-1201, GEO-1202, GEO-1301, GEO-1401, GEO-1502, FOUND-0041
- **Depende de:** ADR-020, ADR-028, ADR-036
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **model manifest e imutabilidade de checkpoints**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para model manifest e imutabilidade de checkpoints;
- preservar ownership e limites do escopo AI;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- ModelManifest com hash/licença/runtime
- Checkpoint identificado apenas pelo filename
- Baixar tag latest em produção
- Registry com tags mutáveis sem digest

## Decisão

Cada modelo executável exige manifesto com nome, revisão, origem, hash, licença, pesos, runtime, precisão, VRAM, capacidades, limitações, dataset/benchmark conhecido e status de aprovação.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Tags flutuantes, downloads implícitos e troca silenciosa de checkpoint são proibidos.

## Invariantes e restrições

- Checkpoint sem hash/licença/status aprovado não executa em release.
- Tag ou nome amigável nunca substitui digest.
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

- issues: `GEO-1007, GEO-1201, GEO-1202, GEO-1301, GEO-1401, GEO-1502, FOUND-0041`;
- escopo/DDD: `AI` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-020, ADR-028, ADR-036;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
