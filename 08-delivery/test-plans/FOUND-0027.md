# Plano de testes e critérios — FOUND-0027

- **Issue:** Criar testes de contrato de persistência e outbox
- **Status de execução:** `EXECUTED_WITH_LIMITATIONS` — tarefa vmpipe bdc528ba74e8; `pytest -m integration_database` executa fakes in-memory (sem DB/migration); GATE-05 `WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; não declara testes implementados nem resultados PASS.

## Perfis de execução previstos

- `make lint` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `make typecheck` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `make test` — seletor normativo; deve ser materializado/confirmado durante a implementação.
- `pytest -m integration_database` — seletor normativo; deve ser materializado/confirmado durante a implementação.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0027-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0027/gates/AC-FOUND-0027-GATE-01.json` | `NOT_EXECUTED` |
| `AC-FOUND-0027-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0027/gates/AC-FOUND-0027-GATE-02.json` | `NOT_EXECUTED` |
| `AC-FOUND-0027-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0027/gates/AC-FOUND-0027-GATE-03.json` | `NOT_EXECUTED` |
| `AC-FOUND-0027-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0027/gates/AC-FOUND-0027-GATE-04.json` | `NOT_EXECUTED` |
| `AC-FOUND-0027-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0027/gates/AC-FOUND-0027-GATE-05.json` | `NOT_EXECUTED` |
| `AC-FOUND-0027-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0027/gates/AC-FOUND-0027-GATE-06.json` | `NOT_EXECUTED` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0027@A0.2` | `IMPLEMENTATION_OWNER` | Validar atomicidade, isolamento de tenant e replay. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

## Evidência esperado × observado (`contexts/processing/tests/test_persistence_outbox_contract.py`, 18 testes, todos `integration_database`)

| Propriedade | Teste | Esperado | Observado |
|---|---|---|---|
| Atomicidade | `test_commit_publishes_state_and_outbox_together` | commit torna estado + outbox visíveis juntos; 1 commit/0 rollback; publica 1x | PASS |
| Atomicidade | `test_rollback_publishes_nothing` | rollback => estado/outbox vazios, 0 chamadas ao publisher | PASS |
| Atomicidade | `test_exception_inside_block_rolls_back_without_commit` | exceção => rollback, nada persistido | PASS |
| Atomicidade | `test_publisher_not_called_by_enqueue_or_commit` | publicação só pelo dispatcher pós-commit | PASS |
| Tenant | `test_enqueue_cross_tenant_rejected_and_nothing_leaks` | enqueue/register de outro tenant => `PermissionError`, nada vaza | PASS |
| Tenant | `test_pending_only_returns_own_tenant_messages` | `pending()` nunca retorna mensagem de outro tenant | PASS |
| Tenant | `test_commit_rejects_foreign_tenant_message_staged_directly` | store rejeita mensagem estrangeira | PASS |
| Tenant | `test_dispatcher_on_tenant_store_never_publishes_other_tenant` | nada publicado de outro tenant | PASS |
| Replay | `test_replay_after_publisher_failure_publishes_exactly_once` | falha na 1ª tentativa; re-dispatch publica 1x por idempotency_key | PASS |
| Replay | `test_redelivery_after_crash_before_mark_published_is_deduplicated` | redelivery não duplica publicação efetiva | PASS |
| Replay | `test_duplicate_idempotency_key_is_enqueued_and_published_once` | mesma key => 1 mensagem/1 publicação | PASS |
| Replay | `test_mark_published_is_idempotent_and_keeps_first_timestamp` | segundo mark mantém o primeiro timestamp | PASS |
| Replay | `test_dispatch_respects_limit_and_validates_it`, `test_outbox_record_replay_state_machine_is_idempotent` | limite respeitado; `limit<1` => `ValueError`; `OutboxRecord.published` idempotente | PASS |
| Schema | `test_schema_requires_tenant_uuid_and_forbids_extras` (x2), `test_outbox_message_dataclass_matches_found_0017_schema`, `test_outbox_record_dataclass_matches_found_0018_schema` | `tenant_id` uuid obrigatório, `additionalProperties:false`; dataclasses frozen válidos/inválidos | PASS |

Limitações: fakes in-memory, sem banco real; GATE-05 renunciado pelo Owner (não é PASS).
