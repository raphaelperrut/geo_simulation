# DAG normativo de dependências — Fase B

**Status:** `ACYCLIC / APPROVED`

A dependência é um gate mínimo; não impede paralelismo dentro de um sprint quando ownership e contratos permitirem.

| Sprint | Depende de | Observação |
|---|---|---|
| A0.1 | — | entrada |
| A0.2 | A0.1 | bloqueia início até predecessores PASS |
| A0.3 | A0.1 | bloqueia início até predecessores PASS |
| A0.4 | A0.2, A0.3 | bloqueia início até predecessores PASS |
| 0.1 | A0.4 | bloqueia início até predecessores PASS |
| 0.2 | 0.1 | bloqueia início até predecessores PASS |
| 0.3 | 0.2 | bloqueia início até predecessores PASS |
| 1.1 | 0.3 | bloqueia início até predecessores PASS |
| 1.2 | 1.1 | bloqueia início até predecessores PASS |
| 1.3 | 1.2 | bloqueia início até predecessores PASS |
| 1.4 | 1.2, 1.3 | bloqueia início até predecessores PASS |
| 1.5 | 1.1, 1.2 | bloqueia início até predecessores PASS |
| 1.6 | 1.3, 1.5 | bloqueia início até predecessores PASS |
| 1.7 | 1.3, 1.5 | bloqueia início até predecessores PASS |
| 1.8 | 1.2, A0.2 | bloqueia início até predecessores PASS |
| 1.9 | 1.5, 1.7, 1.8, A0.3 | bloqueia início até predecessores PASS |
| 1.10 | 1.6, 1.9 | bloqueia início até predecessores PASS |
| 1.11 | 1.4, 1.10 | bloqueia início até predecessores PASS |
| 1.12 | 1.11 | bloqueia início até predecessores PASS |
| 2.1 | 1.12 | bloqueia início até predecessores PASS |
| 2.2 | 1.12, A0.3 | bloqueia início até predecessores PASS |
| 2.3 | 1.7, 1.8, A0.3 | bloqueia início até predecessores PASS |
| 2.4 | 1.9, 1.10 | bloqueia início até predecessores PASS |
| 2.5 | 2.1, 1.9 | bloqueia início até predecessores PASS |
| 2.6 | 1.9, 1.10 | bloqueia início até predecessores PASS |
| 2.7 | 2.3, 1.11 | bloqueia início até predecessores PASS |
| 2.8 | 1.11, 2.7 | bloqueia início até predecessores PASS |
| 2.9 | 1.12, 2.2 | bloqueia início até predecessores PASS |
| 2.10 | 2.8, 2.9 | bloqueia início até predecessores PASS |
| 2.11 | 2.3, 2.4, 2.5, 2.7, 2.8, 2.9, 2.10 | bloqueia início até predecessores PASS |
| 3.1 | 2.11 | bloqueia início até predecessores PASS |
| 3.2 | 2.11, 1.5 | bloqueia início até predecessores PASS |
| 3.3 | 3.2, 2.7 | bloqueia início até predecessores PASS |
| 3.4 | 2.11 | bloqueia início até predecessores PASS |
| 3.5 | 2.11, 3.4 | bloqueia início até predecessores PASS |

## Regra para issues

Cada issue herda as dependências do sprint e adiciona dependências explícitas do próprio arquivo. A matriz normativa `10-audit/PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv` registra as 229 issues, as 76 arestas explícitas das issues `FOUND-*` e os gates herdados pelas issues `GEO-*`. Ocorrências repetidas seguem a alocação da Fase B; a segunda ocorrência nunca cria novo owner de implementação. O validator verifica referências inexistentes e ciclos tanto no DAG de sprints quanto no grafo explícito de issues.
