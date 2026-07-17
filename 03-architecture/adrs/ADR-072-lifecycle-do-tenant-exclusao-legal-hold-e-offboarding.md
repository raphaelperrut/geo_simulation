# ADR-072 — Lifecycle do tenant, exclusão, legal hold e offboarding

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** Identity
- **Classe:** Data lifecycle
- **Issues:** GEO-2502, GEO-2503, GEO-3304, FOUND-0024, FOUND-0050
- **Depende de:** ADR-014, ADR-015, ADR-021, ADR-039, ADR-049, ADR-061
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Retenção definia TTLs, mas faltava uma decisão cross-context para suspensão, export, solicitação de exclusão, legal hold, backups e encerramento de organização.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Workflow auditado de offboarding/deletion
- DELETE cascata imediato
- Manter dados indefinidamente
- Deixar cada context apagar isoladamente sem coordenação

## Decisão

- Identity owns o estado da organização/tenant; Processing coordena o workflow de offboarding. Estados mínimos: active, suspended, deletion_requested, deletion_scheduled e closed.
- Suspensão bloqueia novas ações sem apagar evidência. Exclusão autorizada entra em janela de 30 dias, permite cancelamento/export quando permitido e verifica legal hold/policies.
- Cada context executa deleção/tombstone sob seu ownership e confirma por evento. Storage remove objetos elegíveis; backups expiram segundo retenção, sem promessa de remoção instantânea de mídia imutável.
- Audit sanitizado, evidência legal e registros obrigatórios podem permanecer conforme policy; acesso operacional é restrito. IDs de tenant não são reutilizados.
- Conclusão exige reconciliação de banco, objetos, filas, caches, chaves e integrações.

## Consequências

- Offboarding controlado e recuperável.
- Exclusão total é eventualmente consistente.
- Legal hold pode impedir etapas.
- Runbooks e comunicação ao usuário são necessários.

## Invariantes e restrições

- Nenhum DELETE cascata cross-context.
- Legal hold prevalece sobre TTL.
- Tenant fechado não é reativado reutilizando o mesmo ID sem processo explícito.
- Backups não são restaurados em produção sem reaplicar tombstones/deletion ledger.

## Migração e rollback

Durante a janela, cancelamento retorna a estado permitido por policy. Após deleção irreversível, restauração só por processo extraordinário autorizado e auditado.

## Evidências e validação

- E2E suspend/export/cancel/delete
- legal hold test
- restore with deletion replay
- object/cache reconciliation
- cross-tenant negative

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
