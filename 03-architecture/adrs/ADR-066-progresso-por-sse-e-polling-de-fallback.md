# ADR-066 — Progresso por SSE e polling de fallback

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** Processing
- **Classe:** Realtime delivery
- **Issues:** GEO-0904, GEO-2408, GEO-2603
- **Depende de:** ADR-017, ADR-019, ADR-034, ADR-055
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline citava SSE, mas faltava decidir autoridade do estado, reconexão, sequência, frequência e fallback.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- SSE primário + endpoint autoritativo de estado
- WebSocket obrigatório
- Polling único
- Progresso apenas em logs

## Decisão

- Usar Server-Sent Events como transporte primário de progresso unidirecional. Polling do recurso Workflow/Job é fallback suportado.
- Eventos carregam sequência monotônica por stream, timestamp, estado, percent/phase quando conhecido e correlation IDs. Cliente pode reconectar com cursor/Last-Event-ID quando a retenção efêmera permitir.
- Estado persistido do Workflow/Job é autoritativo; SSE pode perder/coalescer mensagens sem corromper o fluxo.
- Workers não mantêm conexões com browsers; publicam progresso por adapter/broker. Frequência é limitada/coalescida para evitar overload.

## Consequências

- Implementação simples sobre HTTP.
- Não cobre comunicação bidirecional genérica.
- Reconexão e polling precisam estar na UI.
- Perda de evento não perde estado.

## Invariantes e restrições

- Percentual nunca regride sem fase/replanejamento explícito.
- SUCCEEDED/FAILED/CANCELLED vêm do estado autoritativo.
- ProgressEvent não executa regra de negócio.
- Tenant/authorization validados na assinatura.

## Migração e rollback

SSE pode ser temporariamente desabilitado mantendo polling. Troca por outro transporte preserva contrato semântico de progresso.

## Evidências e validação

- reconnect test
- lost-event test
- polling fallback
- first progress ≤5s
- load/coalescing test

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
