# ADR-077 — FinOps, TCO, unit economics e gates de investimento

- **Status:** Accepted
- **Data:** 2026-07-16
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** G — CTO Review
- **Escopo:** PLATFORM
- **Classe:** Financial architecture
- **Issues:** GEO-2503, GEO-2903, GEO-2904, GEO-3301, GEO-3304
- **Depende de:** ADR-020, ADR-060, ADR-068, ADR-070
- **Supersede / Amends:** Amends ADR-060, ADR-068 e ADR-070
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Quotas e usage ledger limitavam recursos, mas não havia modelo normativo que convertesse consumo em TCO, custo marginal e decisão de investimento. Sem isso, a plataforma poderia escalar tecnicamente e ainda ser economicamente inviável.

## Drivers

- tornar custo mensurável por tenant, workload, backend e artefato;
- impedir orçamento aberto de GPU, storage, egress e retenção;
- separar estimativa planejada, preço contratado e custo observado;
- bloquear produção quando custo unitário e capacidade financeira forem desconhecidos.

## Opções avaliadas

- FinOps baseado em usage ledger e custos calibrados
- controlar apenas quota técnica
- rateio fixo sem medição
- otimizar custo somente após produção

## Decisão

Adotar o modelo em `06-quality/CAPACITY_COST_AND_FINOPS.md`. Processing registra consumo técnico; a plataforma de FinOps projeta custo sem assumir ownership de negócio. Todo release de backend/modelo publica custo/MPx e custo/job junto de latência, qualidade e falha. Produção exige preços reais, benchmark e teto aprovado.

## Consequências

- investimentos e otimizações passam a ter base comparável;
- telemetria e atribuição aumentam complexidade;
- custo de outputs rejeitados e retries fica visível;
- preço comercial, se houver, permanece decisão de produto/negócio separada.

## Invariantes e restrições

- custo não altera o ledger autoritativo de uso;
- custo estimado e realizado são distinguíveis;
- retry idempotente não duplica cobrança de intenção;
- custo desconhecido não é representado como zero;
- dados financeiros sensíveis têm acesso e retenção próprios.

## Migração e rollback

A introdução é aditiva: eventos/ledger ganham projeções de custo versionadas. Mudança de fórmula preserva versão anterior e recomputa apenas projeções, nunca histórico bruto de uso. Rollback desativa a projeção sem apagar medições.

## Evidências e validação

- golden cases de cálculo;
- reconciliação usage→invoice/contrato;
- benchmark de custo por workload;
- alertas de budget e anomalia;
- revisão financeira independente.

## Rastreabilidade

- padrão: `06-quality/CAPACITY_COST_AND_FINOPS.md`;
- relatório: `10-audit/PHASE_G_CTO_REVIEW_REPORT.md`;
- alteração material exige ADR sucessor, atualização de contratos e evidência.

<!-- PHASE_G_V2_ADR077_START -->
## Revalidação da Fase G v2

O TCO passa a comparar cloud e on-premises em 36 meses, incluindo CAPEX anualizado, energia/PUE, suporte, spares, depreciação/obsolescência, egress, observabilidade e operação humana. A promoção exige análise `LOW/BASE/HIGH`, sensibilidade e break-even comprar×alugar. A qualificação GPU inclui cold start, residência/fragmentação, compatibilidade runtime/driver, energia/térmica e lead time de reposição.
<!-- PHASE_G_V2_ADR077_END -->
