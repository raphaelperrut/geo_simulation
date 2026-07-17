# ADR-056 — Process managers, sagas e compensação cross-context

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** Processing
- **Classe:** Distributed workflow
- **Issues:** FOUND-0019, FOUND-0020, FOUND-0040, GEO-0902, GEO-1603, GEO-2304
- **Depende de:** ADR-016, ADR-017, ADR-031, ADR-041, ADR-055
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Fluxos de edição, publicação, exportação e deleção atravessam contextos. Sem decisão, surgiria transação distribuída ou serviço central escrevendo em todos os schemas.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Process managers duráveis em Processing com compensação
- Transação ACID cross-context
- Orquestração somente no frontend
- Cada consumer inicia efeitos sem coordenação

## Decisão

- Processing owns process managers/sagas para workflows cross-context. Eles mantêm estado próprio, enviam comandos por ports/APIs e reagem a IntegrationEvents.
- Não há transação distribuída entre contexts. Cada passo confirma localmente e publica evento via outbox.
- Falha usa retry idempotente, timeout, compensação semântica ou intervenção humana. Compensar não apaga fatos; cria ações inversas/estados explícitos.
- Process manager referencia aggregates por IDs/snapshots e não altera invariantes internas de outro contexto.

## Consequências

- Baixo acoplamento e falhas recuperáveis.
- Consistência eventual visível em alguns fluxos.
- Necessidade de telas/alertas para estados pendentes ou bloqueados.
- Compensações devem ser desenhadas por workflow.

## Invariantes e restrições

- Um process manager nunca executa SQL em schema alheio.
- Timeout e compensação são estados auditáveis.
- Retry não duplica Artifact, quota ou publicação.
- Intervenção manual registra actor e motivo.

## Migração e rollback

Workflow em curso continua na versão de ExecutionPlan/process manager registrada. Nova versão só governa novas execuções, salvo migração explícita.

## Evidências e validação

- testes de saga happy/failure path
- fault injection
- reconciliation
- idempotência por passo
- E2E cancelamento/compensação

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
