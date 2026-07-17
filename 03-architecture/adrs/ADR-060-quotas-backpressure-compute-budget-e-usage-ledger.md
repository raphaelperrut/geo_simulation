# ADR-060 — Quotas, backpressure, ComputeBudget e usage ledger

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** Processing
- **Classe:** Resource governance
- **Issues:** GEO-0508, GEO-2503, GEO-2903, GEO-2904, FOUND-0019
- **Depende de:** ADR-017, ADR-018, ADR-019, ADR-031
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A NFR trouxe limites piloto, porém faltava decidir reserva, cobrança, retry, fairness e backpressure antes de enfileirar CPU/GPU/storage/pixels.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Reserva e settlement idempotente por organização
- Contar somente depois da execução
- Limitar apenas pela fila global
- Quota implementada exclusivamente no frontend

## Decisão

- Processing owns `ComputeBudget` e usage ledger. Antes de enfileirar, estima e reserva concorrência, pixels, GPU/CPU, storage temporário e limites de fila conforme policy da organização/projeto.
- Após execução, reserva é settled com uso real ou liberada. Retry do mesmo Job/TaskAttempt não cobra novamente a intenção; consumo adicional explícito é registrado.
- Hard limits bloqueiam; soft limits alertam/solicitam aprovação. Backpressure considera fila, VRAM, worker health e storage pressure.
- Scheduling busca fairness entre organizações e prioridade explícita; não há starvation por tenant dominante. Cancelamento libera reserva não consumida.

## Consequências

- Previsibilidade de custo e proteção da infraestrutura.
- Estimativas podem divergir e exigem reconciliação.
- Scheduler mais complexo.
- Usuário recebe motivo e ação de recuperação.

## Invariantes e restrições

- Quota é avaliada server-side.
- Reserva/settlement são idempotentes.
- Retry não duplica cobrança.
- Sem orçamento, job não entra silenciosamente na fila.

## Migração e rollback

Policies podem ser ajustadas/versionadas. Ledger histórico e reservas em curso permanecem íntegros; desabilitar um limitador exige aprovação operacional.

## Evidências e validação

- tests de reserve/settle/cancel/retry
- load fairness
- GPU backpressure
- quota cross-tenant
- reconciliation ledger

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
