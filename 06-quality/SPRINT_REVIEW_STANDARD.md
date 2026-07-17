# Sprint Review Standard — Fase F

- **Versão:** 2.0.0
- **Data:** 2026-07-15
- **Status:** APPROVED_REVALIDATED
- **Escopo:** 35 sprints, 229 issues únicas e 243 ocorrências sprint×issue

## Objetivo

Converter a revisão sprint por sprint em gate verificável:

`Sprint → Ocorrência da Issue → Dependências → Arquivos → API → Banco → Frontend → Geo → IA → Testes → Artefatos → Critérios → Review → Encerramento`.

## Unidade correta de revisão

A unidade executável é a **ocorrência da issue no sprint**, não apenas a issue agregada. Issue reutilizada em mais de um sprint deve declarar papel exclusivo por ocorrência e possuir uma única `closure_authority=YES`.

## Modos de superfície

- `DIRECT`: a ocorrência altera diretamente runtime, schema, UI, algoritmo Geo ou execução de IA;
- `CONTRACT`: define contrato/política sem declarar runtime implementado;
- `TEST_ONLY`: verifica a superfície sem possuí-la;
- `CONSUMER`: consome/impacta a superfície sem write ownership;
- `N/A`: sem mudança ou obrigação específica.

Modo vazio ou justificativa genérica não é aceito.

## Estados distintos

- `PASS_DOCUMENTAL_REVALIDATED`: plano consistente e auditado;
- `PLANNED_NOT_CREATED`: arquivo de runtime planejado, ainda inexistente;
- `NOT_EXECUTED`: teste/evidência ainda não produzido;
- `NOT_STARTED`, `IN_PROGRESS`, `DONE`, `BLOCKED`: estados operacionais da implementação.

Aprovação documental nunca promove issue, ocorrência ou sprint para `DONE`.

## Dependências

- dependências normativas da Fase B não podem ser reescritas silenciosamente;
- dependências técnicas derivadas da Fase F são mantidas em camada separada;
- ambas são bloqueantes quando aplicáveis;
- nenhum grafo pode conter ciclo ou referência desconhecida.

## Arquivos

Cada ocorrência deve declarar operação, caminho concreto, owner, categoria (`PHASE_F_ADMIN`, `EVIDENCE` ou `DELIVERY`), estado de existência e se o registro declara runtime. Diretório genérico isolado não satisfaz o campo Arquivos. Caminho planejado deve ser marcado `PLANNED_NOT_CREATED`. Toda ocorrência deve possuir ao menos um item `DELIVERY`; ficha, plano de teste, plano de arquivo e evidência futura não bastam.

## Critérios e testes

A fonte canônica é `PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`. Checklists de DoD, verificações e artefatos não são recontados como critérios. Cada `criterion_id` deve apontar para oráculo, tipo de teste, evidência e estado.

## Gate de encerramento

- todas as ocorrências do sprint aprovadas no papel correto;
- nenhuma ocorrência intermediária encerra issue multi-sprint;
- critérios e gates com evidência reproduzível;
- arquivos alterados dentro do plano aprovado;
- contratos/migrations/clientes/fixtures/manifests sincronizados;
- rollback/restore/failure paths exercitados;
- review independente sem `BLOCKER/HIGH` aberto.

## Evidência normativa

- `10-audit/PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv`;
- `10-audit/PHASE_F_FILE_PLAN_MATRIX.csv`;
- `10-audit/PHASE_F_CRITERIA_TEST_MATRIX.csv`;
- `10-audit/PHASE_F_DEPENDENCY_MATRIX.csv`;
- `08-delivery/file-plans/`;
- `08-delivery/test-plans/`;
- `10-audit/phase-f-reviews/`;
- `10-audit/validate_phase_f.py`.
