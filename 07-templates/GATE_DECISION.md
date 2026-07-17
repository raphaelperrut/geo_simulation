# Decisão de gate — <GATE_ID>

- **Data:** `<YYYY-MM-DD>`
- **Decisor:** `<nome/papel>`
- **Decisão:** `GO | GO_WITH_CONDITIONS | NO_GO`
- **Escopo:** `<A0_START | A0_EXIT | PILOT_BUILD_START | PILOT_LAUNCH | PRODUCTION>`
- **Baseline/commit:** `<sha>`
- **Validade:** `<data ou evento de expiração>`

## Evidências avaliadas

| Evidência | Caminho/hash | Estado | Validade |
|---|---|---|---|
| `<id>` | `<path / sha256>` | `PASS/FAIL/NOT_EXECUTED` | `<data>` |

## Condições e riscos aceitos

- `<condição objetiva, owner e prazo>`

## Itens que permanecem bloqueados

- `<escopo não autorizado por esta decisão>`

## Aprovações

- Owner: `<assinatura/decisão>`
- Reviewer independente: `<assinatura/decisão>`
- Security/DPO/SRE/FinOps, quando aplicável: `<assinatura/decisão>`
