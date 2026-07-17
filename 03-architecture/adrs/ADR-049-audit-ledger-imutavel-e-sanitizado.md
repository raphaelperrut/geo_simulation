# ADR-049 — Audit ledger imutável e sanitizado

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo
- **Escopo:** PLATFORM
- **Classe:** Audit / compliance
- **Issues:** GEO-0404, GEO-1004, GEO-2304, GEO-2803, FOUND-0046
- **Depende de:** ADR-020, ADR-034, ADR-035, ADR-041, ADR-048
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

Auditoria estava inferida por lineage, logs e diagnóstico. Esses elementos não substituem um ledger de ações e decisões com retenção, acesso e sanitização próprios.

## Drivers

- preservar os requisitos aprovados nas Fases A e B;
- respeitar os owners e a linguagem da Fase C;
- remover decisões implícitas ou dispersas;
- permitir implementação, teste, operação e rollback sem suposições.

## Opções avaliadas

- Ledger append-only projetado de eventos dos contexts
- Logs operacionais usados como auditoria
- Tabela global mutável atualizada por todos os contexts
- Blockchain/ledger externo desde o MVP

## Decisão

- Auditoria é capacidade de plataforma e read model append-only, não bounded context com write ownership universal.
- Cada contexto produz fatos auditáveis pelo outbox/contrato. O projector grava actor/subject, ação, alvo por ID, decisão, policy/template/model versions, timestamp, correlation/causation e hashes de evidência.
- Payloads sensíveis, prompts completos, tokens, headers e bytes não entram por padrão; usa-se allowlist e redaction. Evidência material é Artifact imutável referenciado.
- Registros não são editados nem apagados pelo fluxo comum. Correções geram novo registro compensatório. Retenção baseline é cinco anos, salvo regra superior/legal hold.
- Acesso ao ledger é separado, autorizado e também auditado.

## Consequências

- Demonstração de responsabilidade e rastreabilidade.
- Necessidade de storage/índices e políticas de acesso dedicadas.
- Logs continuam focados em operação e podem ter retenção menor.
- Reprocessamento de projeção requer eventos/evidências preservados.

## Invariantes e restrições

- AuditEvent nunca contém segredo.
- Nenhum contexto escreve diretamente no ledger fora do projector autorizado.
- Falha do projector é alertada e reconciliável.
- Correção não apaga o fato original.

## Migração e rollback

O projector pode ser substituído e reconstruído a partir dos eventos disponíveis. Exportações já emitidas permanecem verificáveis por hash.

## Evidências e validação

- testes de redaction/allowlist
- imutabilidade no banco
- reconciliação outbox→ledger
- teste de acesso e retenção
- pacote de auditoria E2E

## Rastreabilidade

- requisitos: `02-product/REQUIREMENTS_BASELINE.md` e `06-quality/NON_FUNCTIONAL_REQUIREMENTS.md`;
- DDD: `03-architecture/ddd/`;
- matriz da Fase D: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- qualquer alteração material exige ADR sucessor, atualização de contratos/migrations e evidência de compatibilidade.
