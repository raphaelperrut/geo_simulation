# Biblioteca de prompts para Codex

## Planejar issue

```text
Planeje a issue <ID> do sprint <SPRINT>. Leia AGENTS.md, status, issue, dependências,
ADRs, contratos, file plan e test plan. Não edite arquivos.
Liste invariantes, arquivos autorizados, etapas, testes, evidências, riscos e rollback.
```

## Implementar issue

```text
Implemente somente <ID>, conforme o plano aprovado. Não amplie requisitos.
Altere somente arquivos autorizados; se precisar sair do file plan, pare e explique.
Execute checks reais. Não marque evidência como PASS sem execução.
```

## Review independente

```text
Revise o diff de <BRANCH> contra main para a issue <ID>.
Use requisito, ADRs, contratos, file plan e test plan como oráculo.
Procure bugs, segurança, boundaries, tenant isolation, compatibilidade, migration,
rollback, testes insuficientes e evidência inventada. Não edite. Classifique severidade.
```

## Corrigir CI

```text
Reproduza a falha de CI, identifique causa raiz e aplique a menor correção válida.
Não desabilite check, não reduza cobertura, não transforme erro em skip e não amplie escopo.
```

## Atualizar evidência

```text
Prepare a evidência de <ID> usando somente comandos e resultados realmente executados.
Inclua commit, ambiente, criterion_id, comando, exit code, artefatos/hashes, reviewer,
riscos e rollback. Preserve NOT_EXECUTED quando não houver prova.
```

## Preparar PR

```text
Preencha o template de PR para <ID>: resultado, fora de escopo, ADRs, contratos,
arquivos, migrations, testes/resultados, segurança/LGPD, evidências, riscos e rollback.
Não declare DONE se algum gate estiver pendente.
```

## Review de sprint

```text
Faça a revisão do sprint <SPRINT> no encadeamento Sprint → Issue → Dependências →
Arquivos → API → Banco → Frontend → Geo → IA → Testes → Artefatos → Critérios → Review.
Indique PASS, CHANGES_REQUESTED ou BLOCKED com evidências.
```
