# Governança de evidências e promoção — Fase G

- **Status:** `APPROVED AS PRE-IMPLEMENTATION CONTROL`
- **Data:** 2026-07-16
- **Natureza:** separa desenho, implementação, evidência e decisão executiva

## 1. Estados independentes

Cada controle possui três estados, que não podem ser colapsados:

1. `documentary_state`: o controle foi especificado e rastreado;
2. `implementation_state`: o mecanismo existe no runtime;
3. `evidence_state`: o mecanismo foi executado e aprovado em ambiente identificável.

`COMPLETE / NOT_STARTED / NOT_EXECUTED` significa revisão documental concluída e **nenhuma prontidão operacional comprovada**.

## 2. Sequência de promoção

`A0_START → A0_EXIT → PILOT_BUILD_START → PILOT_LAUNCH → PRODUCTION`.

- `A0_START` autoriza somente A0.1.
- `A0_EXIT` autoriza o Owner a iniciar o Sprint 0.1; não autoriza piloto externo.
- `PILOT_BUILD_START` inicia a construção do MVP.
- `PILOT_LAUNCH` ocorre somente após Sprint 1.12 e controles mínimos executados.
- `PRODUCTION` ocorre após Sprint 3.5 e todos os gates aplicáveis `PASS` e válidos.

## 3. Work packages

`10-audit/PHASE_G_WORK_PACKAGES.csv` é o plano canônico. Cada pacote exige milestone, sprints/issues existentes, owner, aprovador independente, gates bloqueados, caminho de evidência, validade e gatilho de reexecução.

## 4. Evidência

O registro canônico é `10-audit/PHASE_G_EVIDENCE_REGISTER.csv`.

- `NOT_EXECUTED`: nenhum ensaio realizado;
- `PASS`: ensaio realizado, artefato/hash/ambiente/resultados/aprovações presentes;
- `FAIL`: ensaio executado e não aprovado;
- `EXPIRED`: já foi aprovado, mas venceu ou houve mudança material;
- `WAIVED`: somente para requisito não regulatório, com prazo, risco e assinatura Owner+CTO; não é permitido para isolamento cross-tenant, restore crítico ou obrigação legal aplicável.

## 5. Validade e reexecução

A validade é definida por pacote. Mesmo antes do vencimento, a evidência expira após mudança de topologia, major release, modelo/checkpoint/runtime, provider crítico, categoria de dados, política, incidente severo ou outro `rerun_trigger` aplicável.

## 6. Aprovação

O executor não pode ser o único aprovador. Produção exige Owner/CTO, SRE, Security/Legal e responsável financeiro nas áreas aplicáveis. A aprovação registra risco residual e exceções com data de expiração.

## 7. Regra contra falso positivo

O validator comprova consistência documental e ausência de referência órfã. Ele não cria arquivos de evidência, não muda `NOT_EXECUTED` para `PASS` e não autoriza promoção.
