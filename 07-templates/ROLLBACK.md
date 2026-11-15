# Rollback

> Template fundacional (FOUND-0012). Preencha antes do merge e anexe ao [HANDOFF.md](HANDOFF.md). Não inventa processo de produto; descreve apenas o retorno da entrega.

## Identificação

- Issue / ocorrência / sprint:
- Commit/PR a reverter:
- Owner do rollback (SRE/QA):
- Correlation id / lineage:

## Escopo do retorno

- Arquivos, configurações, manifestos e lockfiles afetados:
- Migrations / dados afetados (ou `N/A`; dados imutáveis e proveniência não são apagados):
- Impacto em tenants, autorização e contratos publicados (ou `N/A`):

## Procedimento

| Passo | Comando exato | Resultado esperado |
|---|---|---|
| 1 |  |  |

## Gatilhos e decisão

- Condições que acionam o rollback:
- Quem autoriza:

## Verificação pós-rollback

| Comando | Exit code esperado | Resultado obtido |
|---|---:|---|
| `make lint` | 0 |  |
| `make typecheck` | 0 |  |
| `make test` | 0 |  |
| `make doctor` | 0 |  |

## Riscos e lacunas

- Riscos do próprio rollback:
- Lacunas conhecidas:
