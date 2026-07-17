# ADR-079 — Classes de deploy, SRE, capacidade e error budget

- **Status:** Accepted
- **Data:** 2026-07-16
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** G — CTO Review
- **Escopo:** PLATFORM
- **Classe:** Reliability architecture
- **Issues:** FOUND-0046, FOUND-0047, FOUND-0050, GEO-2602, GEO-2603, GEO-2604, GEO-2903, GEO-3301, GEO-3302, GEO-3303
- **Depende de:** ADR-034, ADR-039, ADR-057, ADR-060, ADR-064, ADR-068, ADR-070
- **Supersede / Amends:** Amends ADR-034, ADR-039, ADR-060, ADR-064 e ADR-068
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

O repositório definia SLO de produção de 99,5% e topologia inicial por Docker Compose, mas não separava formalmente piloto single-host de produção resiliente. Também faltavam error budget, idade de fila e gates integrados de capacidade/DR.

## Drivers

- evitar promessa de produção sobre single point of failure;
- tornar saturação, fila e disponibilidade operáveis;
- preservar adoção incremental sem Kubernetes prematuro;
- conectar SLO, capacidade, custo, backup e rollback.

## Opções avaliadas

- classes de deploy e promoção por evidência
- Compose single-host para toda produção
- Kubernetes obrigatório desde o primeiro commit
- SLO sem topologia ou error budget

## Decisão

Adotar `LOCAL`, `PILOT_SINGLE_HOST`, `PRODUCTION_RESILIENT` e `RESTRICTED`. Compose single-host é limitado a piloto e não recebe SLO de produção. Produção exige failure domains separados, dados duráveis, restore integrado, observabilidade independente, capacidade com headroom e error budget. Kubernetes é uma opção, não requisito nominal; solução equivalente deve provar os mesmos controles.

## Consequências

- elimina contradição entre SLO e topologia;
- produção custa mais que o piloto;
- promoção passa a exigir game day e benchmark;
- operação manual excessiva pode se tornar gatilho para orquestrador.

## Invariantes e restrições

- SLO declarado corresponde à classe implantada;
- banco, objetos e backup não compartilham um único failure domain em produção;
- broker/cache podem ser reconstruídos sem perder estado autoritativo;
- error budget influencia cadência de release;
- fila possui fairness, idade, retry budget e reconciliação.

## Migração e rollback

Promoção preserva containers/contratos e migra estado com rehearsal. Rollback retorna ao artifact/config anterior compatível; não reduz proteção de dados nem apaga auditoria. Downgrade para single-host é somente contingência/piloto, não estado final de produção.

## Evidências e validação

- capacity benchmark e load test;
- game day multi-component;
- restore dentro de RPO/RTO;
- queue/broker loss reconciliation;
- error-budget dashboard e alert drill;
- rollback de app/schema/model/config.

## Rastreabilidade

- padrões: `06-quality/CAPACITY_COST_AND_FINOPS.md` e `06-quality/OPERATIONAL_RESILIENCE_STANDARD.md`;
- relatório: `10-audit/PHASE_G_CTO_REVIEW_REPORT.md`;
- mudança material exige ADR sucessor.

<!-- PHASE_G_V2_ADR079_START -->
## Revalidação da Fase G v2

A promoção é decomposta em A0_EXIT, PILOT_BUILD_START, PILOT_LAUNCH e PRODUCTION. A0 PASS apenas libera decisão de iniciar Sprint 0.1. O piloto requer Sprint 1.12 e controles mínimos; produção requer Sprint 3.5, topologia resiliente, operating model, evidências válidas e aprovação executiva. Fila inclui admission limits, deadlines, overload shedding e priority-inversion tests.
<!-- PHASE_G_V2_ADR079_END -->
