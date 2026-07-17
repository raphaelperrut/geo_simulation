# Evidências executadas da Fase G

Este diretório recebe somente evidências produzidas por execução real. O planejamento vive em `PHASE_G_WORK_PACKAGES.csv`; o estado canônico vive em `PHASE_G_EVIDENCE_REGISTER.csv`.

## Regra

- `NOT_EXECUTED` não exige arquivo e nunca equivale a `PASS`.
- `PASS` exige arquivo JSON conforme `evidence-record.schema.json`, hash SHA-256, ambiente, timestamps, resultados, aprovadores independentes e `valid_until`.
- Mudança material ou vencimento altera o registro para `EXPIRED` até nova execução.
- Evidência documental não promove piloto ou produção quando o gate exige benchmark, restore, drill, pentest ou rehearsal.
