# Plano de testes e critérios — FOUND-0008

- **Issue:** Configurar lint, typecheck e formatting unificados
- **Status de execução:** `APPROVED_FOR_MERGE` — validação autora concluída, terceira revisão independente `APPROVED_FOR_OWNER_REVIEW` e Owner review `APPROVED_WITH_DEFERRED_RISKS`; Linux CI permanece deferido
- **Fonte canônica dos critérios:** `10-audit/PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv`
- **Regra:** este plano mapeia critérios e oráculos; estados `PASS` só são declarados quando vinculados à evidência agregada versionada.

## Revalidação corretiva — issue #36

Esta seção é aditiva e não altera retrospectivamente os resultados históricos da entrega original. O corrective follow-up valida exclusivamente a materialização Windows de arquivos TypeScript após a inclusão de `*.ts text eol=lf` em `.gitattributes`.

| Oráculo novo | Procedimento | Estado do follow-up |
|---|---|---|
| atributo Git | `git check-attr -a -- tools/toolchain/fixtures/valid.ts` deve resolver `text: set` e `eol: lf` | `NOT_EXECUTED` |
| fresh checkout Windows | checkout descartável baseado no index/HEAD com `core.autocrlf=true` deve materializar `valid.ts` sem CRLF | `NOT_EXECUTED` |
| working-tree LF | `git ls-files --eol` deve informar `i/lf w/lf attr/text eol=lf`; bytes sem BOM e com newline final LF | `NOT_EXECUTED` |
| blob invariável | `HEAD:tools/toolchain/fixtures/valid.ts` deve permanecer `b9139d6b7628c8f98f72277846e526b5a2afda84`, sem diff | `NOT_EXECUTED` |
| format-check verde | `corepack pnpm@11.15.0 run format-check` retorna `0` | `NOT_EXECUTED` |
| negativo CRLF rejeitado | Prettier rejeita cópia temporária CRLF; a cópia é removida e não versionada | `NOT_EXECUTED` |
| lint | `corepack pnpm@11.15.0 run lint` retorna `0` | `NOT_EXECUTED` |
| typecheck | `corepack pnpm@11.15.0 run typecheck` retorna `0` | `NOT_EXECUTED` |
| doctor | comando canônico retorna `0` e `81/81` | `NOT_EXECUTED` |
| auditoria | suíte `10-audit/tests` retorna `57/57` | `NOT_EXECUTED` |
| validators | contract registry, validators A–G e `git diff --check` retornam `0` | `NOT_EXECUTED` |
| Final Readiness | writer `--update` e verificação `--check` retornam `0`, com projeção canônica | `NOT_EXECUTED` |

Os estados acima serão consolidados factualmente em `review.json#/review_history/4`. Revisão independente, CI do head e merge permanecem pendentes e não podem ser inferidos da validação autora.

## Perfis de execução previstos

- `corepack pnpm@11.15.0 run lint` / `make lint` — Ruff seguido de ESLint, sem warnings, com fixtures explícitas e uv `--no-sync`.
- `corepack pnpm@11.15.0 run format-check` / `make format-check` — Ruff Format e Prettier em modo check, com uv `--no-sync`.
- `corepack pnpm@11.15.0 run typecheck` / `make typecheck` — mypy strict seguido de TypeScript `noEmit`, com uv `--no-sync`.
- `corepack pnpm@11.15.0 run doctor` / `make doctor` — diagnóstico read-only/offline do host, manifests, locks, configs e targets, sem materializar Corepack ou `.venv`.
- `corepack pnpm@11.15.0 --config.verify-deps-before-run=false run setup` / `make setup` — bootstrap canônico e único comando autorizado a sincronizar; uv locked inclui grupos pinados de desenvolvimento e auditoria, sem download/managed Python, e pnpm frozen via Corepack.
- `make test` permanece fora do escopo e sob ownership da FOUND-0009.

## Matriz de verificação técnica planejada

### Testes positivos

- parse de `pyproject.toml`, `package.json` e `tsconfig.base.json`; import de `eslint.config.mjs` e `prettier.config.mjs`;
- locks gerados com Python `3.12.10`/uv `0.11.29` e Node `24.18.0`/pnpm `11.15.0`, seguidos de setup locked/frozen;
- doctor read-only; Ruff lint/format-check; mypy strict; ESLint com zero warnings; Prettier check; TypeScript `noEmit`;
- scripts públicos, lifecycle `pre*`, targets Make quando disponível, contagem mínima de targets, proteção contra execução vazia e `git diff --check`;
- fixtures `valid.py` e `valid.ts` processadas por todas as ferramentas aplicáveis;
- setup seguido imediatamente pela suíte e pelos validadores A–G, sem `pip install`, reinstalação intermediária ou movimentação de `node_modules`;
- Fases A–G, readiness e inspeção do diff restrito aos 24 paths.

