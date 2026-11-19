# ADR-084 — Waiver formal de revisão humana independente (Owner desenvolvedor único)

- **Status:** Accepted
- **Data:** 2026-11-16
- **Decisores:** Owner (@raphaelperrut)
- **Fase:** Arquitetura — emenda controlada pós-Fase G
- **Escopo:** PLATFORM
- **Classe:** Governança/processo de entrega
- **Issues:** FOUND-0001
- **Issue de origem (GitHub):** #338 — cobre retroativamente #93 a #96, #102 e outras que citaram o waiver A0_1 após A0_1_EXIT
- **Depende de:** ADR-064, ADR-083
- **Supersede / Amends:** Amends o rótulo de waiver `WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` (que permanece válido para evidências A0.1) sem reabrir decisões anteriores.
- **Registro:** 03-architecture/DECISION_REGISTER.md

## Contexto

O Owner é o único desenvolvedor do repositório; não existe segunda pessoa para
revisão humana independente. O waiver anterior era rotulado
`WAIVED_BY_OWNER_FOR_A0_1_IMPLEMENTATION` e expirava em `A0_1_EXIT`, mas issues
posteriores continuaram citando-o após essa expiração. A decisão do Owner (issue #338) de
2026-11-16 está aceita; este ADR apenas a registra e ajusta validadores e
templates de forma aditiva.

## Drivers

- Impossibilidade prática de revisão humana independente com um único desenvolvedor.
- Rótulo A0_1 expirado, mas ainda referenciado por issues posteriores.
- Necessidade de controles compensatórios verificáveis e de nunca representar o waiver como `PASS`.
- Reversibilidade: o waiver deve poder ser revogado ou encerrado com a entrada de um segundo revisor.

## Opções avaliadas

- A: manter o waiver A0_1 e renová-lo issue a issue;
- B: bloquear toda integração até existir revisor humano independente;
- C: tratar a revisão por IA como revisão humana independente (rejeitada: viola `Codex review != review humano independente`);
- D: dispensar qualquer revisão em solo (rejeitada: sem controles compensatórios);
- E: waiver geral formal com controles compensatórios (escolhida).

## Decisão

Adotar a opção E. O estado do gate de revisão independente passa a ser
`HUMAN_INDEPENDENT_REVIEW = WAIVED_BY_OWNER_SOLO_DEV`, substituindo o rótulo
A0_1 para novas evidências. Controles obrigatórios:

1. revisão cruzada por IA de fornecedor diferente do autor (Claude, DeepSeek ou Codex), registrada na evidência;
2. conferência automática do pipeline: contexto owner, ausência de ORM no domain, IDs de outras issues e arquivos fora do file plan;
3. aprovação explícita do Owner, com código de uso único, antes de push/merge (solo-review);
4. lint, typecheck, test e doctor passando; `BLOCKER` ou `HIGH` aberto impede integração.

Regras:

- o gate de revisão independente nunca é `PASS`;
- `DONE` somente após merge aprovado pelo Owner;
- vigência até o Owner revogar ou entrar um segundo revisor humano (`OWNER_REVOCATION_OR_SECOND_HUMAN_REVIEWER`), reavaliada antes de qualquer release com usuários externos.

## Consequências

- Issues passadas e futuras ficam cobertas por uma base formal única.
- Reduz a garantia frente a revisão humana independente; compensada pelos controles 1–4.
- Risco residual: vieses compartilhados entre revisores de IA e o Owner-autor.

## Invariantes e restrições

- `waiver != PASS`; `Codex review != review humano independente`; `Owner review != review independente`.
- Os controles compensatórios não podem ser omitidos.
- Proibido usar o waiver para autorizar piloto ou produção com usuários externos sem reavaliação.

## Migração e rollback

Mudança aditiva: schema e política de `single_owner_exception` aceitam o rótulo
antigo e o novo; evidências históricas não são reescritas. Rollback: Owner
revoga o waiver ou um segundo revisor humano passa a exigir revisão independente
real; a política volta a exigir `PASS` humano.

## Evidências e validação

- `migration-ownership.schema.json` e `migration-ownership.json` válidos (testes de `check_migration_ownership`);
- `10-audit/validate_phase_d.py`, `validate_phase_g.py` e `validate_final_readiness.py --check`.

## Rastreabilidade

Issue GitHub #338 (cobre retroativamente #93 a #96, #102 e outras que citaram o waiver A0_1 após A0_1_EXIT); ADR-064; ADR-083; `AGENTS.md`; `00-governance/BRANCH_AND_WORKTREE_POLICY.md`; `03-architecture/MODULARITY_AND_CI_GATES.md`.
