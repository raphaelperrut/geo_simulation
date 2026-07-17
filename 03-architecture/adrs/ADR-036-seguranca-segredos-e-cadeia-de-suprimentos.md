# ADR-036 — Segurança, segredos e cadeia de suprimentos

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** PLATFORM
- **Classe:** Security
- **Issues:** GEO-2801, GEO-3101, GEO-3102, GEO-3103, GEO-3105, FOUND-0048, FOUND-0049
- **Depende de:** Nenhum ADR predecessor
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **segurança, segredos e cadeia de suprimentos**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para segurança, segredos e cadeia de suprimentos;
- preservar ownership e limites do escopo PLATFORM;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Segredos externos, dependências fixadas, SBOM e scanning
- Segredos em arquivos versionados
- Dependências/imagens flutuantes
- Artefatos/modelos sem verificação

## Decisão

Segredos ficam fora do repositório; imagens e dependências são fixadas, escaneadas e verificadas; uploads e modelos passam por validação; privilégios de runtime são mínimos.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- SBOM, verificação de licença, scanning e resposta a vulnerabilidade entram nos gates de release.

## Invariantes e restrições

- Produção falha fechada se mock/fake estiver ativo no fluxo principal.
- Imagem, pacote e modelo usados em release possuem provenance/SBOM/hash.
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

- issues: `GEO-2801, GEO-3101, GEO-3102, GEO-3103, GEO-3105, FOUND-0048, FOUND-0049`;
- escopo/DDD: `PLATFORM` e `03-architecture/ddd/`;
- decisões relacionadas: nenhum predecessor obrigatório;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