### Testes negativos

Todos usam diretório/cópia temporária ou stdin e são removidos ao final. Serão exercitados: erro Ruff, divergência Ruff Format, erro mypy, violação ESLint, divergência Prettier, erro tsc, versão/fixture divergente no doctor, comando vazio, Python gerenciado ou incorreto, locks uv e pnpm stale/ausentes/inválidos, Corepack com cache vazio e rede desabilitada, check sem `.venv`, falha/interrupção de readiness sem tocar a projeção real, reordenação das linhas `/package.json`, ordem dos lifecycles `prelint`, `preformat`, `preformat-check`, `pretypecheck` e `presetup`, CRLF/LF, cwd e paths portáveis. A segunda remediação acrescenta: ausência simultânea de `node_modules`/`.venv`, `node_modules` stale, `node_modules` válido sem `.venv`, bootstrap limpo e rejeição pelo doctor de workspace config ausente, divergente (`install`/`false`) ou YAML inválido. Casos por stdin registram bytes UTF-8, line ending, SHA-256, comando, cwd, exit code, stdout e stderr.

## Cobertura da remediação solicitada

| Finding | Reprodução planejada | Estado |
|---|---|---|
| `RVW-FOUND-0008-001` | setup limpo seguido imediatamente pela suíte e validator A sem instalação adicional | `REMEDIATED` |
| `RVW-FOUND-0008-002` | manifests stale, locks ausentes, inválidos, com pin e metadata/importer divergentes | `REMEDIATED` |
| `RVW-FOUND-0008-003` | cache Corepack temporário vazio, rede desabilitada e confirmação de ausência de download | `REMEDIATED` |
| `RVW-FOUND-0008-004` | readiness isolado e suíte completa em cópia temporária, projeção real byte a byte inalterada | `REMEDIATED` |
| `RVW-FOUND-0008-005` | check sem ambos os ambientes falha no guard do pnpm sem materializar `node_modules`; preflight de `.venv` preservado | `REMEDIATED` |
| `RVW-FOUND-0008-006` | mutação por ocorrências semânticas explícitas continua efetiva após reordenação física | `REMEDIATED` |
| `RRV-FOUND-0008-001` | guard `verifyDepsBeforeRun: error`, preflight em duas camadas, bootstrap exclusivo e negativos em temporários | `REMEDIATED` |
| `RRV-FOUND-0008-002` | auditar e substituir todas as contagens stale pela contagem factual final do doctor | `REMEDIATED` |

## Resultado histórico da primeira remediação

- setup locked/frozen PASS, sem `pip install` manual, download de Python ou movimentação de `node_modules`;
- `format-check`, `lint`, `typecheck` e doctor PASS; o doctor ampliado foi revalidado nesta segunda remediação como `81/81` em modo offline/read-only;
- suíte `10-audit` `57/57` PASS com `node_modules` presente;
- readiness isolado `5/5` PASS; SHA-256 real antes/depois `EC33E1F417B470941D84228018AF7E2A8A618E9B4C8EAB40DC346503B4B19B63`;
- manifests stale, locks ausentes/inválidos, cache Corepack vazio e preflight sem `.venv` rejeitados em temporários removidos;
- registry sync, A–G e readiness PASS; Fase F `1.879` linhas, exatamente 23 paths para a ocorrência e `59/59` colisões resolvidas;
- Terceira revisão independente: `APPROVED_FOR_OWNER_REVIEW`; novos findings: nenhum.
- Owner review: `APPROVED_WITH_DEFERRED_RISKS`.
- Linux permanece `DEFERRED_TO_GEO-0004`; Make ausente no Windows é informativo e a proveniência Python é limitada à detecção fail-closed de roots conhecidos.

Esses resultados não encerravam a segunda remediação: a rerevisão demonstrou que o negativo anterior sem `.venv` permitia ao pnpm criar `node_modules` antes do lifecycle. O resultado atual abaixo substitui esse falso PASS sem apagar o histórico.

## Resultado autoral da segunda remediação

- bootstrap canônico limpo PASS; `.venv` e `node_modules` foram criados somente pelo setup, sem `pip install`, download de Python ou alteração dos locks;
- `format-check`, `lint`, `typecheck` e doctor PASS; doctor `81/81`, offline/read-only e sem sync;
- ausência total de ambientes, estado Node stale e `node_modules` válido sem `.venv` foram rejeitados sem instalação implícita;
- workspace config ausente, `install`, `false` e YAML inválido foram rejeitados pelo doctor (`4/4`);
- suíte `10-audit` `57/57` PASS final em `298.675s`, com `node_modules` presente;
- registry sync, A–G e readiness PASS; Fase F `1.880` linhas, exatamente 24 paths e `59/59` colisões resolvidas;
- SHA-256 da projeção readiness antes/depois `60592038D252E4A9377980966541661FBA212EDF1BD244BDD9D96FD55669AA15`;
- Linux permanece `DEFERRED_TO_GEO-0004`; terceira revisão independente e Owner review estão concluídos, sem promover `A0_1_EXIT`, `A0_EXIT`, piloto ou produção.

