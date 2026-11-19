# Modularidade e gates automáticos

- **Status:** `IMPLEMENTED_FOR_LOCAL_ENFORCEMENT`
- **Issue:** `FOUND-0004@A0.1`
- **Fonte machine-readable:** `06-quality/MODULARITY_THRESHOLDS.yaml`
- **Entrypoint canônico:** `tools/architecture/check_modularity.py`
- **Comando canônico:** `make modularity`

## Limites normativos

O checker usa linhas físicas após normalização interna `CRLF/LF -> LF`.
Linhas em branco, comentários, imports, docstrings, decorators, assinaturas
multilinha, corpo e linhas declarativas contam. O newline final não cria linha
fantasma. Arquivos devem ser UTF-8 sem BOM.

| Regra | Passa | Falha |
|---|---:|---:|
| arquivo | até 399 linhas | 400 ou mais |
| função/método | até 49 linhas | 50 ou mais |
| complexidade | até 10 | 11 ou mais |

Python usa Ruff `C901`/McCabe com máximo 10. TypeScript e JavaScript usam
ESLint `complexity`, variante `classic`, com máximo 10. As métricas possuem
semânticas próprias e não são artificialmente igualadas; testes de
caracterização preservam essa diferença.

## Roots e severidade

O full scan bloqueante cobre `apps/`, `contexts/`, `platform/`, `infra/` e
`migrations/`. Migrations escritas manualmente são código governado.

Em testes, tamanho de função e complexidade são bloqueantes; tamanho total de
arquivo começa como `WARNING`. Em `tools/`, arquivos novos ou alterados são
inteiramente bloqueantes. Arquivos legados intocados são auditados como
`LEGACY_TOOLING_DEBT`, sem bloquear a FOUND-0004 e sem baseline permanente.

O checker resolve o merge-base contra `origin/main` e, como fallback, `main`;
o SHA histórico nunca é hardcoded. Full scan é o oráculo canônico. Um modo por
diff pode ser adicionado apenas como conveniência local.

## Nomes e responsabilidade

Falham sem classificação e owner explícitos: `utils`, `helpers`, `common`,
`misc` e `general`.

Geram warning e review focado: `shared`, `base`, `core`, `service`,
`services`, `manager`, `managers`, `types`, `constants`, `models`, `index` e
`support`.

`__init__.py` pode ser uma interface/reexport coeso. `index.ts` pode ser barrel
em boundary público ou composition root. Classificações são por path exato.

Responsabilidade única não é declarada como integralmente automatizada.
Sinais estruturais confiáveis geram diagnósticos; coesão, motivos independentes
de mudança, mistura de domínio/infraestrutura, mistura de contexts,
composition roots, módulos depósito e duplicação semântica permanecem em
review focado. Boundaries continuam sob `check_dependencies.py`; esta issue
não reimplementa a FOUND-0002.

## Duplicação

`jscpd` está fixado em `5.0.14`. Clone com pelo menos 5 linhas e 50 tokens nos
formatos governados falha com threshold global `0%`. Arquivos gerados,
snapshots, fixtures deliberadamente duplicadas e código vendored somente podem
ser excluídos por path exato e proveniência verificável. Não há exclusão ampla
de `tests/` ou `tools/`.

## Dead code

O gate bloqueia o alcance factual de:

- Ruff `F401/F841` para imports e locals Python;
- `@typescript-eslint/no-unused-vars` para locals e parâmetros;
- TypeScript compiler quando aplicável.

Isso não prova dead code global. Rotas, tasks, plugins, registries e exports
públicos não são convertidos em erro por heurística frágil. Vulture e Knip
ficam deferidos até existirem registries, entrypoints e package graph
calibráveis.

## Exceções

Exceções são exatas e auditáveis. Cada registro contém path ou símbolo,
`rule_id`, observado, limite, justificativa, owner, follow-up, risco,
aprovador e expiração ou condição objetiva de remoção. Wildcards, ignores
globais, baselines permanentes e skips silenciosos são inválidos.

## Diagnósticos e exit codes

Cada diagnóstico contém severidade, regra, linguagem, path POSIX, linhas,
símbolo, observado, limite, owner, mensagem e remediação. A ordem estável é:
severidade/regra, path, linha e símbolo. O stdout usa linhas
`DIAGNOSTIC <json>` e uma linha final `SUMMARY <json>`.

| Código | Significado |
|---:|---|
| 0 | nenhum erro bloqueante; warnings são permitidos |
| 1 | violação de política |
| 2 | configuração, ferramenta, versão ou encoding inválido |
| 3 | nenhum arquivo-alvo |

## Integração e limites de escopo

`make modularity` chama somente o entrypoint canônico. Ruff, ESLint e jscpd
são orquestrados com lista de argumentos, sem `shell=True`; relatórios
temporários ficam fora do repositório. O doctor permanece read-only e não
executa o full scan.

Esta entrega não altera `.github/workflows/*`. CI e merge blocking remoto
permanecem `DEFERRED_TO_GEO-0004`. API, banco, frontend, Geo, IA e código de
produto são `N/A` para a ocorrência.

## Review, waiver e rollback

A revisão Codex é técnica automatizada, não humana independente. Em
`CURRENT_SINGLE_OWNER_MODE`, o estado permitido é
`WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` (evidências A0.1, expira em
`A0_1_EXIT`) ou `WAIVED_BY_OWNER_SOLO_DEV` (ADR-084, vigente até revogação do
Owner ou segundo revisor humano); waiver nunca é `PASS`.

Antes da integração, rollback remove/reverte apenas a branch da issue. Depois
da integração, usar branch dedicada e `git revert` revisado; nunca reescrever
histórico nem apagar evidência.

## Gates relacionados

- **Gate A — boundaries:** permanece sob FOUND-0002.
- **Gate B — modularidade:** implementado localmente nesta ocorrência.
- **Gates C–F:** contratos, dados, IA e DDD permanecem sob seus owners.
- **CI remoto:** `DEFERRED_TO_GEO-0004`.
