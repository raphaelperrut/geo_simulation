# ADR-020 — Artifact Contract, imutabilidade e lineage

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** A — Architecture Review
- **Escopo:** Storage
- **Classe:** Artifact model
- **Issues:** GEO-0206, GEO-0903, GEO-2304, GEO-2305, FOUND-0023, FOUND-0025
- **Depende de:** ADR-014, ADR-017
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline do produto exige uma decisão única para **artifact contract, imutabilidade e lineage**. Sem esse registro, equipes poderiam adotar alternativas incompatíveis, duplicar adapters, quebrar ownership ou introduzir comportamento não reproduzível. A decisão abaixo consolida a escolha já aprovada nas Fases A–C e foi normalizada documentalmente na revalidação da Fase D, sem mudança de semântica.

## Drivers

- impedir implementações divergentes para artifact contract, imutabilidade e lineage;
- preservar ownership e limites do escopo Storage;
- manter contratos, dados e evidências versionáveis e testáveis;
- permitir substituição futura por adapter/ADR sucessor, com migração e rollback explícitos.

## Opções avaliadas

- Artifact imutável com URI, hash e lineage
- Arquivos mutáveis referenciados por path
- Bytes grandes no banco relacional
- URIs livres sem registro autoritativo

## Decisão

Todo arquivo ou payload material produzido é um `Artifact` imutável, endereçado por URI controlada, hash SHA-256, media type, tamanho, owner, proveniência, classificação real/sintético e metadados geoespaciais quando aplicável.

A escolha é normativa para a baseline atual. Detalhes de implementação permanecem atrás dos boundaries, ports e contratos do owner; qualquer mudança material exige ADR sucessor.

## Consequências

- Atualizações geram novo artefato e relação de lineage; não se sobrescreve ativo-fonte nem saída publicada.

## Invariantes e restrições

- Artifact publicado não é alterado in-place.
- Lineage e hashes sobrevivem a rollback e offboarding conforme policy.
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

- issues: `GEO-0206, GEO-0903, GEO-2304, GEO-2305, FOUND-0023, FOUND-0025`;
- escopo/DDD: `Storage` e `03-architecture/ddd/`;
- decisões relacionadas: ADR-014, ADR-017;
- matrizes normativas: `10-audit/PHASE_D_ADR_MATRIX.csv` e `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
