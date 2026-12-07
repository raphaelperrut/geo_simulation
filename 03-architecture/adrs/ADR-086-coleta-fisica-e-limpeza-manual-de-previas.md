# ADR-086 — Coleta física e limpeza manual de prévias

- **Status:** Accepted
- **Data:** 2026-12-07
- **Decisores:** Owner (@raphaelperrut)
- **Fase:** Arquitetura — emenda controlada pós-Fase G
- **Escopo:** Storage
- **Classe:** Retention
- **Issues:** GEO-0901, GEO-0903
- **Depende de:** ADR-021
- **Supersede / Amends:** Amends ADR-021 (emenda; não substitui)
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

O ADR-021 exige política de retenção versionada, prova de ausência de referência, janela de segurança, legal hold acima de TTL/GC e tombstone. `contexts/storage/domain/retention.py` já tem `RetentionPolicy` (`legal_hold`, `safety_window_seconds`), `ReferenceProof`, `plan_gc`, `collect` e `Tombstone`, hoje ligados só a testes. `job_artifact` é append-only para o `runtime_role` (migração 0011): linhas nunca são apagadas. O lote 5f-2 entregou só a expiração lógica (404 após 15 dias); a coleta física e a limpeza manual foram adiadas para o Lote 7. Este ADR fixa as regras desse lote.

## Drivers

- cumprir o ADR-021 sem relaxar prova de ausência de referência, janela de segurança e legal hold;
- preservar `job_artifact` e a lineage (append-only);
- permitir ao dono liberar espaço antes do prazo, com escopo estrito e confirmação;
- coleta idempotente e recuperável após falha parcial;
- resposta de leitura uniforme, sem revelar o motivo da indisponibilidade.

## Opções avaliadas

- A: manter só a expiração lógica (rejeitada: bytes ficam retidos indefinidamente);
- B: lifecycle do bucket (rejeitada: sem prova de referência, hold nem tombstone);
- C: coleta física pelo `maintenance_sweep` mais limpeza manual do dono, com tombstone em tabela nova somente-inserção (escolhida);
- D: apagar também as linhas de `job_artifact` (rejeitada: viola o append-only e a lineage).

## Decisão

Adotar a opção C, como emenda ao ADR-021.

1. **Escopo.** Só artefatos de prévia (jobs `prepare_preview`; roles `patch`, `mask`, `output`, `overlay`). Nenhuma outra classe é afetada.
2. **Prova de ausência de referência.** A prévia é folha. A prova é que nenhum outro job nem lineage referencia o artefato (consulta por job/`artifact_id`). Sem prova, não apaga.
3. **Expiração automática.** Artefato criado há mais de `GEO_JOB_ARTIFACT_RETENTION_DAYS` (padrão 15) mais janela de segurança de 24 h, executada pelo `maintenance_sweep`, em lotes limitados (`sweep_limit`).
4. **Limpeza manual pelo dono.** Pode apagar prévias antes dos 15 dias, sem janela de segurança. É exceção declarada e restrita à classe prévia, sempre com confirmação na interface e escopo estrito de tenant + projeto.
5. **Legal hold.** Prevalece sobre TTL, GC e limpeza manual: com hold, nada é apagado. Este ADR define só a porta/campo (consulta de hold por artefato/projeto, padrão "sem hold"). Não define fluxo para criar ou remover hold.
6. **Tombstone obrigatório** (`sha256`, `metadata_hash`, classe, motivo, `created_at`, `deleted_at`, `audit_reference`, proveniência), em tabela nova somente-inserção. A linha de `job_artifact` nunca é apagada nem alterada.
7. **Ordem da coleta.** Grava o tombstone antes de apagar os bytes. Falha ao apagar deixa o tombstone em estado pendente para nova tentativa. Apagar arquivo já ausente é sucesso (idempotente).
8. **Leitura.** Artefato com tombstone, expirado ou sem arquivo devolve o mesmo 404 uniforme.
9. **Plano de entrega (Lote 7).** 7a este ADR; 7b backend (migração do tombstone, repositório, serviço de coleta, sweep ligando `retention.py`); 7c API (`DELETE /api/v1/projects/{project_id}/previews/artifacts`, 404 uniforme, OpenAPI regenerado); 7d tela (botão "Limpar previas" com confirmação).

## Consequências

- Bytes de prévias deixam de se acumular; metadados, lineage e auditoria permanecem.
- Nova tabela de tombstones (migração no lote 7b) e novo endpoint DELETE (lote 7c), ambos fora deste lote documental.
- A limpeza manual sem janela de segurança é exceção só para prévias; nenhuma outra classe herda essa regra.
- O mecanismo de criação/remoção de legal hold fica para decisão futura; até lá o padrão é "sem hold".

## Invariantes e restrições

- `job_artifact` nunca é apagada nem alterada; tombstones são somente-inserção.
- Tombstone antes da remoção dos bytes; remoção idempotente.
- Legal hold > TTL, GC e limpeza manual; sem prova de ausência de referência, não apaga.
- Limpeza manual com confirmação e escopo estrito de tenant + projeto.
- O ADR-021 permanece vigente e não é editado.

## Migração e rollback

Os lotes 7b–7d adicionam migração (tabela de tombstone), serviço, rota e tela. Rollback técnico reverte código e rota, mas nunca apaga lineage, auditoria nem tombstones; bytes já coletados não são restaurados. Este lote 7a é só documental: reverter o commit basta.

## Evidências e validação

- 7a: `make audit-sync`, `10-audit/validate_final_readiness.py --check`, `validate_phase_d.py` e `10-audit/evidence/GEO-0901/1.8/adr-086.json`;
- 7b: testes de domínio/repositório/serviço (ordem tombstone→bytes, falha pendente, idempotência, hold, janela de 24 h, `sweep_limit`) e teste de integração PostgreSQL da tabela somente-inserção;
- 7c: testes de contrato do DELETE (escopo tenant + projeto, 404 uniforme) e OpenAPI regenerado;
- 7d: testes Vitest do botão "Limpar previas" com confirmação.

## Rastreabilidade

- issues: `GEO-0901, GEO-0903`;
- decisões relacionadas: ADR-021, ADR-020; migração 0011 (`job_artifact` append-only);
- código de referência: `contexts/storage/domain/retention.py`;
- lote 5f-2: `10-audit/evidence/GEO-0901/1.8/artefatos-expiracao.json`;
- matrizes: `10-audit/PHASE_D_ADR_MATRIX.csv`.
