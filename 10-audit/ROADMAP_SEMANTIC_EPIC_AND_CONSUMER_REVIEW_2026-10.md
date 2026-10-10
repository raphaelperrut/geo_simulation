# Revisão semântica e consumidores de Closure Sprint — 2026-10-10

> Status: PROPOSTA, NÃO NORMATIVO. Project v2 #2: Geo Simulation — Delivery. Não executar cutover.

## Validação com o inventário Project v2 entregue pelo Owner

- Snapshot do Project: 253 itens, dos quais 230 issues com IDs canônicos distintos.
- As 230 issues possuem valor atual de `Closure Sprint`; estados preservados.
- 26 épicos candidatos passam a ter associação proposta após corrigir um defeito da matriz inicial: **GEO-1801, GEO-1802 e GEO-1803** são classificação raster e pertencem a `EPIC-CAND-008-01`; **GEO-1901, GEO-1902, GEO-1903 e GEO-1904** são vetorização e pertencem a `EPIC-CAND-008-02`.
- A versão anterior atribuía todos os 7 itens a `008-02`, deixando `008-01` vazio.
- Confrontação total de IDs: 230/230, sem duplicidade. Associação é candidata; não confundir essa validação estrutural com revisão individual de escopo e aceite.
- Restam **23 itens de Project não-canônicos**: épicos históricos/tracking e issues técnicas. Não converter ou remover automaticamente.

## Consumidores consultados na main

1. `04-engineering/github/import_sprint_issues.py`: recebe sprint por CLI e usa `sprints` do CSV fonte para importar issue e atribuir milestone do sprint. Não foi encontrado consumo direto de **Closure Sprint** do Project v2 nesse script.
2. `04-engineering/github/bootstrap_repository.ps1`: opera milestones de A0, sem evidência de acesso ao campo **Closure Sprint**.
3. `02-product/SPRINT_OUTCOMES_CATALOG.md`: define resultados e IDs dos 35 sprints, com implicações de governança para documentação e sincronizadores.

Esta verificação cobre esses arquivos; **não demonstra ausência de outros consumidores no repositório inteiro ou em scripts externos**. A busca de código da conexão não devolveu resultados para `Closure Sprint` / `closure_sprint`; isso NÃO constitui teste exaustivo de inexistência.

## Busca local obrigatória antes da migração

Na raiz do repo, usando ripgrep:

```powershell
rg -n --hidden --glob '!.git/**' --glob '!node_modules/**' --glob '!.venv/**' '(Closure Sprint|closure[_ ]?[Ss]print|SPRINT_OUTCOMES_CATALOG|milestone|sprint_identity|A0_EXIT)' .
```

Revisar especialmente código de `10-audit/`, workflows de `.github/`, automações `04-engineering/github/`, dossiês e integrações externas.

## Decisão de modelagem

- Manter **Closure Sprint** histórico com 35 opções, intocado.
- `Delivery Sprint` com 12 opções é **proposta** de nova visualização, não substituição nem mutação automática.
- Épicos funcionais requerem relação issue→epic e regras para evidências parciais, não basta copiar etiquetas existentes.
- Preparar plano idempotente por IDs reais de Project item/field/option; rollback baseado em snapshot, com lock e verificação de valor anterior antes da escrita.
- Nenhuma atualização automática de milestones. As 13 divergências entre milestone inicial e closure authority são mantidas para análise.

**NO-GO para cutover remoto e merge neste momento.**
