# Checklist de início da implementação — Sprint A0.1

**Versão:** 1.0  
**Data:** 2026-07-16  
**Gate:** `A0_START`  
**Estado:** `READY_TO_START_WITH_OWNER_AUTHORIZATION`

## Finalidade

Este checklist autoriza o início da **fundação arquitetural A0.1**. Ele não autoriza funcionalidades de produto, lançamento do piloto nem produção. O produto funcional só começa depois de `A0_EXIT=PASS`; piloto e produção possuem gates próprios.

## Pré-condições obrigatórias

- [ ] Owner registra decisão explícita `GO` para `A0_START`.
- [ ] Tech Lead, Platform Owner, QA independente e reviewer de segurança são nomeados.
- [ ] Branch protection, revisão obrigatória e `CODEOWNERS` serão ativados antes do primeiro merge.
- [ ] Ambiente de desenvolvimento está isolado de dados reais e credenciais produtivas.
- [ ] Nenhum arquivo futuro está sendo tratado como já implementado; o estado inicial permanece `NOT_STARTED`.

## Ordem executável

A ordem normativa é:

```text
FOUND-0001
  ├─ FOUND-0002 ... FOUND-0007
  ├─ FOUND-0008
  ├─ FOUND-0009
  ├─ FOUND-0010
  ├─ FOUND-0011
  ├─ FOUND-0012
  └─ FOUND-0013
          ↓
      FOUND-0014
```

As dependências detalhadas permanecem em [`PHASE_F_DEPENDENCY_MATRIX.csv`](../10-audit/PHASE_F_DEPENDENCY_MATRIX.csv). `FOUND-0014` só pode emitir PASS quando todos os critérios e evidências do A0.1 estiverem completos.

## Toolchain reprodutível

Antes de aceitar código:

- [ ] Fixar versões exatas de Python e Node em `.python-version` e `.node-version`.
- [ ] Fixar gerenciadores e políticas em `pyproject.toml`, `package.json` e `.npmrc`.
- [ ] Gerar e versionar `uv.lock` e `pnpm-lock.yaml`.
- [ ] Configurar `tsconfig.base.json`, lint, formatter, typecheck e testes.
- [ ] Registrar versões efetivas, SO, arquitetura e hashes no artefato de evidência.

## Controle de arquivos compartilhados

- [ ] Consultar [`PHASE_F_FILE_COLLISION_REGISTER.csv`](../10-audit/PHASE_F_FILE_COLLISION_REGISTER.csv) antes de modificar arquivos centrais.
- [ ] `FOUND-0001` cria a baseline de `CODEOWNERS`, `Makefile` e `pyproject.toml`.
- [ ] `FOUND-0008` modifica `Makefile` e `pyproject.toml` somente após `FOUND-0001`.
- [ ] `FOUND-0011` modifica `CODEOWNERS` somente após `FOUND-0001`.
- [ ] Uma única pull request por vez pode alterar cada arquivo central dentro do sprint.

## Evidência e encerramento

Cada issue deve produzir o `review.json` previsto em seu plano, contendo no mínimo:

- commit e árvore de origem;
- comandos executados e códigos de saída;
- testes e critérios exercitados;
- hashes dos artefatos;
- responsável pela execução;
- reviewer independente e decisão;
- data de validade ou gatilho de reexecução.

## Comandos de verificação da baseline documental

```bash
python 10-audit/sync_contract_registry.py --check
python 10-audit/validate_phase_a.py
python 10-audit/validate_phase_b.py
python 10-audit/validate_phase_c.py
python 10-audit/validate_phase_d.py
python 10-audit/validate_phase_e.py
python 10-audit/validate_phase_f.py
python 10-audit/validate_phase_g.py
python 10-audit/validate_final_readiness.py
```

## Critério de saída do A0.1

`FOUND-0014=PASS` exige todos os critérios do sprint, evidências válidas, ausência de violações de boundaries e revisão independente. Só então A0.2 e A0.3 podem começar em paralelo.