## Ambiente, pins e compatibilidade

- Python `3.12.10`; uv `0.11.29`; Ruff/Ruff Format `0.15.22`; mypy `2.3.0`.
- Node `24.18.0`; pnpm `11.15.0`; ESLint `10.7.0`; `@eslint/js` `10.0.1`; `typescript-eslint` `8.64.0`; `globals` `17.7.0`; Prettier `3.9.5`; TypeScript `6.0.3`.
- Windows é executado nesta ocorrência. Linux da toolchain é `DEFERRED_TO_GEO-0004`, sem ser declarado PASS.
- Ausência dos runtimes exatos após o primeiro commit documental resulta em `BLOCKED_BY_EXTERNAL_TOOLCHAIN`, sem locks, configs ou falsa evidência.

## Evidência e rollback

A evidência agregada é `/10-audit/evidence/FOUND-0008/A0.1/review.json`, schema `2.0`, com ambiente, hashes raw/LF, comandos, resultados positivos/negativos, stdin, critérios, reviews, riscos, limitações e rollback. A terceira revisão independente está `APPROVED_FOR_OWNER_REVIEW` e `OWNER_REVIEW` está `APPROVED_WITH_DEFERRED_RISKS`; `A0_1_EXIT`, `A0_EXIT`, piloto e produção permanecem não promovidos.

Rollback restaura manifests e locks em conjunto, remove somente configs/fixtures/doctor exclusivos, restaura as linhas `FOUND-0008@A0.1`, `FCR-042` e projeções canônicas, e reexecuta setup/checks/Fases A–G/readiness sem force-push ou reescrita de `main`.

## Critérios canônicos e oráculos

| ID | Tipo | Critério | Oráculo canônico | Teste Fase F | Evidência planejada | Estado |
|---|---|---|---|---|---|---|
| `AC-FOUND-0008-GATE-01` | `ISSUE_GATE` | não inventa requisito de produto ainda não aprovado na Fase B; | Comparar diff com issue, baseline, contrato e ADR; nenhuma capacidade fora do escopo pode ser introduzida. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0008/A0.1/review.json#/criteria/AC-FOUND-0008-GATE-01` | `PASS` |
| `AC-FOUND-0008-GATE-02` | `ISSUE_GATE` | respeita multi-tenancy, autorização, proveniência e imutabilidade aplicáveis; | Testes/revisão de arquitetura demonstram tenant scoping, autorização, lineage e imutabilidade aplicáveis. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0008/A0.1/review.json#/criteria/AC-FOUND-0008-GATE-02` | `PASS` |
| `AC-FOUND-0008-GATE-03` | `ISSUE_GATE` | não cria dependência circular, função redundante ou módulo genérico sem owner; | Validator de dependências/ownership passa sem ciclos, duplicidade de owner ou módulo genérico sem responsável. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0008/A0.1/review.json#/criteria/AC-FOUND-0008-GATE-03` | `PASS` |
| `AC-FOUND-0008-GATE-04` | `ISSUE_GATE` | lint/typecheck/test/doctor aplicáveis passam; | Executar os comandos normativos do sprint (`make lint`, `make test`, `make doctor` e checks aplicáveis); retorno zero, sem skip não justificado. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0008/A0.1/review.json#/criteria/AC-FOUND-0008-GATE-04` | `PASS` |
| `AC-FOUND-0008-GATE-05` | `ISSUE_GATE` | revisão independente concluída; | Aprovação registrada por reviewer independente sem blocker aberto. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0008/A0.1/review.json#/criteria/AC-FOUND-0008-GATE-05` | `PASS` |
| `AC-FOUND-0008-GATE-06` | `ISSUE_GATE` | evidências anexadas ao handoff. | Inspecionar handoff e evidências: ids, hashes, lineage/correlation, comandos e resultados registrados. | `ISSUE_COMPLETENESS_REVIEW` | `/10-audit/evidence/FOUND-0008/A0.1/review.json#/criteria/AC-FOUND-0008-GATE-06` | `PASS` |

## Gate por ocorrência

| Ocorrência | Papel | Critério de responsabilidade | Autoridade de encerramento |
|---|---|---|---:|
| `FOUND-0008@A0.1` | `IMPLEMENTATION_OWNER` | Fixar ferramentas e comandos reprodutíveis para Python e TypeScript. | YES |

## Evidências mínimas

- resultado bruto e resumo dos testes;
- versão/commit/ambiente;
- fixtures e hashes aplicáveis;
- diff de contratos/migrations quando aplicável;
- review independente e rollback;
- vínculo inequívoco com cada `criterion_id`.
