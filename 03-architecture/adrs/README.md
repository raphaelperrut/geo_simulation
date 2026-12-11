# Architecture Decision Records — catálogo definitivo

**Status:** APPROVED / REVALIDATED — Fase D concluída em 2026-07-15  
**Série vigente:** ADR-001 a ADR-087
**Registros:** 87; 86 Accepted; 1 Superseded (ADR-013 por ADR-041).
**Nota:** ADR-077–080 foram adicionados pela Fase G; ADR-081 e ADR-082 são emendas controladas de 2026-09-02; ADR-083 registra a decisão do Owner de 2026-11-15; ADR-084 registra o waiver de revisão humana de 2026-11-16; ADR-085 unifica DataSource/ProviderPolicy no Catalog (2026-11-28); ADR-086 emenda o ADR-021 com coleta física e limpeza manual de prévias (2026-12-07); ADR-087 seleciona o Qwen Image Edit (2026-12-11).

## Regras

1. IDs são permanentes e nunca renumerados, mesmo quando uma decisão é superseded.
2. Um ADR resolve uma decisão material com alternativas e consequências próprias; detalhes operacionais ficam em contratos/runbooks.
3. Estados permitidos: `Proposed`, `Accepted`, `Deprecated`, `Superseded by ADR-NNN`, `Rejected`.
4. Mudança material exige ADR sucessor; edição corretiva que não altera semântica pode atualizar evidência/changelog.
5. Todo ADR informa escopo (`PLATFORM` ou um dos dez Bounded Contexts), classe, issues, dependências, opções, invariantes, rollback, evidências e rastreabilidade.
6. `Depende de` é uma relação de precedência e deve permanecer acíclica; `Supersede / Amends` não integra esse grafo.
7. Nenhum ADR cria requisito funcional novo: ele resolve como implementar requisitos aprovados ou explicita gate arquitetural.
8. Contratos e migrations incompatíveis seguem ADR-048, ADR-038 e ADR-064.

## Critério para abrir ADR

Abrir ADR quando houver escolha de stack/runtime, ownership de dados, boundary, modelo persistente, contrato público, política de compatibilidade, segurança, consistência, execução distribuída, formato canônico, operação ou trade-off com custo de reversão relevante.

Não abrir ADR para refactor local, nome de variável, detalhe reversível de implementação ou configuração temporária sem impacto arquitetural.

## Fluxo

`Proposed → review Owner/Tech Lead + owner do contexto → Accepted/Rejected → implementação → evidência → eventual successor`.

O registro consolidado está em [`../DECISION_REGISTER.md`](../DECISION_REGISTER.md). A revalidação está em [`../../10-audit/PHASE_D_REVALIDATION_REPORT_V2.md`](../../10-audit/PHASE_D_REVALIDATION_REPORT_V2.md).

- [ADR-083 — Governança proporcional para automação](ADR-083-governanca-proporcional-para-automacao.md) — Accepted, 2026-11-15; exceção vmpipe e contagens derivadas.
- [ADR-084 — Waiver formal de revisão humana independente](ADR-084-waiver-formal-de-revisao-humana-independente.md) — Accepted, 2026-11-16; `WAIVED_BY_OWNER_SOLO_DEV` com controles compensatórios.
- [ADR-085 — Modelo único de DataSource e ProviderPolicy no Catalog](ADR-085-modelo-unico-de-datasource-e-providerpolicy-no-catalog.md) — Accepted, 2026-11-28; contrato GEO-0102 2.0.0.
- [ADR-086 — Coleta física e limpeza manual de prévias](ADR-086-coleta-fisica-e-limpeza-manual-de-previas.md) — Accepted, 2026-12-07; emenda ao ADR-021.
- [ADR-087 — Backend Qwen Image Edit](ADR-087-backend-qwen-image-edit.md) — Accepted, 2026-12-11.
