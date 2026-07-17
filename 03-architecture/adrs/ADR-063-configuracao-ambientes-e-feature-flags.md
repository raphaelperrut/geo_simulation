# ADR-063 — Configuração, ambientes e feature flags

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** PLATFORM
- **Classe:** Runtime governance
- **Issues:** GEO-0004, GEO-3001, GEO-3101, GEO-3103, GEO-3105, FOUND-0048
- **Depende de:** ADR-008, ADR-030, ADR-033, ADR-036
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Modelos experimentais, mocks, backends e diferenças de ambiente exigem configuração controlada. Sem decisão, flags podem morar no frontend ou divergir entre API/workers.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Config typed + flags server-side versionadas
- Branches permanentes por ambiente
- Flags apenas no frontend
- Config editada manualmente dentro de containers

## Decisão

- Configuração é typed, validada no startup e separada de código. Valores não secretos vêm de arquivos/env gerenciados; segredos seguem ADR-061.
- Ambientes canônicos: local, test, staging/beta e production. Cada deploy registra config version/fingerprint sem revelar segredos.
- Feature flags e capability flags são avaliadas server-side, podem ter escopo global/tenant e possuem owner, expiry e fallback fail-closed.
- Experimental, mock, fake ou stub é explicitamente marcado e proibido no fluxo principal de produção. O startup/release gate falha se configuração proibida estiver ativa.
- ExecutionPlan captura flags/capabilities que alteram resultado.

## Consequências

- Reprodução e promoção entre ambientes.
- Necessidade de registry e limpeza de flags.
- Menor risco de mock em produção.
- Mudança operacional pode ocorrer sem rebuild quando autorizada.

## Invariantes e restrições

- Frontend não decide sozinho disponibilidade.
- Flag expirada é removida ou renovada por decisão.
- Config inválida impede startup.
- Fingerprint não contém segredo.

## Migração e rollback

Deploy pode repontar configuração/flags anteriores compatíveis. Mudanças que alteram contrato ou dados não são revertidas somente por flag.

## Evidências e validação

- config schema tests
- production forbidden-flag test
- drift detection
- flag expiry report
- E2E capability disabled

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
