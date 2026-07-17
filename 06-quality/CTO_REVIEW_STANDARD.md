# Padrão de CTO Review — Fase G (revalidado v2)

- **Status:** `APPROVED`
- **Data:** 2026-07-16
- **Escopo:** arquitetura, operação, segurança, privacidade, viabilidade econômica e risco de investimento
- **Natureza:** gate documental pré-implementação; não comprova capacidade operacional

## Objetivo

Decidir se o desenho é financiável, operável, reversível e defensável. A revisão verifica tecnologia, custo, dependências, equipe, recuperação, segurança, privacidade e governança de promoção.

## Perguntas obrigatórias

1. gargalos e saturação; 2. locks/contenção; 3. dependências escondidas; 4. vendor lock-in/saída; 5. escala/failure domains; 6. TCO e custo unitário; 7. GPU/runtime; 8. latência/SLO; 9. fila/fairness/admission; 10. backup/DR; 11. migração/rollback; 12. auditoria; 13. observabilidade; 14. segurança e malicious inputs; 15. LGPD/classificação/residência; 16. versionamento/depreciação; 17. operating model, suporte e bus factor.

## Classes de parecer

| Parecer | Significado |
|---|---|
| `NO_GO` | risco estrutural/econômico sem mitigação aceitável |
| `GO_WITH_CONDITIONS` | desenho financiável; evidências ainda pendentes |
| `GO_PILOT` | piloto efetivamente autorizado dentro de limites e após gate próprio |
| `GO_PRODUCTION` | gates executados, válidos e aprovados |

## Decisão vigente

- revisão documental: `GO_WITH_CONDITIONS`;
- início de A0.1: `GO`, sujeito à autorização do Owner;
- saída de A0 e início do Sprint 0.1: `NOT_EXECUTED`;
- lançamento do piloto: `NO_GO_CURRENTLY` até Sprint 1.12 e work packages mínimos;
- produção: `NO_GO_CURRENTLY`.

A conclusão de A0 não significa que um piloto funcional exista e não autoriza disponibilização a usuários.

## Evidências mínimas

Benchmark/capacidade; TCO calibrado; GPU qualification; filas; restore imutável e ransomware drill; migration/rollback; SLI/error budget; audit reconciliation; threat model/pentest/malicious-input tests; treatment/residency registers; DSAR/incident tabletop; support/on-call; exit rehearsal; aprovação executiva.

## Governança

Aplicam-se `PHASE_G_EVIDENCE_AND_PROMOTION_STANDARD.md`, `PHASE_G_WORK_PACKAGES.csv` e `PHASE_G_EVIDENCE_REGISTER.csv`. O validator confere estrutura e referências, mas nunca converte plano em execução.
