# Plano de testes e critérios — FOUND-0007

- **Ocorrência:** `FOUND-0007@A0.1`
- **Status de execução:** `PASS_AUTHOR_VALIDATION / REVIEW_PENDING`
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Evidence bundle:** `/10-audit/evidence/FOUND-0007/A0.1/review.json`
- **Runtime de migrations:** `DEFERRED / NOT_MATERIALIZED`
- **Regra:** resultados locais do writer são validação do autor; não equivalem a Codex review ou revisão humana independente.

## Comandos obrigatórios materializados

```powershell
python tools/architecture/check_migration_ownership.py --root .

python -m unittest discover `
  -s tools/architecture/tests `
  -p "test_check_migration_ownership.py" `
  -v

python -m unittest discover `
  -s tools/architecture/tests `
  -p "test_*.py" `
  -v

corepack pnpm@11.15.0 run modularity

python 10-audit/validate_phase_f.py

python 10-audit/validate_final_readiness.py --update
python 10-audit/validate_final_readiness.py --check

git diff --check
```

Após estabilizar os arquivos gerados, checker, testes, modularity, Phase F, readiness check e `git diff --check` são repetidos em modo não mutante. O conjunto alterado é comparado aos 12 paths graváveis.

## Cobertura focada

| ID | Caso | Oráculo |
|---|---|---|
| `MO-01` | policy real válida | checker sem diagnósticos |
| `MO-02` | CLI real | exit `0`, diagnóstico PASS estável |
| `MO-03` | policy ausente | falha CONFIG sem traceback |
| `MO-04` | JSON inválido | falha CONFIG com linha/coluna |
| `MO-05` | propriedade desconhecida | schema fechado rejeita |
| `MO-06` | contexto faltante | conjunto canônico rejeita |
| `MO-07` | contexto extra | cardinalidade/enum rejeitam |
| `MO-08` | contexto duplicado | unicidade semântica rejeita |
| `MO-09` | schema duplicado | owner de schema deixa de ser único |
| `MO-10` | owner obrigatório ausente | required fechado rejeita |
| `MO-11` | path inexistente | diretório declarado deve existir |
| `MO-12` | papel obrigatório ausente | conjunto lógico fechado rejeita |
| `MO-13` | single-writer desativado | grafo rejeitado |
| `MO-14` | múltiplos heads permitidos | política fail-closed rejeita |
| `MO-15` | metadata obrigatória ausente | conjunto fechado rejeita |
| `MO-16` | classe ausente | oito classes obrigatórias |
| `MO-17` | estado de imutabilidade ausente | quatro estados obrigatórios |
| `MO-18` | cross-schema write permitido | default deve ser proibido |
| `MO-19` | FK cross-context permitida | default deve ser proibido |
| `MO-20` | RLS sem gate elevado | rejeitado |
| `MO-21` | PostGIS sem gate elevado | rejeitado |
| `MO-22` | backfill grande dentro da migration | rejeitado |
| `MO-23` | contexto genérico | `common/shared/misc/generic/utils/helpers` rejeitados |
| `MO-24` | CLI inválida | exit não zero, FAIL/ERROR, sem traceback |
| `MO-25` | não mutação | hashes antes/depois idênticos |

## Critérios canônicos e oráculos

| ID | Critério canônico | Oráculo desta implementação | Evidência | Estado |
|---|---|---|---|---|
| `AC-FOUND-0007-GATE-01` | não inventa requisito de produto ainda não aprovado na Fase B; | diff path-exact contra issue, ADR-038 e exclusões; nenhum runtime/schema físico | `review.json#/criteria/AC-FOUND-0007-GATE-01` | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0007-GATE-02` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | policy/schema e testes de RLS, tenant isolation, evidence, append-only, PostGIS/SRID | `review.json#/criteria/AC-FOUND-0007-GATE-02` | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0007-GATE-03` | não cria dependência circular, função redundante ou módulo genérico sem owner; | checker, negativos de owners/contextos duplicados e modularity | `review.json#/criteria/AC-FOUND-0007-GATE-03` | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0007-GATE-04` | lint/typecheck/test/doctor aplicáveis passam; | checker, 25 focados, regressão de arquitetura, modularity, Phase F, readiness e diff-check | `review.json#/criteria/AC-FOUND-0007-GATE-04` | `PASS_AUTHOR_VALIDATION` |
| `AC-FOUND-0007-GATE-05` | revisão independente concluída; | Codex review futuro e humano independente separados; waiver nunca é PASS | `review.json#/criteria/AC-FOUND-0007-GATE-05` | `WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` |
| `AC-FOUND-0007-GATE-06` | evidências anexadas ao handoff. | bundle JSON com baseline, paths, comandos, exit codes, contagens, hashes, limitações e rollback | `review.json#/criteria/AC-FOUND-0007-GATE-06` | `PASS_AUTHOR_VALIDATION` |

## Validadores não acionados

| Comando/grupo | Estado | Justificativa |
|---|---|---|
| `format-check` | `NOT_TRIGGERED` | escopo possui JSON, Markdown, CSV e Python validado pelo modularity; prompt limita aos gates focados |
| `lint` | `NOT_TRIGGERED` | não exigido pelo test plan reconciliado; modularity cobre limites estruturais aplicáveis |
| `typecheck` | `NOT_TRIGGERED` | não exigido pelo test plan reconciliado; checker é stdlib e exercitado integralmente |
| `doctor` | `NOT_TRIGGERED` | nenhuma toolchain ou dependência foi alterada |
| Fases A–E e G | `DEFERRED` | sem impacto direto ou dependência formal; full A–G não é padrão |

## Comandos expressamente fora do plano

`make test`, `pytest -m integration_database`, `alembic heads`, `alembic history`, `alembic upgrade`, `alembic downgrade` e full A–G não são materializados ou pertencem ao runtime deferido. Não executar nem declarar `PASS`.

## Evidência e revisão

- comandos registram timestamp UTC, ambiente, exit code e resultado factual;
- contagens exatas são extraídas da saída do `unittest`;
- `phase-f-validation.json` e `final-readiness-validation.json` só são escritos pelos validators canônicos;
- `CODEX_REVIEW=NOT_EXECUTED` e `INDEPENDENT_HUMAN_REVIEW=NOT_EXECUTED` nesta sessão;
- `GATE-05=WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION`, sem equivalência a `PASS`;
- review futuro: `REVIEW_TIMEBOX=90_MINUTES`, até duas rodadas amplas, depois findings-only.

## Rollback

Antes do merge, abandonar ou reverter apenas a branch/commit FOUND-0007. Após integração, usar branch dedicada e `git revert` revisado. Nenhuma migration funcional existe para executar downgrade; migrations futuras imutáveis usam forward-fix ou restore/PITR conforme sua classe.
