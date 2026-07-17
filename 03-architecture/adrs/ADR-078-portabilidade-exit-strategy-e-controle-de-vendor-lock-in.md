# ADR-078 — Portabilidade, exit strategy e controle de vendor lock-in

- **Status:** Accepted
- **Data:** 2026-07-16
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** G — CTO Review
- **Escopo:** PLATFORM
- **Classe:** Portability architecture
- **Issues:** FOUND-0038, FOUND-0041, FOUND-0051, GEO-3301, GEO-3305
- **Depende de:** ADR-012, ADR-020, ADR-028, ADR-037, ADR-048, ADR-069, ADR-071
- **Supersede / Amends:** Amends ADR-008, ADR-010 e ADR-040
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A stack majoritariamente open source reduz lock-in comercial, porém persistem lock-ins de formato, API, runtime CUDA, identidade, operação, conhecimento e licenciamento. Não havia teste de saída consolidado.

## Drivers

- preservar dados, identidade, artefatos, modelos e histórico fora do provider atual;
- manter transportes e runtimes atrás de contratos;
- detectar dependências pessoais ou não versionadas;
- quantificar custo e tempo de saída.

## Opções avaliadas

- portabilidade testada por componente crítico
- confiar apenas em open source
- abstrair todos os componentes antecipadamente
- aceitar lock-in sem registro

## Decisão

Adotar a matriz e o exit rehearsal de `06-quality/VENDOR_PORTABILITY_AND_EXIT.md`. A abstração é proporcional: contratos estáveis e formatos abertos nas bordas; não criar camada genérica sem caso de substituição. Componentes críticos devem demonstrar export, reconstrução, reconciliação e rollback.

## Consequências

- menor risco de aprisionamento e descontinuidade;
- custo periódico de rehearsal;
- adapters não eliminam diferenças semânticas;
- alguns lock-ins podem ser aceitos explicitamente quando benefício superar custo.

## Invariantes e restrições

- broker/cache não contém estado autoritativo exclusivo;
- objetos são verificáveis por hash e manifest;
- identidade possui modelo canônico independente do IdP;
- modelo/checkpoint/licença/runtime são exportáveis e versionados;
- dependência crítica sem owner/contrato/fallback é bloqueante.

## Migração e rollback

Migrações usam dual-run, export/import, comparação e cutover reversível quando possível. A origem só é desativada após reconciliação. Evidência histórica não é apagada.

## Evidências e validação

- portability matrix completa;
- exit rehearsal em ambiente limpo;
- contagem/hash/authorization comparison;
- build e deploy fora do fornecedor principal;
- registro de RTO, perda e custo de migração.

## Rastreabilidade

- padrão: `06-quality/VENDOR_PORTABILITY_AND_EXIT.md`;
- relatório: `10-audit/PHASE_G_CTO_REVIEW_REPORT.md`;
- mudança material exige ADR sucessor.

<!-- PHASE_G_V2_ADR078_START -->
## Revalidação da Fase G v2

O registro concreto `PHASE_G_CRITICAL_DEPENDENCY_REGISTER.csv` torna obrigatórios owner, pin/hash, export contract, fallback e exit test por dependência crítica. Registro sem rehearsal permanece risco aceito e não sustenta claim de baixo lock-in.
<!-- PHASE_G_V2_ADR078_END -->
