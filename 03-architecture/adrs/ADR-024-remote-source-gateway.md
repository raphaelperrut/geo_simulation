# ADR-024 — Remote Source Gateway

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** Catalog
- **Classe:** External integration
- **Issues:** GEO-0304, GEO-2906, GEO-3202, FOUND-0032, FOUND-0033
- **Depende de:** ADR-009, ADR-015, ADR-023, ADR-036
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **remote source gateway**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para remote source gateway;
- preservar ownership e limites do escopo Catalog;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Remote Source Gateway com ACL/policy
- Acesso direto de cada feature ao provider
- Proxy genérico de URLs fornecidas pelo usuário
- Baixar e persistir toda fonte antes de descobrir metadados

## Decisão

Toda fonte remota WMS/WMTS/XYZ/HTTP/STAC ou equivalente é acessada por gateway que separa descoberta, autorização, leitura, cache, captura e persistência.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- A visualização não concede permissão para retenção, edição ou exportação. O gateway aplica `ProviderPolicy` antes de cada capacidade.

## Invariantes e restrições

- Gateway bloqueia SSRF, redes internas, redirects inseguros e payloads acima do budget.
- Credenciais do provider nunca chegam ao cliente.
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

- issues: `GEO-0304, GEO-2906, GEO-3202, FOUND-0032, FOUND-0033`;
- escopo/DDD: `Catalog` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-009, ADR-015, ADR-023, ADR-036;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
