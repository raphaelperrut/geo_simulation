# Plano de testes e critérios — FOUND-0048

- **Issue:** Definir baseline de segurança e segredos
- **Resultados de execução:** [evidência da ocorrência](../../10-audit/evidence/FOUND-0048/A0.4/review.json)
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** os resultados por critério são registrados na evidência da ocorrência.

## Seletores de execução

- `make lint` e `make typecheck` incluem o scanner e sua suíte Python.
- `make doctor` valida a toolchain.
- `make test` descobre a suíte em `platform/security/tests` via `unittest discover`,
  incluindo árvore limpa, violação semeada, allowlist, redaction e falhas fechadas.
- `.venv/bin/python -m pytest -q platform/security/tests` seleciona a mesma suíte.
- `make security-baseline` verifica o working tree rastreado. O scanner distingue
  0 (limpo), 1 (violação), 2 (erro de execução) e 3 (baseline ausente).

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0048-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0048/A0.4/review.json#/criteria/0` | Ver evidência |
| `AC-FOUND-0048-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0048/A0.4/review.json#/criteria/1` | Ver evidência |
| `AC-FOUND-0048-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0048/A0.4/review.json#/criteria/2` | Ver evidência |
| `AC-FOUND-0048-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0048/A0.4/review.json#/criteria/3` | Ver evidência |
| `AC-FOUND-0048-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0048/A0.4/review.json#/criteria/4` | `WAIVED_BY_OWNER_SOLO_DEV` |
| `AC-FOUND-0048-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0048/A0.4/review.json#/criteria/5` | Ver evidência |

O Owner aplicou o waiver do ADR-084 ao GATE-05, com expiração
`OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER` e controles compensatórios para integração.

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0048@A0.4` | `IMPLEMENTATION_OWNER` | Especificar secret management, mínimos privilégios e hardening. | YES |

## Contagens reconciliadas

- A suíte local tem 9 métodos de teste, com 2 subcasos no teste de assinatura e entropia.
- A ocorrência tem 6 gates canônicos e 0 requisitos funcionais, conforme a matriz da Fase B.
- O plano da ocorrência passa de 7 para 18 linhas. Entram 12 linhas
  PHASE_F_ADMIN e sai um destino DELIVERY de workflow. Duas linhas DELIVERY
  mudam de caminho e uma linha EVIDENCE passa a EXISTS.
- Na matriz geral de arquivos, PHASE_F_ADMIN passa de 1048 para 1060,
  DELIVERY de 1072 para 1071 e EVIDENCE fica em 283. O total passa de
  2403 para 2414. As 69 colisões DELIVERY registradas permanecem iguais.
- O relatório final passa de 1800 para 1804 arquivos com a política, o scanner,
  o teste e a evidência. Os JSONs validados passam de 388 para 389 pela
  evidência. Os links Markdown passam de 2497 para 2500 pelo link para a
  política e pelos dois links para a evidência.

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.
