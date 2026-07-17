# ADR-074 — Toolchain, lockfiles e ambiente de desenvolvimento reproduzível

- **Status:** Accepted
- **Data:** 2026-07-15
- **Decisores:** Owner e CTO/Tech Lead
- **Fase:** D — ADR definitivo / revalidação v2
- **Escopo:** PLATFORM
- **Classe:** Engineering toolchain
- **Issues:** GEO-0001, GEO-0004, FOUND-0008, FOUND-0010, FOUND-0054
- **Depende de:** ADR-011, ADR-036, ADR-064, ADR-065
- **Supersede / Amends:** Nenhum
- **Registro:** `../DECISION_REGISTER.md`

## Contexto

A baseline citava pnpm, Turborepo, uv, Python 3.12, Node.js LTS, Makefile e Docker Compose, mas as escolhas estavam apenas implícitas. Sem decisão normativa, ambientes e agentes poderiam resolver dependências de modos diferentes, produzir builds não reproduzíveis e ocultar drift entre workstation e CI.

## Drivers

- explicitar decisão material que permanecia apenas na baseline/issues;
- preservar boundaries, contratos, segurança e referência geoespacial;
- permitir testes de conformidade, evolução e rollback;
- evitar implementações ad hoc por cliente, formato ou equipe.

## Opções avaliadas

- pnpm + Turborepo para TypeScript; uv para Python; lockfiles obrigatórios
- npm/yarn/pip escolhidos livremente por package
- containers como único ambiente, sem lockfiles de linguagem
- scripts ad hoc por desenvolvedor

## Decisão

- Usar `pnpm` workspace e Turborepo para o grafo TypeScript; usar `uv` para ambiente, resolução e lock do ecossistema Python. Python base é 3.12; Node usa a versão LTS fixada no repositório.
- Lockfiles são normativos, versionados e atualizados apenas por mudança revisada. CI instala em modo frozen/locked e falha em drift.
- Makefile é a interface operacional estável para setup, doctor, lint, typecheck, test, build, migrations, compose e validação documental; scripts internos permanecem substituíveis.
- Dev containers/Compose podem fornecer serviços, mas não substituem manifests e locks das linguagens. Dependências nativas e CUDA/GDAL registram versão e compatibilidade no provenance de build.

## Consequências

- ambientes reproduzíveis e menor divergência entre agentes
- dois ecossistemas exigem governança coordenada
- upgrades tornam-se explícitos e testáveis
- onboarding depende de doctor confiável

## Invariantes e restrições

- CI nunca resolve versão flutuante fora dos locks.
- Dependência direta deve estar declarada no package owner.
- Atualização de runtime/dependência crítica passa por testes e security gate.
- Comando documentado deve funcionar por Makefile ou wrapper equivalente.

## Migração e rollback

Mudança de package manager/runtime exige conversão verificável de locks, execução paralela temporária quando necessária e prova de que artifacts e testes permanecem equivalentes. Rollback restaura manifests e locks anteriores.

## Evidências e validação

- fresh-clone doctor em Linux/Windows suportados
- instalação offline/cacheada quando aplicável
- CI frozen-lock test
- SBOM e provenance reproduzidos a partir do mesmo commit

## Rastreabilidade

- issues: `GEO-0001, GEO-0004, FOUND-0008, FOUND-0010, FOUND-0054`;
- DDD: `03-architecture/ddd/`;
- matriz: `10-audit/PHASE_D_ADR_MATRIX.csv`;
- mudança material exige ADR sucessor, contratos/migrations compatíveis e evidência.
