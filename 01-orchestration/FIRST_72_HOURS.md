# Primeira sequência operacional após a Fase A

## Passo 1 — concluir a Fase B

Conduzir a revisão de requisitos e produzir requisitos funcionais e não funcionais verificáveis, prioridades, critérios quantitativos, riscos e matriz de rastreabilidade. Não iniciar implementação funcional.

## Passo 2 — preparar o A0.1

Após `REQUIREMENTS_REVIEW: COMPLETE`, usar [prompt histórico de abertura](../10-audit/history/01-orchestration/starter-prompts/00-START-SPRINT.md) com:

- sprint A0.1;
- FOUND-0001 a FOUND-0014;
- ADRs 011–013, 037–038 e demais aplicáveis;
- `MONOREPO_LAYOUT.md`, boundaries, dependency rules e contratos afetados.

## Passo 3 — executar a etapa A0 em sequência

A0.1 → (A0.2 || A0.3) → A0.4. A0.2 e A0.3 só paralelizam após A0.1 `PASS`, com contratos estáveis, owners não sobrepostos e migrations/schemas centrais sob owner único. A0.4 depende do `PASS` de ambos.

## Passo 4 — gate para o roadmap de produto

Somente após Fase B completa, A0.4 PASS e autorização explícita do Owner, abrir o Sprint 0.1. Executar lint, typecheck, tests, contract tests, doctor e documentar rollback em cada integração.
