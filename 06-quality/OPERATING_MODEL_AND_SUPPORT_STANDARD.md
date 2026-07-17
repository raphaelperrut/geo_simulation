# Operating model, suporte, on-call e bus factor

- **Status:** `APPROVED AS PRE-IMPLEMENTATION CONTROL`
- **Data:** 2026-07-16
- **ADRs relacionados:** ADR-079 e ADR-080

## 1. Papéis mínimos

Owner executivo, Product Owner, Tech Lead, SRE/Platform, Security/Legal, Data/Storage, Identity, Geo, AI/ML, QA/Benchmark e Support possuem RACI explícito para release, incidente, restore, rollback e comunicação.

## 2. Piloto

Antes do `PILOT_LAUNCH` devem existir: horário de suporte, canal, severidades, responsável primário/secundário, procedimento de interrupção do piloto, restore/rollback mínimo, limites de usuários/tenants/dados e comunicação de indisponibilidade.

## 3. Produção

- on-call ou cobertura compatível com o SLO declarado;
- matriz de escalação e autoridade de incidente;
- runbooks exercitados por pessoa diferente do autor;
- service accounts em vez de credenciais pessoais;
- break-glass com expiração e auditoria;
- bus factor mínimo 2 para banco, storage/restore, identidade, deploy, fila e GPU;
- revisão trimestral de acessos, owners e contatos;
- post-incident review sem culpabilização, com ações rastreadas.

## 4. Capacidade humana

TCO inclui horas de operação, suporte, segurança, atualização de modelos, patching, observabilidade, backups e exercícios. Sem staffing e janela de suporte aprovados, o sistema não possui capacidade operacional, ainda que o hardware suporte a carga.

## 5. Evidência

RACI, rota de escalação, calendário/cobertura, roster primário/secundário, tabletop, execução de runbook por segundo operador, access review e owner sign-off. Evidência expira com mudança material de equipe ou suporte.
