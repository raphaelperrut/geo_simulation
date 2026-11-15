# Contribuindo

1. Leia `AGENTS.md` e `00-governance/START_HERE.md`.
2. Trabalhe em uma issue aprovada e em uma branch curta.
3. Consulte ADRs, contratos, file plan e test plan.
4. Não introduza requisitos, tecnologias ou integrações não aprovadas.
5. Use o template de pull request e inclua testes, evidências, riscos e rollback.
6. Nenhum `BLOCKER/HIGH` pode permanecer aberto no merge.
7. Commits e PRs seguem Conventional Commits com o ID da issue.

Consulte `01-orchestration/IMPLEMENTATION_OPERATIONS_GUIDE.md` para o fluxo completo.

## Regeneração documental

Use issue > file plan > test plan para reconciliar divergências (ADR-083).
Registre no file plan os paths necessários, inclusive configs, manifestos,
locks, Makefile e testes. Ao materializar um `PLANNED_NOT_CREATED`, crie o
arquivo e altere a linha para `EXISTS` no mesmo PR; preserve ownership e
reconcilie matrizes e registros na mesma parte.

Após atualizar fontes canônicas, execute no ambiente preparado:

```bash
.venv/bin/python 10-audit/sync_contract_registry.py
for phase in a b c d e; do
  .venv/bin/python "10-audit/validate_phase_$phase.py" || exit 1
done
```

Após essas execuções PASS, atualize na atestação
`10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json` os hashes SHA-256 dos
scripts e resultados efetivamente executados (texto UTF-8 com finais LF),
registrando a data real de verificação. Preserve os hashes das dependências
executadas. Não copie um PASS sem executar o validator correspondente.

```bash
.venv/bin/python 10-audit/validate_phase_f.py &&
.venv/bin/python 10-audit/validate_phase_g.py > 10-audit/phase-g-validation.json &&
.venv/bin/python 10-audit/validate_final_readiness.py --update
.venv/bin/python 10-audit/sync_contract_registry.py --check
.venv/bin/python 10-audit/validate_final_readiness.py --check
```

Execute também pytest e as nove verificações de CI antes de declarar verde.
Contagens de ADRs devem vir da matriz corrente da Fase D, com reconciliação do
catálogo, registro e baseline de release; não substitua uma contagem fixa por
um intervalo permissivo. A regeneração não altera regras de segurança,
workflows ou formatos de branch e título de PR.

### File plan — vmpipe e0f401b2597b / ADR-083

Owner de escopo: Owner humano; writer: sessão vmpipe atual. Operações: criar
ADR-083; atualizar os documentos desta parte e, por consequência direta,
os paths adicionais abaixo (autorização explícita do Owner):

- `10-audit/AR_MANDATORY_ADR_MAPPING.md`;
- `10-audit/PHASE_C_ADR_CONTEXT_MATRIX.csv`;
- `10-audit/PHASE_D_ADR_MATRIX.csv`;
- `10-audit/validate_phase_c.py`, `10-audit/validate_phase_d.py`,
  `10-audit/validate_phase_g.py`;
- `06-quality/RELEASE_GATES.md`: somente contagem da baseline, sem alterar gates;
- `10-audit/PHASE_F_LEGACY_VALIDATION_ATTESTATION.json`;
- `10-audit/phase-a-validation.json`, `10-audit/phase-b-validation.json`,
  `10-audit/phase-c-validation.json`, `10-audit/phase-d-validation.json`,
  `10-audit/phase-e-validation.json`, `10-audit/phase-f-validation.json`,
  `10-audit/phase-g-validation.json`, `10-audit/final-readiness-validation.json`;
- `10-audit/tests/test_phase_f_shared_path_validation.py`: substituir a
  contagem fixa de dependências por confronto das arestas canônicas/projetadas;
- artefatos derivados do `sync_contract_registry.py`, se houver diff factual.

Test plan: comando completo de CI fornecido na tarefa (pytest + nove checks).
Rollback: reverter apenas o diff desta ocorrência antes da integração.

### Handoff factual — ADR-083

Verificação em 2026-11-15T14:16:57+00:00, Linux,
branch `vmpipe/e0f401b2597b`, Python 3.12.10, Node 24.18.0,
pnpm 11.15.0 e uv 0.11.29. Sem commit, push ou merge nesta sessão.

- Regeneração executada: `sync_contract_registry.py` (124 projeções
  sincronizadas), validators A–G e `validate_final_readiness.py --update`:
  todos rc=0/PASS. A atestação A–E usa hashes dos scripts e resultados
  efetivamente executados; o JSON G foi salvo da saída real do validator.
- Comando completo de CI da tarefa, com as mesmas nove verificações e pytest:
  rc=0. Pytest: 217 passed, 1 skipped, 241 subtests passed.
  Architecture unittest, boundaries, Ruff check, Ruff format, mypy, typecheck,
  doctor (82/82), governança e roadmap unittest: rc=0 cada.
- Ambiente: `UV_CACHE_DIR=/tmp/vmpipe-e0f401-uv-cache` e
  `PNPM_HOME=/tmp/vmpipe-e0f401-pnpm` (cópia do store existente), pois os
  caches originais são somente leitura. As tentativas anteriores falharam
  nessa restrição ambiental; não houve instalação de novas dependências.
  Logs da execução local: `/tmp/ci-*.log`; regeneração:
  `/tmp/regen-phase-*.log` e `/tmp/regen-final.log`.
- Contagens reconciliadas: 82 → 83 ADRs e 81 → 82 Accepted pela inclusão de
  ADR-083; 1 Superseded permanece. Fase C: 43 → 44 registros pela emenda
  PLATFORM; Fase D: 41 → 42 adições à baseline histórica de 41.
  O teste de dependências substitui 80 fixo pelas arestas canônicas reais.
- Fases E e F foram executadas e seus JSONs permaneceram idênticos; ausência
  de diff nesses arquivos representa resultado inalterado.
- Sem diff em `.github/`, segurança ou formatos de branch/título de PR.
  Próximo responsável: vmpipe para publicação; review e gates de integração
  continuam necessários. CI remoto não foi executado nesta sessão.
  Rollback: reverter somente as alterações isoladas desta ocorrência.
