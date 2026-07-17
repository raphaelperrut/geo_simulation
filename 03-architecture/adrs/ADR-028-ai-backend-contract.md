# ADR-028 — AI Backend Contract

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** AI
- **Classe:** AI contract
- **Issues:** GEO-0105, GEO-0801, GEO-1001, GEO-1101, GEO-1202, GEO-1301, GEO-1401, GEO-1502, FOUND-0037
- **Depende de:** ADR-020, ADR-023, ADR-035
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **ai backend contract**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para ai backend contract;
- preservar ownership e limites do escopo AI;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- AI Backend Contract comum
- Interface específica por modelo
- ComfyUI como contrato universal
- Chamadas diretas a bibliotecas dentro dos use cases

## Decisão

Todos os backends implementam contrato comum de descrição de capacidades, validação de input, estimativa, preparação, execução, progresso, cancelamento, resultado normalizado e diagnóstico.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Detalhes de Qwen, SAM, LaMa, SDXL, PowerPaint ou modelos futuros permanecem nos adapters.

## Invariantes e restrições

- Backend não recebe acesso direto a tabelas de outros contextos.
- Erro, progresso, cancelamento e resultado seguem contratos comuns.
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

- issues: `GEO-0105, GEO-0801, GEO-1001, GEO-1101, GEO-1202, GEO-1301, GEO-1401, GEO-1502, FOUND-0037`;
- escopo/DDD: `AI` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-020, ADR-023, ADR-035;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
