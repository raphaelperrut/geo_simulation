# Test plan — FOUND-0061

**Status:** `IMPLEMENTED_PENDING_CI` · tarefa vmpipe baab837cc6dd.

A [issue excepcional](../../issues/exceptional/FOUND-0061.md) tem uma ocorrência
sem sprint e fica fora da matriz canônica.

| Verificação | Comando | Oráculo |
| --- | --- | --- |
| Reconciliação e teste negativo | `.venv/bin/python -m pytest -q 10-audit/tests/test_validate_architecture_docs.py 10-audit/tests/test_occurrence_briefs.py` | A matriz segue as specs. Invalidar um status com checksum atualizado produz exit 1 sem escrita. A sincronização repara o status e preserva o fechamento pendente de entregas parciais. |
| Idempotência | `make audit-sync && make audit-sync` | Cada execução após a geração retorna `changed=[]`. |
| Auditoria e links | `.venv/bin/python 10-audit/validate_final_readiness.py --check` | Nenhum link local quebrado. |
| Compatibilidade A–G | `.venv/bin/python 10-audit/validate_phase_<a–g>.py`, uma execução de cada validador | Sete relatórios com `PASS`. |
| Validação local | `make lint`, `make typecheck`, `make test` | Exit 0 em cada alvo. |
| Evidência de CI | `make doctor` e suíte pytest completa | `PENDING_CI_RUN` até a execução no CI do PR. |

## Contagens

- **230 issues e 245 ocorrências** continuam nas matrizes. A matriz de issues
  tem **67 DONE**: 66 campos com o rótulo padrão nas specs e a entrega original
  da FOUND-0008, cujo status tem rótulo próprio. A matriz de ocorrências passa
  de **6 para 68 DONE** pela reconciliação das entregas únicas e parciais.
- **35 sprints e milestones legados** aparecem no de-para, agrupados em **12**
  macro-sprints conforme o registro pós-cutover.
- **2.666 linhas** de file plan, sendo **1.294 PHASE_F_ADMIN**, **1.089 DELIVERY**
  e **283 EVIDENCE**. A reconciliação altera os estados e operações de **18** linhas
  referentes a **11** caminhos compartilhados já existentes. As **68** colisões permanecem
  registradas e resolvidas.
- **58** documentos e registros arquivados: 9 arquivos V1, 35 dossiês V1,
  6 documentos de outubro, 5 arquivos do Codex manual, 1 extração de personas,
  a proposta de consolidação e a tabela candidata dos 30 épicos. O endereço
  original da proposta aponta para o arquivo histórico e ainda corresponde
  ao filtro do sentinel.

- Atestação local de prontidão: **2.168 → 2.173 arquivos** (issue, planos,
  evidência e cópia histórica da proposta com redirecionamento no endereço
  original), **447 → 448 JSON** (evidência), **44 CSV** (movimentos sem
  criação líquida) e **3.297 → 3.383 links locais**. Os 86 links adicionais
  vêm do status (72), de-para (2), registro pós-cutover (2), guia inicial
  (1), redirecionamento da proposta (3) e registros da issue (6).

Consulte a [evidência local](../../../10-audit/evidence/FOUND-0061/sem-sprint/review.json)
para comandos, resultados e pendências.
