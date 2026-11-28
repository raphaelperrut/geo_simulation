# Procedimento de inventário GitHub Projects v2 — somente leitura

> Status: PROPOSTA DE COLETA. Não executar alterações em campos, status, milestones, épicos, issues ou Project. Aplicável ao Project v2 `raphaelperrut/3` usado como referência de organização, **confirmar se este é o Project do GEO_SIMULATION antes de executar**.

## Limitação observada e objetivo

A conexão GitHub desta auditoria permite inspecionar o repositório, suas issues, milestones **embutidos nas issues**, e ações de CI, mas não oferece leitura dos campos e itens do GitHub Projects v2. Não declarar seus valores auditados até receber exportação via GitHub CLI autenticado. A consulta de milestones revelou 35 nomes distintos e 13 divergências com a closure authority prevista, conforme `10-audit/history/ROADMAP_MILESTONE_RECONCILIATION_2026-10.md`.

## Pré-condições de privacidade e escopo

- Executar **localmente** no ambiente Windows de quem já tem acesso ao Project, sem compartilhar tokens no chat, em commits ou em issues.
- Confirmar o endereço do Project do GEO_SIMULATION. O Project `raphaelperrut/3` foi citado anteriormente como referência do DSGeorref; **não presumir que seja o quadro do GEO_SIMULATION**.
- Verificar `gh --version`, `gh auth status`, `gh project list --owner raphaelperrut` e identificar o **número do Project GEO_SIMULATION**.
- Se a CLI indicar escopo insuficiente, seguir somente o fluxo oficial de `gh auth refresh` para o escopo de leitura exigido, mantendo o token fora da conversa. Não conceder escrita desnecessária.
- Evitar comprometer export bruto de itens de Project no repositório; pode conter dados internos. Armazenar fora da árvore Git e revisar/redigir campos sensíveis.

## Comandos de coleta (PowerShell, read-only)

Substituir `<PROJECT_NUMBER>` pelo número confirmado na listagem. Não copiar literalmente os sinais `<` e `>` ao usar PowerShell.

```powershell
gh --version
gh auth status
gh project list --owner raphaelperrut
$projectNumber = 0  # substituir pelo número CONFIRMADO para GEO_SIMULATION
if ($projectNumber -le 0) { throw "Confirme o numero do Project GEO_SIMULATION." }
$export = Join-Path $env:USERPROFILE "geo_simulation_project_inventory"
New-Item -ItemType Directory -Force -Path $export | Out-Null
gh project view $projectNumber --owner raphaelperrut --format json | Out-File -Encoding utf8 (Join-Path $export "project.json")
gh project field-list $projectNumber --owner raphaelperrut --format json --limit 200 | Out-File -Encoding utf8 (Join-Path $export "fields.json")
gh project item-list $projectNumber --owner raphaelperrut --format json --limit 1000 | Out-File -Encoding utf8 (Join-Path $export "items.json")
```

`--limit 1000` não garante exaustividade caso o Project contenha mais itens. Comparar o total informado pelo Project com os itens exportados e paginar/ajustar o método se necessário. Se algum comando falhar por permissão ou versão da CLI, guardar a mensagem de erro (sem tokens) e interromper a coleta, sem alternativas que ampliem autorização automaticamente.

## Verificações sobre o snapshot

1. Conferir `project.id`, número, owner, URL, total de itens, data e comando de captura.
2. Inventariar `fields` com ID estável, nome, tipo, opções e valores (Status, Sprint, Epic, dependências e campos personalizados), sem presumir nomenclatura.
3. Inventariar `items` com item ID, issue ID/URL, repo, campos, estado, milestone e pais/filhos, quando disponíveis.
4. Reconciliar itens pertencentes a `geo_simulation` com os 230 IDs canônicos (não misturar itens do DSGeorref).
5. Registrar itens ausentes, duplicados, campos ausentes, opções inválidas e referências órfãs.
6. Gerar dry-run de antes/depois, por ID de item e ID de campo; identificar quais mudanças exigem nova opção e quais apenas selecionam opção existente.
7. Produzir snapshot verificável, plano reversível e approval gate antes de qualquer escrita remota.

## Critérios para decisão

- **GO para próxima revisão**: inventário completo, Project correto confirmado, campos reais identificados, 230 vínculos reconciliados ou exceções explicitamente auditadas.
- **NO-GO para cutover**: export incompleto, Project diferente, fechamento parcial perdido, campos desconhecidos, dependências inválidas ou falta de autorização do Owner.

## CI e PR

Este procedimento é documentação informativa; não altera CI, configurações ou o contrato de dados do Project. A PR #301 permanece Draft até que o inventário real seja reconciliado.
