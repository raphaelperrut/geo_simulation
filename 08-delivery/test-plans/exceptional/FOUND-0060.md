# Test plan — FOUND-0060

**Status:** `IMPLEMENTED_PENDING_CI` · tarefa vmpipe 9f08ed029c03.

A [issue excepcional](../../issues/exceptional/FOUND-0060.md) tem uma ocorrência
autorizada sem sprint. O seletor e os oráculos abaixo exercitam a entrega.

| Verificação | Comando | Oráculo |
| --- | --- | --- |
| Fichas e verificação de divergência | `.venv/bin/python -m pytest -q 10-audit/tests/test_occurrence_briefs.py 10-audit/tests/test_validate_architecture_docs.py` | Uma ficha UTF-8/LF por ID da matriz. Ausência, divergência e excesso de palavras retornam código 1 sem reparar a ficha. |
| Idempotência | `make audit-sync` em duas execuções consecutivas | A segunda execução retorna uma lista vazia de mudanças. |
| Auditoria e validações locais | `make lint`, `make typecheck`, `make test`, `.venv/bin/python 10-audit/validate_final_readiness.py --check` | Exit code 0 para cada comando. |
| Validação no CI | `make doctor` e suíte pytest completa | Resultados do CI do PR. |

## Contagens

- **245 fichas** correspondem aos 245 IDs únicos da matriz de ocorrências. Cada
  ficha tem até **300** palavras separadas por espaços, com máximo observado de
  **299**. Há **3 links** para as fontes em cada ficha, totalizando **735**.
- A matriz de file plans continua com **2.666** linhas, soma de **1.294**
  `PHASE_F_ADMIN`, **1.089** `DELIVERY` e **283** `EVIDENCE`. O inventário
  excepcional fica no [file plan da entrega](../../file-plans/exceptional/FOUND-0060.md).
- O teste focal inclui **3** casos negativos para o CLI e a conferência
  do conjunto completo de fichas. O limite de 300 vem do critério da entrega.
- A atestação de prontidão observou **2.163 arquivos** (1.912 no baseline Git,
  250 novos da entrega e 1 SBOM local ignorado), **446 JSON** (um novo
  `review.json`), **44 CSV** (sem alteração) e **3.289 links Markdown** (2.547
  anteriores, 735 das fichas e 7 dos registros excepcionais). As **68**
  colisões registradas continuam resolvidas.

Os resultados, comandos com horários e pendências de CI estão na [evidência local](../../../10-audit/evidence/FOUND-0060/sem-sprint/review.json).
