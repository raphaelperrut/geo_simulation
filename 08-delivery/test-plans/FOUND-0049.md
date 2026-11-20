# Plano de testes e critérios — FOUND-0049

- **Issue:** Definir supply-chain gates e SBOM
- **Resultados de execução:** [evidência da ocorrência](../../10-audit/evidence/FOUND-0049/A0.4/review.json)
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** os resultados por critério são registrados na evidência da ocorrência.

## Seletores de execução

- `make lint` e `make typecheck` incluem o gerador e sua suíte Python.
- `make doctor` valida a toolchain.
- `make test` descobre a suíte em `platform/security/tests` via `unittest discover`.
- `.venv/bin/python -m pytest -q platform/security/tests` seleciona a mesma suíte.
- `make supply-chain` gera o SBOM e valida pinning e licenças; sai com código ≠ 0 em violação.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0049-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0049/A0.4/review.json#/criteria/0` | Ver evidência |
| `AC-FOUND-0049-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0049/A0.4/review.json#/criteria/1` | Ver evidência |
| `AC-FOUND-0049-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0049/A0.4/review.json#/criteria/2` | Ver evidência |
| `AC-FOUND-0049-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0049/A0.4/review.json#/criteria/3` | Ver evidência |
| `AC-FOUND-0049-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0049/A0.4/review.json#/criteria/4` | `WAIVED_BY_OWNER_SOLO_DEV` |
| `AC-FOUND-0049-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0049/A0.4/review.json#/criteria/5` | Ver evidência |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0049@A0.4` | `IMPLEMENTATION_OWNER` | Fixar scanning, pinning, licença e resposta a CVE. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.

O Owner aplicou o waiver do ADR-084 ao GATE-05, com expiração
`OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER` e controles compensatórios para integração.

## Contagens reconciliadas

- A suíte `test_supply_chain.py` tem 5 métodos de teste. O total de `platform/security/tests` passa de 9 para 14 (9 + 5).
- A ocorrência tem 6 gates canônicos e 0 requisitos funcionais, conforme a matriz da Fase B.
- O plano da ocorrência passa de 7 para 20 linhas: sai a linha DELIVERY do workflow e entram 14 linhas PHASE_F_ADMIN
  (Makefile, README, gerador, suíte, SBOM de evidência e 9 registros/derivados de governança). Três linhas DELIVERY
  mudam de caminho ou ficam `EXISTS` e a linha EVIDENCE passa a `EXISTS`.
- Na matriz geral de arquivos, PHASE_F_ADMIN passa de 1060 para 1074 (+14), DELIVERY de 1071 para 1070 (-1) e EVIDENCE fica em 283.
  O total passa de 2414 para 2427 (+13). As 69 colisões DELIVERY registradas permanecem iguais.
- `make test`: unittest total passa de 108 para 113 (88 arquitetura, 11 roadmap, 14 segurança).
- O relatório final passa de 1804 para 1811 arquivos (valor medido pelo validador; entram o gerador, o wrapper, a política,
  a suíte, a evidência e o SBOM e mais um arquivo que o validador conta no disco). Os JSONs validados passam de 389 para 392
  (evidência, SBOM e política em formato JSON). Os links Markdown passam de 2500 para 2504. As linhas planejadas passam de 2414 para 2427.
- O SBOM de evidência tem 119 componentes (uv.lock e pnpm-lock.yaml, profundidade total) e hash registrado em `review.json`.
