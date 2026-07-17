# Plano mestre de execução

## Estado de entrada

As Fases A e B estão concluídas e aprovadas após revalidação. A próxima etapa liberada é A0.1; nenhum sprint funcional pode começar antes de A0.1–A0.4 `PASS` e autorização explícita do Owner.

## Fluxo

1. Owner conclui e aprova a Fase B.
2. Tech Lead planeja A0.1 sem ampliar requisitos.
3. A0.1 é executado primeiro; após seu `PASS`, A0.2 e A0.3 podem avançar em paralelo somente com ownership e contratos não sobrepostos; A0.4 inicia após `PASS` de ambos, sempre com reviews independentes.
4. Contratos e migrations centrais são serializados e possuem owner único.
5. Após A0.4 PASS, Owner autoriza ou bloqueia o Sprint 0.1.
6. Em cada sprint, Tech Lead cria plano, QA deriva testes, agentes trabalham em branches/worktrees e o Integrador verifica migrations/rollback.
7. Reviewer audita escopo, arquitetura, segurança, licenças, policies, mocks e evidências.
8. Owner aceita ou devolve com blockers objetivos.

## Paralelização segura

Só paralelizar tarefas com contratos estáveis, conjuntos de arquivos não sobrepostos e dependências explícitas. Não paralelizar alterações na mesma migration, contrato público, agregado de domínio, registry ou policy central.

## Regra de contexto

Cada agente recebe: `START_HERE`, status, requisitos aprovados, guia do agente, sprint, issues atribuídas, contratos e ADRs relevantes. O roadmap integral é referência histórica, não prompt padrão.


## Regra DDD da Fase C

Trabalho paralelo é atribuído por Bounded Context e arquivos do contexto. Uma issue cross-context possui um primary owner e contratos congelados; não autoriza edição simultânea de schemas/aggregates de vários contextos pelo mesmo agente sem plano de integração. Consulte ADR-041 e `03-architecture/ddd/`.
